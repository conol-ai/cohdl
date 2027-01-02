//! Littelfuse SMF (GD 05/18/23 and JC 11/02/23), pp. 2, 5–6.
use cohdl::ast::{Obligation, PadLayer, PadPlating, PadShape, PinRole, SilkItem};
use cohdl::diag::Severity;
use cohdl::pipeline::{build_artifacts, check_files_in_with_deps, Checked};
use cohdl::units::UnitType;
use std::path::Path;

// Base order and reverse standoff VR in mV. Breakdown starts above this limit.
const CASES: [(&str, i128); 4] = [
    ("SMF5.0CA", 5_000),
    ("SMF17CA", 17_000),
    ("SMF24CA", 24_000),
    ("SMF28CA", 28_000),
];
const LAND: &str = "diode::LITTELFUSE_SOD123FL_CA";
const ORIENTATIONS: [(&str, &str); 2] = [("IO1", "IO2"), ("IO2", "IO1")];

fn probe(rail: &str, ground: &str, extra_mv: i128) -> Checked {
    let lib = Path::new(env!("CARGO_MANIFEST_DIR")).join("lib");
    let deps = ["std", "do214", "sod", "sot", "diode"].map(String::from);
    let mut files = Vec::new();
    for name in &deps {
        let (sources, _) = cohdl::project::package_source_files(&lib.join(name)).unwrap();
        for (path, source) in sources {
            let rel = Path::new(&path).strip_prefix("src").unwrap();
            files.push((format!("{name}/{}", rel.display()), source));
        }
    }

    let mut design = String::from("design Probe {\n");
    for (mpn, vr) in CASES {
        let id = mpn.replace('.', "_");
        let mv = vr + extra_mv;
        design.push_str(&format!(
            "inst {id}: diode::TVS_LITTELFUSE_{id}\n\
             net V_{id} [{mv}mV]: {id}.{rail}\n\
             net G_{id} [gnd]: {id}.{ground}\n"
        ));
    }
    design.push_str("}\n");
    files.push(("src/main.cohdl".into(), design));
    let checked = check_files_in_with_deps("consumer", &deps, &files, Some("Probe")).unwrap();
    assert!(
        checked.selection_error.is_none() && checked.ir.is_some(),
        "{:?}\n{}",
        checked.selection_error,
        checked.diags.render(&checked.sm)
    );
    assert_eq!(checked.ir.as_ref().unwrap().instances.len(), CASES.len());
    checked
}

#[test]
fn either_pin_can_be_grounded_at_standoff() {
    for (rail, ground) in ORIENTATIONS {
        let mut checked = probe(rail, ground, 0);
        let artifacts = build_artifacts(&mut checked, &Default::default());
        assert!(
            artifacts.is_some() && checked.diags.is_empty(),
            "{ground} grounded: {}",
            checked.diags.render(&checked.sm)
        );
        let bom = artifacts.unwrap().bom;
        assert_eq!(bom.lines().count(), CASES.len() + 1);
        let world = &checked.world;
        let instances = &checked.ir.as_ref().unwrap().instances;
        for (mpn, vr) in CASES {
            let id = mpn.replace('.', "_");
            let inst = &instances[&format!("Probe::{id}")];
            let name = format!("diode::TVS_LITTELFUSE_{id}");
            assert_eq!(inst.part.as_ref(), Some(&name));
            let part = &world.parts[&name];
            let orders = world.parts.values().filter(|p| {
                p.primary.field_value("mfr") == "Littelfuse" && p.primary.field_value("mpn") == mpn
            });
            assert_eq!(orders.count(), 1, "expected one Littelfuse order for {mpn}");
            assert!(
                part.alts.is_empty() && part.primary.suppliers.is_empty(),
                "{mpn}"
            );
            assert_eq!(part.primary.footprint.as_ref().unwrap().name, LAND, "{mpn}");
            let refdes = inst.designator.as_deref().unwrap();
            let row = format!(r#""Littelfuse","{mpn}","{refdes}","LITTELFUSE_SOD123FL_CA""#);
            assert!(bom.lines().any(|line| line == row), "{mpn}: {bom}");

            let device = &inst.device;
            assert_eq!(*device, format!("diode::LITTELFUSE_{id}"));
            assert!(world.symbols[device].is_pub);
            assert!(world.has_impl("diode::TVS_Bidirectional", device), "{mpn}");
            for tr in ["std::Polarized", "std::Diode", "diode::ReverseBiased"] {
                assert!(!world.has_impl(tr, device), "{mpn} implements {tr}");
            }
            let rating = &inst.specs["voltage_rating"];
            assert_eq!(rating.unit, UnitType::Voltage);
            assert_eq!(rating.femto, vr * 1_000_000_000_000, "{mpn}");
            let pins = world.devices[device].pins_for(inst.variant.as_deref());
            assert_eq!(pins.len(), 2, "{mpn}");
            for (io, number) in [("IO1", "1"), ("IO2", "2")] {
                let pin = pins.iter().find(|p| p.name.name == io).unwrap();
                assert_eq!(pin.obligation, Obligation::Required, "{mpn} {io}");
                assert_eq!(pin.role_or_default(), PinRole::Bidirectional, "{mpn} {io}");
                assert_eq!(pin.numbers.len(), 1);
                assert_eq!(pin.numbers[0].text, number, "{mpn} {io}");
            }
        }
    }
}

#[test]
fn one_mv_above_standoff_fails_on_each_instance_in_both_directions() {
    for (rail, ground) in ORIENTATIONS {
        let checked = probe(rail, ground, 1);
        let instances = &checked.ir.as_ref().unwrap().instances;
        let expected = CASES.map(|(mpn, _)| {
            let path = format!("Probe::{}", mpn.replace('.', "_"));
            ("D001", Severity::Error, instances[&path].span)
        });
        let actual: Vec<_> = checked
            .diags
            .iter()
            .map(|d| (d.code, d.severity, d.primary.span))
            .collect();
        assert_eq!(
            actual,
            expected,
            "{ground} grounded: {}",
            checked.diags.render(&checked.sm)
        );
    }
}

#[test]
fn sod123fl_copper_matches_the_smf_mounting_drawing() {
    // Length uses mm. The 1600 µm gap and 1300 µm width give 1450 µm half pitch.
    const UM: i128 = 1_000_000_000_000;
    let world = probe("IO1", "IO2", 0).world;
    let land = &world.footprints[LAND];
    assert_eq!(land.pads.len(), 2);
    if let Some(silk) = &land.silkscreen {
        assert!(!silk
            .items
            .iter()
            .any(|item| matches!(item, SilkItem::PolarityMarker { .. })));
    }
    for (number, x) in [("1", -1450), ("2", 1450)] {
        let pad = land.pads.iter().find(|p| p.number.text == number).unwrap();
        assert_eq!((pad.x.femto, pad.y.femto), (x * UM, 0), "pad {number}");
        assert_eq!(pad.rotate, 0);
        let copper = &world.pads[&pad.pad.name];
        assert_eq!(copper.layer.unwrap().0, PadLayer::TopCopper);
        assert_eq!(copper.plating.unwrap().0, PadPlating::Smd);
        assert_eq!(copper.shape.unwrap().0, PadShape::Rect);
        assert!(
            copper.drill.is_none() && copper.chamfer.is_none() && copper.corner_radius.is_none()
        );
        assert_eq!(copper.size.len(), 2);
        assert_eq!(
            (copper.size[0].femto, copper.size[1].femto),
            (1300 * UM, 1400 * UM)
        );
    }
}
