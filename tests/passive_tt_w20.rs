//! TT W20 Series 10.19, pp. 1–3. Commercial orders and local horizontal forms.
use cohdl::ast::{PadDrill, PadLayer, PadPlating, PadShape, PinRole};
use cohdl::pipeline::{build_artifacts, check_files_in_with_deps};
use std::path::Path;

#[test]
fn welwyn_orders_preserve_p25_element_limit_and_form() {
    // Commercial order registers in milliohms. Keep the original 18 W22
    // orders distinct from the five independently documented K codes.
    let original: [(&str, i128); 36] = [
        ("W21-0R12JI", 120),
        ("W21-0R18JI", 180),
        ("W21-0R68JI", 680),
        ("W21-1R00FI", 1000),
        ("W21-1R50FI", 1500),
        ("W22-0R18JI", 180),
        ("W22-0R47JI", 470),
        ("W22-0R51JI", 510),
        ("W22-0R68JI", 680),
        ("W22-10KJI", 10000000),
        ("W22-120RJI", 120000),
        ("W22-1K0JI", 1000000),
        ("W22-1R0JI", 1000),
        ("W22-1R5JI", 1500),
        ("W22-2R2JI", 2200),
        ("W22-2R7JI", 2700),
        ("W22-3K3JI", 3300000),
        ("W22-3R3JI", 3300),
        ("W22-3R9JI", 3900),
        ("W22-470RJI", 470000),
        ("W22-47RJI", 47000),
        ("W22-4R7JI", 4700),
        ("W22-5R6JI", 5600),
        ("W23-0R68JI", 680),
        ("W23-10KJI", 10000000),
        ("W23-4K7JI", 4700000),
        ("W24-10KJI", 10000000),
        ("W24-15KJI", 15000000),
        ("W24-20RJI", 20000),
        ("W24-22KJI", 22000000),
        ("W24-2R0JI", 2000),
        ("W24-33KJI", 33000000),
        ("W24-3R3JI", 3300),
        ("W24-470RJI", 470000),
        ("W24-47RJI", 47000),
        ("W24-4K7JI", 4700000),
    ];
    let additions = [
        ("W22-12KJI", 12_000_000),
        ("W22-2K0JI", 2_000_000),
        ("W22-2K2JI", 2_200_000),
        ("W22-2K4JI", 2_400_000),
        ("W22-4K7JI", 4_700_000),
    ];
    let orders: Vec<_> = original.into_iter().chain(additions).collect();
    let lib = Path::new(env!("CARGO_MANIFEST_DIR")).join("lib");
    let mut project = cohdl::project::load_project_with_deps(
        &lib.join("passive"),
        &[("std".into(), lib.join("std"))],
    )
    .unwrap();
    let mut design = String::from("design Welwyn {\n");
    for (i, (mpn, _)) in orders.iter().enumerate() {
        let name = mpn.replace('-', "_");
        design.push_str(&format!(
            "inst r{i}: passive::R_TT_{name}\nnet a{i}: r{i}.A\nnet b{i}: r{i}.B\n"
        ));
    }
    design.push('}');
    project.files.push(("src/welwyn.cohdl".into(), design));
    let mut c = check_files_in_with_deps("passive", &["std".into()], &project.files, None).unwrap();
    let out = build_artifacts(&mut c, &cohdl::lock::LockState::default());
    assert!(
        out.is_some() && !c.diags.has_errors(),
        "{}",
        c.diags.render(&c.sm)
    );

    let out = out.unwrap();
    // Check the whole W22 inventory, including any unexpected parts
    // outside the fixture (e.g. a lowercase alias or W22-240RJ).
    let mut w22: Vec<_> = c
        .world
        .parts
        .iter()
        .filter(|(key, part)| {
            key.starts_with("passive::R_TT_W22_")
                || part.device.name.name == "passive::TTWelwynW22"
                || part
                    .primary
                    .field("mpn")
                    .is_some_and(|v| v.value.starts_with("W22-"))
        })
        .map(|(_, part)| part.primary.field("mpn").unwrap().value.as_str())
        .collect();
    w22.sort_unstable();
    let mut expected: Vec<_> = orders.iter().map(|&(mpn, _)| mpn).collect();
    expected.sort_unstable();
    assert_eq!(
        w22,
        expected
            .iter()
            .copied()
            .filter(|s| s.starts_with("W22-"))
            .collect::<Vec<_>>()
    );

    // Compare complete fields, preserving case and multiplicity.
    let mut bom: Vec<_> = out
        .bom
        .lines()
        .skip(1)
        .map(|line| line.split('"').nth(3).unwrap())
        .collect();
    let mut net: Vec<_> = out
        .netlist
        .lines()
        .filter_map(|line| line.trim().strip_prefix("(field (name \"MPN\") \""))
        .map(|s| s.strip_suffix("\")").unwrap())
        .collect();
    bom.sort_unstable();
    net.sort_unstable();
    assert_eq!(bom, expected);
    assert_eq!(net, expected);

    for (i, (mpn, mohms)) in orders.into_iter().enumerate() {
        let (mw, max_mv, land, offset, width) = match &mpn[..3] {
            "W21" => (3000, 100000, "passive::FP_TT_W21_H2800", 14, "38mm"),
            "W22" => (7000, 200000, "passive::FP_TT_W22_H3600", 18, "46mm"),
            "W23" => (10500, 500000, "passive::FP_TT_W23_H5200", 26, "62mm"),
            "W24" => (14000, 750000, "passive::FP_TT_W24_H6800", 34, "78mm"),
            _ => unreachable!(),
        };
        let inst = &c.ir.as_ref().unwrap().instances[&format!("Welwyn::r{i}")];
        let key = inst.part.as_ref().unwrap();
        assert_eq!(key, &format!("passive::R_TT_{}", mpn.replace('-', "_")));
        let part = &c.world.parts[key];
        let dev = &part.device.name.name;
        assert_eq!(dev, &format!("passive::TTWelwyn{}", &mpn[..3]));
        assert_eq!(part.primary.field("mpn").unwrap().value, mpn);
        assert_eq!(part.primary.field("mfr").unwrap().value, "TT WELWYN");
        assert!(part.alts.is_empty() && part.primary.suppliers.is_empty());
        assert_eq!(part.primary.footprint.as_ref().unwrap().name, land);
        let evidence = match &mpn[..3] {
            "W21" | "W23" => "docs/tt_w21_w23.evidence.md",
            _ => "docs/tt_w20.evidence.md",
        };
        for name in [key.as_str(), dev.as_str(), land] {
            assert_eq!(c.world.docs[name], [evidence]);
        }
        let specs = &inst.specs;
        let tolerance = if mpn.ends_with("FI") { "1%" } else { "5%" };
        assert_eq!(specs["tolerance"].text, tolerance);
        for (name, milli) in [
            ("resistance", mohms),
            ("power_rating", mw),
            ("operating_voltage_max", max_mv),
            ("voltage_rating", (mw * mohms).isqrt().min(max_mv)),
        ] {
            assert_eq!(specs[name].femto, milli * 10i128.pow(12), "{mpn} {name}");
        }
        let pins = c.world.devices[dev].pins_for(None);
        let fp = &c.world.footprints[land];
        assert_eq!(pins.len(), 2);
        assert_eq!(fp.pads.len(), 2);
        for (j, (name, n, x)) in [("A", "1", -offset), ("B", "2", offset)]
            .into_iter()
            .enumerate()
        {
            let pin = &pins[j];
            assert_eq!(pin.name.name, name);
            assert_eq!(pin.role_or_default(), PinRole::Passive);
            assert_eq!(pin.numbers.len(), 1);
            assert_eq!(pin.numbers[0].text, n);
            let p = &fp.pads[j];
            assert_eq!(p.number.text, n);
            assert_eq!(p.x.text, format!("{x}mm"));
            assert_eq!(p.y.text, "0mm");
            let pad = &c.world.pads[&p.pad.name];
            assert_eq!(pad.shape.unwrap().0, PadShape::Circle);
            assert_eq!(pad.size[0].text, "2.8mm");
            assert_eq!(pad.layer.unwrap().0, PadLayer::ThroughAll);
            assert_eq!(pad.plating.unwrap().0, PadPlating::PlatedThroughHole);
            assert!(matches!(&pad.drill, Some((PadDrill::Round(d),_)) if d.text=="1.4mm"));
        }
        let size = &fp.courtyard.as_ref().unwrap().size;
        assert_eq!(
            [size[0].text.as_str(), size[1].text.as_str()],
            [width, "20mm"]
        );
    }
}
