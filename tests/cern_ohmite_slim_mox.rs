//! Ohmite EC# 11564 pp. 73, 77 and Allied 2014 p. 1811.
use cohdl::ast::{Obligation, PadDrill, PadLayer, PadPlating, PadShape, PinRole};
use cohdl::diag::Severity;
use cohdl::pipeline::{build_artifacts, check_files_in_with_deps};
use cohdl::units::UnitType;
use std::path::Path;

// Cross-checked FE orders, megohms and upper-temperature TCR band.
const ORDERS: [(&str, i128, u16); 13] = [
    ("SM102031005FE", 10, 50),
    ("SM102032004FE", 2, 50),
    ("SM102033005FE", 30, 50),
    ("SM102035004FE", 5, 50),
    ("SM102035005FE", 50, 50),
    ("SM102035006FE", 500, 100),
    ("SM104031005FE", 10, 50),
    ("SM104031006FE", 100, 50),
    ("SM104032005FE", 20, 50),
    ("SM104033005FE", 30, 50),
    ("SM104034005FE", 40, 50),
    ("SM104035004FE", 5, 50),
    ("SM104035005FE", 50, 50),
];
const DOC: &str = "docs/ohmite_slim_mox.evidence.md";
const MILLI: i128 = 1_000_000_000_000;

#[test]
fn fe_orders_and_nominal_voltage_boundaries() {
    let lib = Path::new(env!("CARGO_MANIFEST_DIR")).join("lib");
    let mut project = cohdl::project::load_project_with_deps(
        &lib.join("passive"),
        &[("std".into(), lib.join("std"))],
    )
    .unwrap();
    let probe = |delta: i128| {
        let mut source = String::from("design Trial {\n");
        for (i, (order, mega, _)) in ORDERS.into_iter().enumerate() {
            let (mw, ceiling) = if order.starts_with("SM102") {
                (1000, 5_000_000)
            } else {
                (1500, 10_000_000)
            };
            let mv = (mega * 1_000_000_000 * mw).isqrt().min(ceiling);
            source.push_str(&format!(
                "inst r{i:02}: passive::R_OHMITE_{order}\nnet H{i:02} [{}mV]: r{i:02}.A\nnet L{i:02}: r{i:02}.B\n",
                mv + delta
            ));
        }
        source.push('}');
        source
    };
    let mut check = |delta| {
        project.files.push(("src/probe.cohdl".into(), probe(delta)));
        let result =
            check_files_in_with_deps("passive", &["std".into()], &project.files, None).unwrap();
        project.files.pop();
        result
    };
    let mut c = check(0);
    let built = build_artifacts(&mut c, &cohdl::lock::LockState::default());
    assert!(
        built.is_some() && c.diags.is_empty(),
        "{}",
        c.diags.render(&c.sm)
    );
    let w = &c.world;
    for (i, (order, mega, hot)) in ORDERS.into_iter().enumerate() {
        let inst = &c.ir.as_ref().unwrap().instances[&format!("Trial::r{i:02}")];
        let key = inst.part.as_ref().unwrap();
        let part = &w.parts[key];
        let series = &order[..7];
        let land = format!("passive::FP_OHMITE_{series}_GAUGED");
        assert_eq!(part.primary.field("mfr").unwrap().value, "Ohmite");
        assert_eq!(part.primary.field("mpn").unwrap().value, order);
        assert_eq!(part.primary.footprint.as_ref().unwrap().name, land);
        assert!(part.alts.is_empty() && part.primary.suppliers.is_empty());
        assert_eq!(inst.device, format!("passive::Ohmite{series}"));
        for name in [
            key.as_str(),
            &inst.device,
            &land,
            "passive::P_OHMITE_SM_GAUGED",
        ] {
            assert_eq!(w.docs[name], [DOC]);
        }
        assert!(w.intents[key].contains(&format!("{hot} above 85")));
        let (mw, cap, x, width) = match series {
            "SM10203" => (1000, 5_000_000, 5080, 17000),
            "SM10403" => (1500, 10_000_000, 11430, 30000),
            _ => unreachable!(),
        };
        let r = mega * 1_000_000_000;
        assert_eq!(inst.specs["tolerance"].text, "1%");
        for (field, unit, value) in [
            ("resistance", UnitType::Resistance, r),
            ("power_rating", UnitType::Power, mw),
            ("operating_voltage_max", UnitType::Voltage, cap),
            (
                "voltage_rating",
                UnitType::Voltage,
                (r * mw).isqrt().min(cap),
            ),
        ] {
            let spec = &inst.specs[field];
            assert_eq!(
                (spec.unit, spec.femto),
                (unit, value * MILLI),
                "{order} {field}"
            );
        }
        let pins = w.devices[&inst.device].pins_for(None);
        let fp = &w.footprints[&land];
        assert_eq!((pins.len(), fp.pads.len()), (2, 2));
        for (j, (name, n, dx)) in [("A", "1", -x), ("B", "2", x)].into_iter().enumerate() {
            let pin = &pins[j];
            assert_eq!(pin.name.name, name);
            assert_eq!(pin.obligation, Obligation::Required);
            assert_eq!(pin.role_or_default(), PinRole::Passive);
            assert_eq!(pin.numbers.len(), 1);
            assert_eq!(pin.numbers[0].text, n);
            let p = &fp.pads[j];
            assert_eq!(p.number.text, n);
            assert_eq!((p.x.femto, p.y.femto, p.rotate), (dx * MILLI, 0, 0));
            let pad = &w.pads[&p.pad.name];
            assert_eq!(pad.shape.unwrap().0, PadShape::Circle);
            assert_eq!(pad.layer.unwrap().0, PadLayer::ThroughAll);
            assert_eq!(pad.plating.unwrap().0, PadPlating::PlatedThroughHole);
            assert_eq!(pad.size[0].femto, 2400 * MILLI);
            let Some((PadDrill::Round(d), _)) = &pad.drill else {
                panic!("expected round PTH")
            };
            assert_eq!(d.femto, 1250 * MILLI);
            assert_eq!(p.pad.name, "passive::P_OHMITE_SM_GAUGED");
        }
        let court = fp.courtyard.as_ref().unwrap();
        // The outer edge of either root must stay in the screened projection.
        let body = if series == "SM10203" { 15500 } else { 28500 };
        let half_span = fp.pads[1].x.femto / MILLI;
        assert!(half_span + 1500 <= body / 2);
        assert_eq!(court.size[0].femto / MILLI - body, 2 * 750);
        assert_eq!(court.size[1].femto / MILLI - 3500, 2 * 750);
        assert_eq!((court.at.0.femto, court.at.1.femto), (0, 0));
        assert_eq!(
            (court.size[0].femto, court.size[1].femto),
            (width * MILLI, 5000 * MILLI)
        );
    }
    let over = check(1);
    let errors: Vec<_> = over
        .diags
        .iter()
        .map(|d| (d.code, d.severity, d.primary.span))
        .collect();
    let expected: Vec<_> = (0..ORDERS.len())
        .map(|i| {
            (
                "D001",
                Severity::Error,
                over.ir.as_ref().unwrap().instances[&format!("Trial::r{i:02}")].span,
            )
        })
        .collect();
    assert_eq!(errors, expected, "{}", over.diags.render(&over.sm));
}

