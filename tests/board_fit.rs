//! Opt-in nominal PCB fit constraints on a footprint.
use cohdl::emit::{self, validate_physical_export};
use cohdl::fmt::format_source;
use cohdl::lock::LockState;
use cohdl::pipeline::{build_artifacts, check_files, resolve_board_outline, Checked};

const LIB: &str = r#"
pub trait Contact { designator_prefix: "J" }
pub pad P { shape: rect, size: (1mm, 1mm), layer: top_copper, plating: smd }
pub footprint F { pad 1: P at (0mm, 0mm) RULES }
pub device Jack { pins { A: 1 [passive] } }
impl Contact for Jack {}
pub part J: Jack { primary { mfr: "m", mpn: "a", footprint: F } }
"#;
const HERE: &str = "place j at (0mm, 0mm)";
const DXF: &str = "board_outline: \"edge.dxf\"";
const EDGE: &str = "board_fit inside: (-4mm,-2mm,4mm,2mm) board_fit outside: (-2mm,2mm,2mm,7mm)";

fn checked(src: &str) -> Checked {
    check_files(&[("board.cohdl".into(), src.into())], None).unwrap()
}

fn built(lib: &str, layout: &str, profile: &str) -> Checked {
    let mut c = checked(&format!(
        "{lib}\ndesign Board {{ inst j: J nc: j.A layout {{ {layout} }} }}"
    ));
    resolve_board_outline(&mut c, |_| Ok(profile.to_string()));
    build_artifacts(&mut c, &LockState::default())
        .unwrap_or_else(|| panic!("{}", c.diags.render(&c.sm)));
    c
}

fn fit(rules: &str, layout: &str, profile: &str) -> Result<(), String> {
    let c = built(&LIB.replace("RULES", rules), layout, profile);
    validate_physical_export(&c.world, c.ir.as_ref().unwrap()).map_err(|e| e.to_string())
}

fn dxf(points: &[(i32, i32)], bulge: Option<(usize, &str)>) -> String {
    let mut d = "0\nLWPOLYLINE\n8\nEdge.Cuts\n70\n1\n".to_owned();
    for (i, (x, y)) in points.iter().enumerate() {
        d.push_str(&format!("10\n{x}\n20\n{y}\n"));
        if let Some((_, b)) = bulge.filter(|(edge, _)| i == *edge) {
            d.push_str(&format!("42\n{b}\n"));
        }
    }
    d
}

fn notch() -> String {
    dxf(
        &[
            (-6, -5),
            (6, -5),
            (6, 5),
            (2, 5),
            (2, 2),
            (-2, 2),
            (-2, 5),
            (-6, 5),
        ],
        None,
    )
}

#[test]
fn format_and_document_local_constraints_in_source_order() {
    let rules =
        "board_fit thickness_range:(0.6mm,0.8mm)\n// shell\nboard_fit outside:(-2mm,2mm,2mm,7mm)";
    let src = LIB.replace("RULES", rules);
    let formatted = format_source("board.cohdl", &src).unwrap();
    assert!(formatted.contains("board_fit thickness_range: (0.6mm, 0.8mm)\n    // shell\n    board_fit outside: (-2mm, 2mm, 2mm, 7mm)"),"{formatted}");
    assert_eq!(formatted, format_source("board.cohdl", &formatted).unwrap());
    let c =
        cohdl::pipeline::check_files_in("demo", &[("board.cohdl".into(), formatted.clone())], None)
            .unwrap();
    let rendered = emit::docsjson::render(
        &c,
        &emit::docsjson::PackageMeta {
            name: "demo",
            version: "0.1.0",
            description: None,
            license: None,
            repository: None,
        },
        &[],
    );
    let doc: serde_json::Value = serde_json::from_str(&rendered.json).unwrap();
    let f = doc["items"]
        .as_array()
        .unwrap()
        .iter()
        .find(|i| i["kind"] == "footprint")
        .unwrap();
    assert_eq!(
        f["footprint"]["board_fit"],
        serde_json::json!([
        {"kind":"thickness_range","dimensions":["0.6","0.8"]},
        {"kind":"outside","dimensions":["-2","2","2","7"]}])
    );
}

