//! Vishay 34104 pp. 1-2 and the individual WE-TI 008.000 drawings p. 1.
use cohdl::ast::{PadDrill, PadLayer, PadPlating, PadShape, PinRole};
use cohdl::pipeline::{build_artifacts, check_files_in_with_deps};
use cohdl::units::UnitType;
use std::path::Path;

#[test]
fn exact_power_inductors_keep_distinct_ratings_and_lands() {
    let lib = Path::new(env!("CARGO_MANIFEST_DIR")).join("lib");
    let mut project = cohdl::project::load_project_with_deps(
        &lib.join("passive"),
        &[("std".into(), lib.join("std"))],
    )
    .unwrap();
    // nH, thermal current mA, typical saturation mA, typical/max mOhm, typical SRF kHz.
    let rows = [
        (
            "VISHAY",
            "IHLP2525CZER1R0M01",
            1000,
            11000,
            22000,
            9,
            10,
            55000,
        ),
        (
            "VISHAY",
            "IHLP2525CZER100M01",
            10000,
            3000,
            7000,
            102,
            105,
            16000,
        ),
        (
            "VISHAY",
            "IHLP2525CZER1R5M01",
            1500,
            9000,
            18000,
            14,
            15,
            40000,
        ),
        (
            "VISHAY",
            "IHLP2525CZER3R3M01",
            3300,
            6000,
            13500,
            28,
            30,
            30000,
        ),
        (
            "VISHAY",
            "IHLP2525CZER4R7M01",
            4700,
            5500,
            10000,
            37,
            40,
            25000,
        ),
        (
            "VISHAY",
            "IHLP2525CZER6R8M01",
            6800,
            4500,
            8000,
            54,
            60,
            21000,
        ),
        ("WE_TI", "744772022", 2200, 6700, 8000, 7, 10, 75500),
        ("WE_TI", "744772033", 3300, 6100, 6300, 9, 13, 46700),
    ];
    let mut design = String::from("design Coils {\n");
    for (i, (family, mpn, ..)) in rows.iter().enumerate() {
        design.push_str(&format!(
            "inst l{i}: passive::IND_{family}_{mpn}\nnet a{i}: l{i}.A\nnet b{i}: l{i}.B\n"
        ));
    }
    design.push('}');
    project.files.push(("src/coils.cohdl".into(), design));
    let mut c = check_files_in_with_deps("passive", &["std".into()], &project.files, None).unwrap();
    let artifacts = build_artifacts(&mut c, &cohdl::lock::LockState::default());
    assert!(
        artifacts.is_some() && !c.diags.has_errors(),
        "{}",
        c.diags.render(&c.sm)
    );
    for (i, (family, mpn, l, heat, sat, typ, max, srf)) in rows.into_iter().enumerate() {
        let smd = family == "VISHAY";
        let (mfr, land, doc, x, size, court) = if smd {
            (
                "Vishay Dale",
                "passive::FP_VISHAY_IHLP2525CZ_01",
                "docs/vishay_ihlp2525cz_01.evidence.md",
                "2.921mm",
                vec!["2.413mm", "3.429mm"],
                ["9mm", "7.5mm"],
            )
        } else {
            (
                "Wurth Elektronik",
                "passive::FP_WE_TI_8095",
                "docs/we_ti_8095.evidence.md",
                "2.5mm",
                vec!["2.4mm"],
                ["10mm", "10mm"],
            )
        };
        let inst = &c.ir.as_ref().unwrap().instances[&format!("Coils::l{i}")];
        let key = inst.part.as_ref().unwrap();
        let part = &c.world.parts[key];
        let dev = &part.device.name.name;
        for name in [key.as_str(), dev.as_str(), land] {
            assert_eq!(c.world.docs[name], [doc]);
        }
        assert_eq!(part.primary.field("mpn").unwrap().value, mpn);
        assert_eq!(part.primary.field("mfr").unwrap().value, mfr);
        assert!(part.alts.is_empty() && part.primary.suppliers.is_empty());
        assert_eq!(part.primary.footprint.as_ref().unwrap().name, land);
        let pins = c.world.devices[dev].pins_for(None);
        assert_eq!(pins.len(), 2);
        for (pin, (name, n)) in pins.iter().zip([("A", "1"), ("B", "2")]) {
            assert_eq!(pin.name.name, name);
            assert_eq!(pin.numbers.len(), 1);
            assert_eq!(pin.numbers[0].text, n);
            assert_eq!(pin.role_or_default(), PinRole::Passive);
        }
        let thermal = if smd {
            "heat_current_typ"
        } else {
            "rated_current_max"
        };
        for (name, unit, value) in [
            ("inductance", UnitType::Inductance, l * 1_000_000i128),
            (thermal, UnitType::Current, heat * 10i128.pow(12)),
            (
                "saturation_current_typ",
                UnitType::Current,
                sat * 10i128.pow(12),
            ),
            (
                "dc_resistance_typ",
                UnitType::Resistance,
                typ * 10i128.pow(12),
            ),
            (
                "dc_resistance_max",
                UnitType::Resistance,
                max * 10i128.pow(12),
            ),
            (
                "self_resonant_frequency_typ",
                UnitType::Frequency,
                srf * 10i128.pow(18),
            ),
        ] {
            assert_eq!(inst.specs[name].unit, unit, "{mpn} {name}");
            assert_eq!(inst.specs[name].femto, value, "{mpn} {name}");
        }
        assert_eq!(inst.specs.contains_key("tolerance"), smd);
        if smd {
            assert_eq!(inst.specs["tolerance"].text, "20%", "{mpn}");
            assert_eq!(
                inst.specs["operating_voltage_across"].unit,
                UnitType::Voltage,
                "{mpn}"
            );
            assert_eq!(
                inst.specs["operating_voltage_across"].femto,
                75 * 10i128.pow(15),
                "{mpn}"
            );
            assert!(!inst.specs.contains_key("rated_current_max"), "{mpn}");
        }
        let fp = &c.world.footprints[land];
        assert_eq!(fp.pads.len(), 2);
        for (p, (n, xx)) in fp
            .pads
            .iter()
            .zip([("1", format!("-{x}")), ("2", x.to_owned())])
        {
            assert_eq!(p.number.text, n);
            assert_eq!(p.x.text, xx);
            assert_eq!(p.y.text, "0mm");
            assert_eq!(p.rotate, 0);
            let pad = &c.world.pads[&p.pad.name];
            assert_eq!(
                pad.size.iter().map(|s| s.text.as_str()).collect::<Vec<_>>(),
                size
            );
            if smd {
                assert_eq!(pad.shape.unwrap().0, PadShape::Rect);
                assert_eq!(pad.layer.unwrap().0, PadLayer::TopCopper);
                assert_eq!(pad.plating.unwrap().0, PadPlating::Smd);
                assert!(pad.drill.is_none());
            } else {
                assert_eq!(pad.shape.unwrap().0, PadShape::Circle);
                assert_eq!(pad.layer.unwrap().0, PadLayer::ThroughAll);
                assert_eq!(pad.plating.unwrap().0, PadPlating::PlatedThroughHole);
                assert!(matches!(&pad.drill,Some((PadDrill::Round(d),_)) if d.text=="1.2mm"));
            }
        }
        let cty = &fp.courtyard.as_ref().unwrap().size;
        assert_eq!([cty[0].text.as_str(), cty[1].text.as_str()], court);
    }
}
