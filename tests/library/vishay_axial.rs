//! Positive-rail shunts, with the banded cathode on pad 1.
use cohdl::ast::{GenericArg, Obligation, PadDrill, PadLayer, PadPlating, PadShape, PinRole};
use cohdl::diag::Severity;
use cohdl::pipeline::{build_artifacts, check_files_in_with_deps, Checked};
use cohdl::units::UnitType;
use std::path::Path;

// CERN ID, bare type, recommended stand-off in mV. The consumer explicitly
// selects the separate -TR order option for each bare type.
// Vishay 85604 p. 2 gives Zener and leakage test voltages for BZX55.
// Vishay 85599 p. 2 gives BZT03 stand-off in the last column (note 2).
pub(super) const CASES: [(&str, &str, Option<i128>); 20] = [
    ("R06520", "BZX55C10", None),
    ("R06521", "BZX55C12", None),
    ("R06522", "BZX55C15", None),
    ("R06523", "BZX55C18", None),
    ("R06524", "BZX55C2V7", None),
    ("R06525", "BZX55C33", None),
    ("R06526", "BZX55C3V3", None),
    ("R06527", "BZX55C4V7", None),
    ("R06528", "BZX55C5V1", None),
    ("R06529", "BZX55C5V6", None),
    ("R06530", "BZX55C6V2", None),
    ("R06531", "BZX55C8V2", None),
    ("R06532", "BZX55C9V1", None),
    ("R06621", "BZT03C10", Some(8_200)),
    ("R06622", "BZT03C12", Some(10_000)),
    ("R06623", "BZT03C13", Some(11_000)),
    ("R06624", "BZT03C15", Some(12_000)),
    ("R06625", "BZT03C20", Some(16_000)),
    ("R06626", "BZT03C51", Some(43_000)),
    ("R06627", "BZT03C7V5", Some(6_200)),
];

#[derive(Clone, Copy)]
enum Probe {
    Positive,
    Reversed,
    OverVoltage,
}