#[test]
fn reject_invalid_rules_even_when_never_instantiated() {
    for rule in [
        "unknown: (1mm)",
        "inside: (1mm,2mm)",
        "inside: (1mm,2mm,1mm,4mm)",
        "outside: (-1mm,0mm,0mm,-1mm)",
        "outside: (1V,2mm,3mm,4mm)",
        "outside: (-3000mm,0mm,1mm,1mm)",
        "inside: (0mm,0mm,1mm,0.0000005mm)",
        "thickness: (0mm)",
        "thickness: (0.00001mm)",
        "thickness: (1V)",
        "thickness: (0.60mm,0.6mm)",
        "thickness_range: (1mm,0.6mm)",
        "thickness_range: (1mm)",
        "thickness_range: (0.6mm,1mm,2mm)",
        "thickness: (1mm) board_fit thickness_range: (0.8mm,1.6mm)",
        "inside: (0mm,2mm,3mm,4mm) board_fit",
        "thickness: ()",
    ] {
        let c = checked(&LIB.replace("RULES", &format!("board_fit {rule}")));
        assert!(c.diags.has_errors(), "accepted {rule}");
    }
}

#[test]
fn range_includes_both_endpoints_but_choices_are_discrete() {
    let choice = "board_fit thickness: (0.6mm,0.8mm)";
    let range = "board_fit thickness_range: (0.6mm,0.8mm)";
    for (t, a, b) in [
        ("0.599999", false, false),
        ("0.6", true, true),
        ("0.7", false, true),
        ("0.80", true, true),
        ("0.800001", false, false),
    ] {
        let layout = format!("board_thickness: {t}mm");
        assert_eq!(fit(choice, &layout, "").is_ok(), a);
        assert_eq!(fit(range, &layout, "").is_ok(), b);
    }
    let err = fit("board_fit thickness: (1.6mm)", HERE, "").unwrap_err();
    assert!(
        err.contains("explicit") && err.contains("board_thickness"),
        "{err}"
    );
}

#[test]
fn physical_emitters_agree_including_used_alts() {
    let lib = LIB.replace("RULES", "board_fit thickness: (0.8mm)");
    let plain = lib.replace("footprint: F", "footprint: Flat")
        + "\npub footprint Flat { pad 1: P at (0mm,0mm) }";
    let c = built(&plain, HERE, "");
    validate_physical_export(&c.world, c.ir.as_ref().unwrap()).unwrap();
    let alt = plain.replace(
        "footprint: Flat }",
        r#"footprint: Flat } alt {mfr:"m",mpn:"b",footprint:F}"#,
    );
    let c = built(&alt, "board_thickness: 1mm", "");
    let ir = c.ir.as_ref().unwrap();
    let error = validate_physical_export(&c.world, ir).unwrap_err();
    let msg = error.to_string();
    for needle in ["J1", "F", "board_fit", "0.8mm", "1mm"] {
        assert!(msg.contains(needle), "{msg}");
    }
    assert_eq!(
        emit::kicad_pcb::emit_kicad_pcb(&c.world, ir, "x").unwrap_err(),
        error
    );
    assert_eq!(
        emit::kicad_mod::emit_kicad_mods(&c.world, ir).unwrap_err(),
        error
    );
    assert_eq!(
        emit::ipc2581::emit_ipc2581(&c.world, ir, "x").unwrap_err(),
        error
    );
}

#[test]
fn no_staging_or_ambiguous_profile_can_satisfy_a_rectangle() {
    let d = notch();
    assert!(fit(EDGE, DXF, &d).unwrap_err().contains("place"));
    assert!(fit(EDGE, HERE, "").unwrap_err().contains("board_outline"));
    let layout = format!("{DXF} {HERE}");
    assert!(fit(EDGE, &layout, &(d.clone() + &d))
        .unwrap_err()
        .contains("several"));
    fit("", &layout, &(d.clone() + &d)).unwrap();
    fit(EDGE, &layout, &d).unwrap();
}

#[test]
fn detects_both_excess_and_missing_board_even_on_one_nm_shift() {
    let d = notch();
    let layout = format!("{DXF} {HERE}");
    for (dy, rule) in [("-0.000001", "outside"), ("0.000001", "inside")] {
        let shifted = format!("{DXF} place j at (0mm,{dy}mm)");
        let err = fit(EDGE, &shifted, &d).unwrap_err();
        assert!(err.contains(rule) && err.contains("segment"), "{err}");
    }
    let err = fit("board_fit inside: (-5mm,3mm,5mm,4mm)", &layout, &d).unwrap_err();
    assert!(
        err.contains("crossed"),
        "a notch crosses but misses all four corners"
    );
    assert!(fit("board_fit outside: (-1mm,-1mm,1mm,1mm)", &layout, &d)
        .unwrap_err()
        .contains("wrong side"));
    assert!(fit("board_fit inside: (8mm,6mm,10mm,8mm)", &layout, &d)
        .unwrap_err()
        .contains("wrong side"));
}