#[test]
fn insertion_requires_screening_even_with_the_larger_bore() {
    // Micrometres. Both leads within 60 radially through the entire board.
    let play = |bore, lead, deviation| (bore - 50 - lead) / 2 - 50 - deviation;
    assert_eq!(play(1250, 864, 60), 58);
    assert_eq!(play(1100, 864, 60), -17);
    // Twice the radial play for an ideally centred, unselected pair.
    let pair = |lead, pitch_error| 1200 - lead - 100 - pitch_error;
    assert_eq!(pair(864, 635), -399);
    assert_eq!(pair(815, 25), 260);
    let ring = |pad, cut| (pad - 50 - cut) / 2 - 50;
    assert_eq!(ring(2400, 1400), 425);
}

#[test]
fn both_listing_links_identify_the_order_on_their_row() {
    let evidence = include_str!("../lib/passive/docs/ohmite_slim_mox.evidence.md");
    for (order, _, _) in ORDERS {
        let prefix = format!("| {order} |");
        let mut rows = evidence.lines().filter(|line| line.starts_with(&prefix));
        let row = rows.next().unwrap_or_else(|| panic!("missing {order}"));
        assert!(rows.next().is_none(), "duplicate {order}");
        assert!(row.contains(&format!(
            "https://www.ohmite.com/catalog/slim-mox-series/{order}/"
        )));
        assert!(row.contains(&format!("/en/products/detail/ohmite/{order}/")));
        assert_eq!(row.matches("https://").count(), 2);
    }
}
