//! Coilcraft Document 100 (08/05/22), electrical table p. 1 and metric drawing p. 2.
use cohdl::ast::{Obligation, PadLayer, PadPlating, PadShape, PinRole};
use cohdl::pipeline::{build_artifacts, check_files_in_with_deps};
use std::path::Path;

#[test]
fn coilcraft_0805cs_order_codes_and_recommended_land() {
    let lib = Path::new(env!("CARGO_MANIFEST_DIR")).join("lib");
    let mut p = cohdl::project::load_project_with_deps(
        &lib.join("passive"),
        &[("std".into(), lib.join("std"))],
    )
    .unwrap();
    p.files.push((
        "src/probe.cohdl".into(),
        r#"design Probe {
        inst a: passive::IND_COILCRAFT_0805CS_151XGLC
        inst b: passive::IND_COILCRAFT_0805CS_470XGLC
        net FIRST: a.A
        net LINK: a.B, b.A
        net LAST: b.B
    }"#
        .into(),
    ));
    let mut c = check_files_in_with_deps("passive", &["std".into()], &p.files, None).unwrap();
    let out = build_artifacts(&mut c, &cohdl::lock::LockState::default());
    assert!(!c.diags.has_errors(), "{}", c.diags.render(&c.sm));
    let netlist = out.unwrap().netlist;
    let land = "passive::FP_COILCRAFT_0805CS";
    for (code, value, designator) in [("151", "150nH", "L1"), ("470", "47nH", "L2")] {
        let key = format!("passive::IND_COILCRAFT_0805CS_{code}XGLC");
        let part = &c.world.parts[&key];
        assert!(part.alts.is_empty() && part.primary.suppliers.is_empty());
        assert_eq!(
            part.primary.field("mpn").unwrap().value,
            format!("0805CS-{code}XGLC")
        );
        assert_eq!(part.primary.field("mfr").unwrap().value, "Coilcraft");
        assert_eq!(part.primary.footprint.as_ref().unwrap().name, land);
        assert!(c.world.docs[&key].contains(&"docs/coilcraft_0805cs.evidence.md".into()));
        assert!(netlist.contains(&format!(r#"(comp (ref "{designator}") (value "{value}")"#)));
    }
    let pins = c.world.devices["passive::ChipInductor"].pins_for(None);
    assert_eq!(pins.len(), 2);
    for (pin, (name, number)) in pins.iter().zip([("A", "1"), ("B", "2")]) {
        assert_eq!(pin.name.name, name);
        assert_eq!(pin.obligation, Obligation::Required);
        assert_eq!(pin.role_or_default(), PinRole::Passive);
        assert_eq!(pin.numbers.len(), 1);
        assert_eq!(pin.numbers[0].text, number);
    }
    let fp = &c.world.footprints[land];
    assert!(fp.silkscreen.is_none());
    assert_eq!(fp.pads.len(), 2);
    for (pad, (number, x)) in fp.pads.iter().zip([("1", "-0.89mm"), ("2", "0.89mm")]) {
        assert_eq!(pad.number.text, number);
        assert_eq!(pad.x.text, x);
        assert_eq!(pad.y.text, "0mm");
        assert_eq!(pad.rotate, 0);
        let copper = &c.world.pads[&pad.pad.name];
        assert_eq!(copper.shape.unwrap().0, PadShape::Rect);
        assert_eq!(copper.layer.unwrap().0, PadLayer::TopCopper);
        assert_eq!(copper.plating.unwrap().0, PadPlating::Smd);
        assert_eq!(
            copper
                .size
                .iter()
                .map(|d| d.text.as_str())
                .collect::<Vec<_>>(),
            ["1.02mm", "1.78mm"]
        );
    }
    let court = fp.courtyard.as_ref().unwrap();
    assert_eq!(
        court
            .size
            .iter()
            .map(|d| d.text.as_str())
            .collect::<Vec<_>>(),
        ["3.3mm", "2.28mm"]
    );
}