#[test]
fn flips_local_x_before_board_rotation() {
    let d = dxf(&[(5, 4), (15, 4), (15, 10), (5, 10)], None);
    let rules = "board_fit inside: (0mm,-1mm,3mm,1mm) board_fit outside: (-2mm,-1mm,0mm,1mm)";
    for (a, side, expect) in [
        (90, "top", true),
        (90, "bottom", false),
        (270, "bottom", true),
        (270, "top", false),
    ] {
        let layout = format!("{DXF} place j at (10mm,10mm) rotate {a} side {side}");
        assert_eq!(fit(rules, &layout, &d).is_ok(), expect);
    }
}

#[test]
fn semicircle_and_reflection_are_checked_as_curves_not_chords() {
    let rules = "board_fit inside: (-1mm,-1mm,1mm,0mm) board_fit outside: (-3mm,2mm,3mm,4mm)";
    let cut = "board_fit inside: (-4mm,1mm,4mm,1.5mm)";
    for (reversed, bulge) in [(false, "-1"), (true, "1")] {
        let mut points = [(-5, -5), (5, -5), (5, 2), (2, 2), (-2, 2), (-5, 2)];
        if reversed {
            points.reverse();
        }
        let d = dxf(&points, Some((if reversed { 1 } else { 3 }, bulge)));
        for side in ["top", "bottom"] {
            let layout = format!("{DXF} {HERE} side {side}");
            fit(rules, &layout, &d).unwrap();
            let error = fit(cut, &layout, &d).unwrap_err();
            assert!(error.contains("arc"), "{error}");
            let notch = "board_fit outside: (-1mm,0.3mm,1mm,1mm)";
            fit(notch, &layout, &d).unwrap();
            assert!(fit(&notch.replace("outside", "inside"), &layout, &d).is_err());
        }
    }
}

#[test]
fn major_arc_visits_three_quadrants() {
    // A 270° arc from east to south, closed via a straight radial cut.
    let d = dxf(&[(5, 0), (0, -5), (0, 0)], Some((0, "2.414213562373095")));
    let layout = format!("{DXF} {HERE}");
    fit(
        "board_fit inside: (-3mm, -3mm, -1mm, -1mm) board_fit outside: (1mm,-3mm,3mm,-1mm)",
        &layout,
        &d,
    )
    .unwrap();
    for test in [
        "(-6mm,-1mm,-4mm,1mm)",
        "(-1mm,4mm,1mm,6mm)",
        "(-1mm,-6mm,1mm,-4mm)",
    ] {
        let err = fit(&format!("board_fit outside: {test}"), &layout, &d).unwrap_err();
        assert!(err.contains("arc"), "{err}");
    }
}

#[test]
fn rotated_profile_rounded_to_seven_places_vs_one_nm_violation() {
    let rules = "board_fit outside: (-12mm,6.93mm,12mm,10mm)";
    let layout = format!("{DXF} place j at (120mm,43mm) rotate 37");
    // Endpoints of the nominal edge at (±23, 6.93), written in global mm.
    let mut data = String::from("0\nLWPOLYLINE\n8\nEdge.Cuts\n70\n1\n");
    for (x, y) in [(-23., -8.), (23., -8.), (23., 6.93), (-23., 6.93)] {
        let (s, c) = 37_f64.to_radians().sin_cos();
        data.push_str(&format!(
            "10\n{:.7}\n20\n{:.7}\n",
            120. + x * c + y * s,
            43. - x * s + y * c
        ));
    }
    fit(rules, &layout, &data).unwrap();
    let tighter = rules.replace("6.93mm", "6.929999mm");
    assert!(fit(&tighter, &layout, &data)
        .unwrap_err()
        .contains("crossed"));
}

#[test]
fn damaged_edge_data_cannot_silently_turn_into_a_straight_line() {
    let lab = |d: &str| cohdl::dxf::extract_outline(d, cohdl::dxf::OUTLINE_LAYER);
    for b in ["not-a-bulge", "NaN", "-inf"] {
        assert!(lab(&dxf(&[(0, 0), (5, 0), (5, 5)], Some((1, b)))).is_err());
    }
    for x in ["999999999999999999999999", "--5", "0.000000000000000∞"] {
        assert!(lab(&notch().replacen("\n-6\n", &format!("\n{x}\n"), 1)).is_err());
    }
}
