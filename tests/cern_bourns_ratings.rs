//! Bourns SF-0603F Rev. L, pp. 1–3. The 50 VDC group ends at F050.
use cohdl::ast::{Obligation, PadLayer, PadPlating, PadShape, PinRole};
use cohdl::diag::Severity;
use cohdl::pipeline::{build_artifacts, check_files_in_with_deps, Checked};
use cohdl::units::UnitType;
use std::path::Path;

// Exact order, rated mA, rated mV. The 50 A interrupting rating is separate.
const ORDERS: [(&str, i128, i128); 4] = [
    ("SF-0603F050-2", 500, 50_000),
    ("SF-0603F100-2", 1000, 32_000),
    ("SF-0603F250-2", 2500, 32_000),
    ("SF-0603F300-2", 3000, 32_000),
];
const LAND: &str = "fuse::FP_BOURNS_SF0603F";

#[test]
fn sf0603f_orders_and_d001_boundaries() {
    let lib = Path::new(env!("CARGO_MANIFEST_DIR")).join("lib");
    let mut project = cohdl::project::load_project_with_deps(
        &lib.join("fuse"),
        &[("std".into(), lib.join("std"))],
    )
    .unwrap();

    // Only A has a voltage annotation, so each fuse can trigger D001 once.
    let mut probe = |delta: i128| {
        let mut design = String::from("design Probe {\n");
        for (i, (mpn, _, mv)) in ORDERS.into_iter().enumerate() {
            let code = mpn.replace('-', "_");
            design.push_str(&format!(
                "inst f{i}: fuse::FUSE_BOURNS_{code}\nnet V{i} [{}mV]: f{i}.A\nnet R{i}: f{i}.B\n",
                mv + delta
            ));
        }
        design.push_str("}\n");
        project.files.push(("src/probe.cohdl".into(), design));
        let c = check_files_in_with_deps("fuse", &["std".into()], &project.files, None).unwrap();
        project.files.pop();

        c
    };

    let mut rated = probe(0);
    let artifacts = build_artifacts(&mut rated, &cohdl::lock::LockState::default());
    assert!(
        artifacts.is_some() && rated.diags.is_empty(),
        "{}",
        rated.diags.render(&rated.sm)
    );
    check_orders(&rated);

    // Match each error to its instance. A count alone can hide a missed fuse.
    let over = probe(1);
    let instances = &over.ir.as_ref().unwrap().instances;
    let expected: Vec<_> = (0..ORDERS.len())
        .map(|i| {
            (
                "D001",
                Severity::Error,
                instances[&format!("Probe::f{i}")].span,
            )
        })
        .collect();
    let actual: Vec<_> = over
        .diags
        .iter()
        .map(|d| (d.code, d.severity, d.primary.span))
        .collect();
    assert_eq!(actual, expected, "{}", over.diags.render(&over.sm));
}

fn check_orders(c: &Checked) {
    let world = &c.world;
    let instances = &c.ir.as_ref().unwrap().instances;
    for (i, (mpn, ma, mv)) in ORDERS.into_iter().enumerate() {
        let inst = &instances[&format!("Probe::f{i}")];
        let part = &world.parts[inst.part.as_ref().unwrap()];
        assert_eq!(part.primary.field("mfr").unwrap().value, "Bourns");
        assert_eq!(part.primary.field("mpn").unwrap().value, mpn);
        assert!(
            part.alts.is_empty() && part.primary.suppliers.is_empty(),
            "{mpn}"
        );
        assert_eq!(part.primary.footprint.as_ref().unwrap().name, LAND);
        assert_eq!(
            inst.device,
            format!("fuse::BOURNS_{}", mpn.replace('-', "_"))
        );
        const MILLI: i128 = 1_000_000_000_000;
        for (field, unit, value) in [
            ("current_rating", UnitType::Current, ma),
            ("voltage_rating", UnitType::Voltage, mv),
        ] {
            let spec = &inst.specs[field];
            assert_eq!(
                (spec.unit, spec.femto),
                (unit, value * MILLI),
                "{mpn} {field}"
            );
        }
        let pins = world.devices[&inst.device].pins_for(None);
        assert_eq!(pins.len(), 2, "{mpn}");
        for (name, number) in [("A", "1"), ("B", "2")] {
            let pin = pins.iter().find(|p| p.name.name == name).unwrap();
            assert_eq!(pin.obligation, Obligation::Required);
            assert_eq!(pin.role_or_default(), PinRole::Passive);
            assert_eq!(pin.numbers.len(), 1);
            assert_eq!(pin.numbers[0].text, number, "{mpn} {name}");
        }
    }

    // The sheet leaves both ends unnumbered. Pad 1 is on the left.
    let fp = &world.footprints[LAND];
    assert_eq!(fp.pads.len(), 2);
    const UM: i128 = 1_000_000_000_000;
    for (number, x) in [("1", -725), ("2", 725)] {
        let p = fp.pads.iter().find(|p| p.number.text == number).unwrap();
        assert_eq!((p.x.femto, p.y.femto, p.rotate), (x * UM, 0, 0));
        let pad = &world.pads[&p.pad.name];
        assert_eq!(pad.layer.unwrap().0, PadLayer::TopCopper);
        assert_eq!(pad.plating.unwrap().0, PadPlating::Smd);
        assert_eq!(pad.shape.unwrap().0, PadShape::Rect);
        assert_eq!((pad.size[0].femto, pad.size[1].femto), (650 * UM, 900 * UM));
    }
}