fn probe(mode: Probe) -> Checked {
    // Compile from a separate package so the part must be public. Batch the
    // independent rails into one design per scenario.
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

    let (rail, ground) = match mode {
        Probe::Reversed => ("Anode", "Cathode"),
        _ => ("Cathode", "Anode"),
    };
    let mut design = String::from("design Probe {\n");
    for (id, bare, rating) in CASES {
        // 1 V is just a polarity stimulus for the unrated BZX55 family.
        let mv = match (mode, rating) {
            (Probe::OverVoltage, Some(mv)) => mv + 1,
            _ => rating.unwrap_or(1_000),
        };
        design.push_str(&format!(
            "inst {id}: diode::D_VISHAY_{bare}_TR\n\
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
fn positive_shunts_at_standoff() {
    let mut checked = probe(Probe::Positive);
    let artifacts = build_artifacts(&mut checked, &Default::default());
    assert!(
        artifacts.is_some() && checked.diags.is_empty(),
        "{}",
        checked.diags.render(&checked.sm)
    );

    let types: std::collections::BTreeSet<_> = CASES.iter().map(|row| row.1).collect();
    assert_eq!(types.len(), CASES.len(), "duplicate bare type");
    let world = &checked.world;
    let instances = &checked.ir.as_ref().unwrap().instances;
    for (id, bare, rating) in CASES {
        let inst = &instances[&format!("Probe::{id}")];
        let name = format!("diode::D_VISHAY_{bare}_TR");
        assert_eq!(inst.part.as_ref(), Some(&name), "{id}");
        let part = &world.parts[&name];
        assert_eq!(part.primary.field_value("mfr"), "Vishay", "{id}");
        assert_eq!(
            part.primary.field_value("mpn"),
            format!("{bare}-TR"),
            "{id}"
        );
        assert!(
            part.alts.is_empty() && part.primary.suppliers.is_empty(),
            "{id}"
        );
        assert!(
            !world.parts.contains_key(&format!("diode::D_VISHAY_{bare}")),
            "{id}"
        );

        let device = &inst.device;
        assert!(
            device.starts_with("diode::") && world.symbols[device].is_pub,
            "{id}"
        );
        for tr in ["std::Polarized", "std::Diode", "diode::ReverseBiased"] {
            assert!(world.has_impl(tr, device), "{id} {tr}");
        }
        let spec = inst.specs.get("voltage_rating").map(|v| (v.unit, v.femto));
        const MILLI: i128 = 1_000_000_000_000;
        assert_eq!(
            spec,
            rating.map(|mv| (UnitType::Voltage, mv * MILLI)),
            "{id}"
        );

        check_pins_and_land(world, inst, bare);
    }
}

#[test]
fn bzx55_selection_uses_the_c_grade_at_five_ma() {
    // Vishay 85604 rev. 2.0 p. 2, in table order: min, nominal, max (mV).
    // A different device can compile and still produce an incorrect BOM.
    let rows = [
        ("2V7", 2500, 2700, 2900),
        ("3V3", 3100, 3300, 3500),
        ("4V7", 4400, 4700, 5000),
        ("5V1", 4800, 5100, 5400),
        ("5V6", 5200, 5600, 6000),
        ("6V2", 5800, 6200, 6600),
        ("8V2", 7700, 8200, 8700),
        ("9V1", 8500, 9100, 9600),
        ("10", 9400, 10000, 10600),
        ("12", 11400, 12000, 12700),
        ("15", 13800, 15000, 15600),
        ("18", 16800, 18000, 19100),
        ("33", 31000, 33000, 35000),
    ];
    let world = probe(Probe::Positive).world;
    for (suffix, min, nominal, max) in rows {
        let name = format!("diode::D_VISHAY_BZX55C{suffix}_TR");
        let device = &world.parts[&name].device;
        assert_eq!(device.name.name, "diode::VISHAY_BZX55C", "{name}");
        let args = &device.generic_args;
        let expected = [
            (UnitType::Voltage, nominal),
            (UnitType::Voltage, min),
            (UnitType::Voltage, max),
            (UnitType::Current, 5_i128),
        ];
        assert_eq!(args.len(), expected.len(), "{name}");
        for (arg, (unit, milli)) in args.iter().zip(expected) {
            let GenericArg::Unit(value, _) = arg else {
                panic!("{name} needs a measured quantity")
            };
            assert_eq!(
                (value.unit, value.femto),
                (unit, milli * 1_000_000_000_000),
                "{name}"
            );
        }
    }
}

fn check_pins_and_land(world: &cohdl::resolve::World, inst: &cohdl::ir::IrInstance, bare: &str) {
    let id = &inst.path;
    let device = &inst.device;
    let part = &world.parts[inst.part.as_ref().unwrap()];
    let land = if bare.starts_with("BZX55") {
        "diode::VISHAY_DO35_H1016"
    } else {
        "diode::VISHAY_SOD57_H1016"
    };
    assert_eq!(part.primary.footprint.as_ref().unwrap().name, land, "{id}");
    let pads = &world.footprints[land].pads;
    let pins = world.devices[device].pins_for(inst.variant.as_deref());
    let polarity = &world.resolved_impls[&("std::Polarized".into(), device.clone())];
    assert_eq!(pads.len(), 2, "{land}");
    assert_eq!(pins.len(), 2, "{id}");
    for (role, number, side) in [("Cathode", "1", -1), ("Anode", "2", 1)] {
        assert_eq!(polarity.pin_map[role], role, "{id}");
        let pin = pins.iter().find(|p| p.name.name == role).unwrap();
        assert_eq!(pin.obligation, Obligation::Required, "{id} {role}");
        assert_eq!(pin.role_or_default(), PinRole::Passive, "{id} {role}");
        assert_eq!(pin.numbers.len(), 1, "{id} {role}");
        assert_eq!(pin.numbers[0].text, number, "{id} {role}");
        let pad = pads.iter().find(|p| p.number.text == number).unwrap();
        // Length is expressed in mm. Compare micrometres exactly.
        const UM: i128 = 1_000_000_000_000;
        assert_eq!(
            (pad.x.femto, pad.y.femto),
            (side * 5080 * UM, 0),
            "{land} {role}"
        );
        let copper = &world.pads[&pad.pad.name];
        let (diameter, drill) = if bare.starts_with("BZX55") {
            (1600, 900)
        } else {
            (1800, 1100)
        };
        assert_eq!(copper.layer.unwrap().0, PadLayer::ThroughAll, "{land}");
        assert_eq!(copper.shape.unwrap().0, PadShape::Circle, "{land}");
        assert_eq!(copper.size.len(), 1);
        assert_eq!(copper.size[0].femto, diameter * UM, "{land}");
        let Some((PadDrill::Round(hole), _)) = &copper.drill else {
            panic!("{land} needs a round drill")
        };
        assert_eq!(hole.femto, drill * UM, "{land}");
        assert_eq!(
            copper.plating.unwrap().0,
            PadPlating::PlatedThroughHole,
            "{land} {role}"
        );
    }
}

// Match the complete diagnostic list in source order, including each
// instance span. Two errors on one device cannot cover a missing error.
fn check_errors(checked: Checked, code: &str, ids: impl Iterator<Item = &'static str>) {
    let instances = &checked.ir.as_ref().unwrap().instances;
    let expected: Vec<_> = ids
        .map(|id| {
            (
                code,
                Severity::Error,
                instances[&format!("Probe::{id}")].span,
            )
        })
        .collect();
    let actual: Vec<_> = checked
        .diags
        .iter()
        .map(|d| (d.code, d.severity, d.primary.span))
        .collect();
    assert_eq!(actual, expected, "{}", checked.diags.render(&checked.sm));
}

#[test]
fn grounded_cathodes_fail_polarity() {
    check_errors(
        probe(Probe::Reversed),
        "D002",
        CASES.iter().map(|row| row.0),
    );
}

#[test]
fn one_mv_above_standoff_fails_only_on_bzt03() {
    check_errors(
        probe(Probe::OverVoltage),
        "D001",
        CASES
            .iter()
            .filter(|row| row.1.starts_with("BZT03"))
            .map(|row| row.0),
    );
}
