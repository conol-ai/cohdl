//! Vishay Draloric 20043, 17-Mar-2026, pp. 1–3 and 9.
use cohdl::pipeline::{build_artifacts, check_files_in_with_deps};
use std::path::Path;

#[test]
fn crcwhp_orders_and_initial_voltage_limits() {
    // Exact tape codes and nominal resistance in tenths of an ohm.
    let orders: [(&str, i128); 29] = [
        ("CRCW060310R0FKEAHP", 100),
        ("CRCW06033K00FKEAHP", 30000),
        ("CRCW060347R0FKEAHP", 470),
        ("CRCW08050000Z0EAHP", 0),
        ("CRCW08051K00FKEAHP", 10000),
        ("CRCW080547R0FKEAHP", 470),
        ("CRCW0805499RFKEAHP", 4990),
        ("CRCW0805680RFKEAHP", 6800),
        ("CRCW080568R0FKEAHP", 680),
        ("CRCW080582R0FKEAHP", 820),
        ("CRCW1206100RFKEAHP", 1000),
        ("CRCW120610K0FKEAHP", 100000),
        ("CRCW120612K0FKEAHP", 120000),
        ("CRCW12061K00FKEAHP", 10000),
        ("CRCW12061K10FKEAHP", 11000),
        ("CRCW12061K20JNEAHP", 12000),
        ("CRCW1206220RFKEAHP", 2200),
        ("CRCW12063K00FKEAHP", 30000),
        ("CRCW12064R70FKEAHP", 47),
        ("CRCW1206680RFKEAHP", 6800),
        ("CRCW2512100RFKEHHP", 1000),
        ("CRCW251215K0JNEGHP", 150000),
        ("CRCW2512200RFKEHHP", 2000),
        ("CRCW251233R0FKEGHP", 330),
        ("CRCW2512402RFKEGHP", 4020),
        ("CRCW2512430RFKEHHP", 4300),
        ("CRCW25125R60FKEHHP", 56),
        ("CRCW251282R0FKEHHP", 820),
        ("CRCW2512910RFKEGHP", 9100),
    ];
    let lib = Path::new(env!("CARGO_MANIFEST_DIR")).join("lib");
    let mut project = cohdl::project::load_project_with_deps(
        &lib.join("passive"),
        &[("std".into(), lib.join("std"))],
    )
    .unwrap();
    let mut design = String::from("design Hp {\n");
    for (i, (mpn, _)) in orders.iter().enumerate() {
        design.push_str(&format!(
            "inst r{i}: passive::R_{mpn}\nnet a{i}: r{i}.A\nnet b{i}: r{i}.B\n"
        ));
    }
    design.push('}');
    project.files.push(("src/hp.cohdl".into(), design));
    let mut c = check_files_in_with_deps("passive", &["std".into()], &project.files, None).unwrap();
    let out = build_artifacts(&mut c, &cohdl::lock::LockState::default());
    assert!(
        out.is_some() && !c.diags.has_errors(),
        "{}",
        c.diags.render(&c.sm)
    );

    let evidence = "docs/vishay_crcwhp.evidence.md";
    for (i, (mpn, r10)) in orders.into_iter().enumerate() {
        let inst = &c.ir.as_ref().unwrap().instances[&format!("Hp::r{i}")];
        let key = inst.part.as_ref().unwrap();
        let part = &c.world.parts[key];
        assert_eq!(c.world.docs[key], [evidence]);
        assert_eq!(c.world.docs[&part.device.name.name], [evidence]);
        assert_eq!(part.primary.field("mpn").unwrap().value, mpn);
        assert_eq!(part.primary.field("mfr").unwrap().value, "Vishay Draloric");
        assert!(part.alts.is_empty() && part.primary.suppliers.is_empty());
        let size = &mpn[4..8];
        let land = &part.primary.footprint.as_ref().unwrap().name;
        assert_eq!(land, &format!("passive::FP_VISHAY_CRCW{size}_HP"));
        // P70 and terminal rating (mW), Umax (V), G, Y, X (um).
        let (power, terminal, vmax, gap, y, x) = match size {
            "0603" => (330, 750, 75, 750, 750, 1000),
            "0805" => (500, 1500, 150, 1000, 950, 1450),
            "1206" => (750, 1500, 200, 1500, 1050, 1800),
            "2512" => (1500, 2000, 500, 5000, 1250, 3350),
            _ => unreachable!(),
        };
        let pads = &c.world.footprints[land].pads;
        assert_eq!(pads.len(), 2);
        for (pad, number, sign) in [(&pads[0], "1", -1), (&pads[1], "2", 1)] {
            let mm = |um: i32| format!("{}mm", f64::from(um) / 1000.);
            assert_eq!(pad.number.text, number);
            assert_eq!(pad.x.text, mm(sign * (gap + y) / 2));
            assert_eq!(pad.y.text, "0mm");
            assert_eq!(pad.rotate, 0);
            let size = &c.world.pads[&pad.pad.name].size;
            assert_eq!(size[0].text, mm(y));
            assert_eq!(size[1].text, mm(x));
        }
        let s = &inst.specs;
        assert_eq!(s["resistance"].femto, r10 * 100_000_000_000_000);
        if r10 == 0 {
            assert_eq!(s["current_rating"].text, "6A");
            assert_eq!(s["dc_resistance_max"].text, "5mohm");
            assert!(!s.contains_key("tolerance") && !s.contains_key("voltage_rating"));
            continue;
        }
        let (percent, ppm) = match &mpn[12..14] {
            "FK" => (1, 100),
            "JN" => (5, 200),
            _ => unreachable!(),
        };
        assert!(c.world.intents[key].contains(&format!("+/-{ppm} ppm/K")));
        assert_eq!(s["tolerance"].text, format!("{percent}%"));
        assert_eq!(s["power_rating"].text, format!("{power}mW"));
        assert_eq!(s["power_at_terminal_105C"].text, format!("{terminal}mW"));
        assert_eq!(s["operating_voltage_max"].text, format!("{vmax}V"));
        // mV squared = power in mW * R in tenths * (100 - percent).
        let mv2 = power * r10 * (100 - percent);
        let mv = s["voltage_rating"].femto / 1_000_000_000_000;
        assert!(
            mv <= vmax * 1000 && mv * mv <= mv2 && (mv + 1).pow(2) > mv2,
            "{mpn}"
        );
    }
}
