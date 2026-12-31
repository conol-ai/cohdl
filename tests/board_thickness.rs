//! The nominal finished thickness is board data, independent of part choice.
use cohdl::fmt::format_source;
use cohdl::lock::LockState;
use cohdl::pipeline::{build_artifacts, check_files, Checked};

const LIB: &str = r#"
pub trait Contact { designator_prefix: "J" }
pub pad P { shape: rect, size: (1mm, 1mm), layer: top_copper, plating: smd }
pub footprint F { pad 1: P at (0mm, 0mm) }
pub device Jack { pins { A: 1 [passive] } }
impl Contact for Jack {}
pub part J: Jack { primary { mfr: "m", mpn: "a", footprint: F } }
"#;

fn check(body: &str) -> Checked {
    let src = format!("{LIB}\ndesign Board {{ inst j: J nc: j.A {body} }}");
    check_files(&[("board.cohdl".into(), src)], None).unwrap()
}

#[derive(Debug, PartialEq)]
struct Outputs {
    layout: Option<String>,
    pcb: String,
    ipc: String,
    net: String,
    bom: String,
    lock: String,
}

fn build(body: &str) -> Outputs {
    let mut c = check(body);
    let artifacts = build_artifacts(&mut c, &LockState::default())
        .unwrap_or_else(|| panic!("{}", c.diags.render(&c.sm)));
    let ir = c.ir.as_ref().unwrap();
    Outputs {
        layout: artifacts.layout,
        pcb: cohdl::emit::kicad_pcb::emit_kicad_pcb(&c.world, ir, "b").unwrap(),
        ipc: cohdl::emit::ipc2581::emit_ipc2581(&c.world, ir, "b").unwrap(),
        net: artifacts.netlist,
        bom: artifacts.bom,
        lock: artifacts.lock.render(),
    }
}

#[test]
fn untouched_projects_keep_the_old_files() {
    let default = build("");
    let mut explicit = build("layout { board_thickness: 1.60mm }");
    assert!(default.layout.is_none());
    assert!(default.pcb.contains("(thickness 1.6)"));
    assert!(default
        .ipc
        .contains(r#"layerOrGroupRef="DIELECTRIC_1" thickness="1.51""#));
    assert!(explicit
        .layout
        .take()
        .unwrap()
        .contains(r#""board_thickness_mm": 1.6,"#));
    assert_eq!(explicit, default);
}

#[test]
fn one_nominal_stack_in_all_outputs_including_fractional_mm() {
    let normal = build("");
    for (outer, core) in [
        ("0.6", "0.51"),
        ("0.7", "0.61"),
        ("0.8", "0.71"),
        ("0.612345", "0.522345"),
        ("0.090001", "0.000001"),
        ("2", "1.91"),
    ] {
        let actual = build(&format!("layout {{ board_thickness: {outer}mm }}"));
        assert!(actual
            .layout
            .unwrap()
            .contains(&format!("\"board_thickness_mm\": {outer},")));
        assert!(actual.pcb.contains(&format!("(thickness {outer})")));
        assert!(actual
            .ipc
            .contains(&format!("overallThickness=\"{outer}\"")));
        assert!(actual
            .ipc
            .contains(&format!("<StackupGroup name=\"grp\" thickness=\"{outer}\"")));
        assert!(actual.ipc.contains(&format!(
            "layerOrGroupRef=\"DIELECTRIC_1\" thickness=\"{core}\""
        )));
        for (layer, depth) in [
            ("F.Cu", "0.035"),
            ("B.Cu", "0.035"),
            ("F.Mask", "0.01"),
            ("B.Mask", "0.01"),
        ] {
            assert!(actual.ipc.contains(&format!(
                "layerOrGroupRef=\"{layer}\" thickness=\"{depth}\""
            )));
        }
        assert_eq!(actual.net, normal.net);
        assert_eq!(actual.bom, normal.bom);
        assert_eq!(actual.lock, normal.lock);
    }
}

#[test]
fn length_constants_are_scoped_formatted_and_expanded_once() {
    let body = "layout { const T:Length=0.3mm\n // nominal stack\n board_thickness:T*2\n place j at (1mm,2mm) }";
    let src = format!("{LIB}\ndesign Board {{ inst j: J nc: j.A {body} }}\n");
    let canonical = format_source("board.cohdl", &src).unwrap();
    assert!(
        canonical.contains("// nominal stack\n        board_thickness: T * 2"),
        "{canonical}"
    );
    assert_eq!(canonical, format_source("board.cohdl", &canonical).unwrap());
    assert_eq!(
        build(body),
        build("layout { board_thickness: 0.600mm place j at (1mm,2mm) }")
    );
}

#[test]
fn rejects_unrepresentable_stacks_and_wrong_units() {
    for value in [
        "0mm",
        "-0.5mm",
        "0.09mm",
        "0.05mm",
        "2147.483648mm",
        "0.6000001mm",
        "1V",
        "1",
        "T",
    ] {
        let c = check(&format!("layout {{ board_thickness: {value} }}"));
        let msg = c.diags.render(&c.sm);
        assert!(
            c.diags.has_errors() && msg.contains("board_thickness"),
            "{value}: {msg}"
        );
    }
}

#[test]
fn only_one_board_can_own_the_thickness() {
    for body in [
        "layout { board_thickness: 0.6mm board_thickness: 0.6mm }",
        "layout { board_thickness: 0.6mm } layout { board_thickness: 1.6mm }",
    ] {
        let c = check(body);
        assert!(c.diags.render(&c.sm).contains("E1010"));
    }
    for helper in [
        "pub fn helper() { layout { board_thickness: 1mm } }",
        "pub subdesign Inner { ports {} layout { board_thickness: 1mm } }",
    ] {
        let src = format!("{helper}\ndesign Board {{}}");
        let c = check_files(&[("test.cohdl".into(), src)], None).unwrap();
        let msg = c.diags.render(&c.sm);
        assert!(
            msg.contains("E1010") && msg.contains("board_thickness"),
            "{msg}"
        );
    }
}
