//! Manufacturer-specific passives. Compare the expanded ratings with the
//! order codes and check the land independently of generated catalog parts.
use cohdl::ast::{PadLayer, PadPlating, PadShape};
use cohdl::pipeline::{build_artifacts, check_files_in_with_deps};
use std::path::Path;

#[test]
fn exact_order_codes_and_ratings() {
    // Vishay 20035 pp. 1-3 and 30100 pp. 1-2. Resistance in milliohms.
    let resistors: [(&str, i128, i128); 17] = [
        ("CRCW2512100KFKEG", 100_000_000, 1),
        ("CRCW251210K0FKEG", 10_000_000, 1),
        ("CRCW2512121RFKEG", 121_000, 1),
        ("CRCW2512150RFKEG", 150_000, 1),
        ("CRCW2512196KFKEG", 196_000_000, 1),
        ("CRCW25121K20JNEG", 1_200_000, 5),
        ("CRCW251230R1FKEG", 30_100, 1),
        ("CRCW251249R9FKEG", 49_900, 1),
        ("CRCW251261R9FKEG", 61_900, 1),
        ("CRCW251266R5FKEG", 66_500, 1),
        ("CRCW251275K0FKEG", 75_000_000, 1),
        ("WSL25125L000FEA", 5, 1),
        ("WSL2512R0100FEA", 10, 1),
        ("WSL2512R0200FEA", 20, 1),
        ("WSL2512R0300FEA", 30, 1),
        ("WSL2512R0500FEA", 50, 1),
        ("WSL2512R0700FEA", 70, 1),
    ];
    let lib = Path::new(env!("CARGO_MANIFEST_DIR")).join("lib");
    let mut p = cohdl::project::load_project_with_deps(
        &lib.join("passive"),
        &[("std".into(), lib.join("std"))],
    )
    .unwrap();
    let mut design = String::from("design Exact {\n");
    for (i, (mpn, _, _)) in resistors.iter().enumerate() {
        design.push_str(&format!(
            "inst r{i}: passive::R_{mpn}\nnet a{i}: r{i}.A\nnet b{i}: r{i}.B\n"
        ));
    }
    design.push_str(
        "inst cv: passive::IND_BOURNS_CV201210_330K
        inst dc: passive::IND_COILCRAFT_0402DC_15NXGRW
        net FIRST: cv.A
        net LINK: cv.B, dc.A
        net LAST: dc.B
    }",
    );
    p.files.push(("src/exact.cohdl".into(), design));
    let mut c = check_files_in_with_deps("passive", &["std".into()], &p.files, None).unwrap();
    let out = build_artifacts(&mut c, &cohdl::lock::LockState::default());
    assert!(
        out.is_some() && !c.diags.has_errors(),
        "{}",
        c.diags.render(&c.sm)
    );
    let instances = &c.ir.as_ref().unwrap().instances;
    let check_part = |name: &str, maker: &str, mpn: &str, land: &str| {
        let inst = &instances[&format!("Exact::{name}")];
        let part = &c.world.parts[inst.part.as_ref().unwrap()];
        assert!(part.alts.is_empty() && part.primary.suppliers.is_empty());
        assert_eq!(part.primary.field("mpn").unwrap().value, mpn);
        assert_eq!(part.primary.field("mfr").unwrap().value, maker);
        assert_eq!(
            part.primary.footprint.as_ref().unwrap().name,
            format!("passive::FP_{land}")
        );
        &inst.specs
    };
    for (i, (mpn, milliohms, percent)) in resistors.into_iter().enumerate() {
        let (land, step_uv) = match milliohms {
            5 => ("VISHAY_WSL2512_5M_6M9", 1),
            10..=70 => ("VISHAY_WSL2512_7M_500M", 1),
            _ => ("VISHAY_CRCW2512_REFLOW", 1000),
        };
        let specs = check_part(&format!("r{i}"), "Vishay", mpn, land);
        assert_eq!(specs["resistance"].femto, milliohms * 1_000_000_000_000);
        assert_eq!(specs["tolerance"].text, format!("{percent}%"));
        assert_eq!(specs["power_rating"].text, "1W");
        // At 1 W, V^2 in microvolts squared = milliohms * 10^9.
        let limit = milliohms * (100 - percent) * 10_000_000;
        let uv = limit.isqrt() / step_uv * step_uv;
        assert_eq!(specs["voltage_rating"].femto, uv * 1_000_000_000, "{mpn}");
    }
    let cv = check_part("cv", "Bourns", "CV201210-330K", "BOURNS_CV201210");
    assert_eq!(cv["inductance"].text, "33uH");
    assert_eq!(cv["tolerance"].text, "10%");
    assert_eq!(cv["current_rating"].text, "5mA");
    assert_eq!(cv["dc_resistance_max"].text, "1.25ohm");
    let dc = check_part(
        "dc",
        "Coilcraft",
        "0402DC-15NXGRW",
        "COILCRAFT_0402DC_15NXGRW",
    );
    assert_eq!(dc["inductance"].text, "15nH");
    let map = "docs/chip_inductor.md";
    let sheet = "docs/coilcraft_0402dc.evidence.md";
    assert_eq!(c.world.docs["passive::ChipInductor"], [map]);
    assert_eq!(
        c.world.docs["passive::IND_COILCRAFT_0402DC_15NXGRW"],
        [sheet, map]
    );
    assert_eq!(
        c.world.docs["passive::FP_COILCRAFT_0402DC_15NXGRW"],
        [sheet]
    );

    // Micrometres, in the top-side frame. Gap comes directly from the
    // drawings, independent of the generator's centre ledger.
    const UM: i128 = 1_000_000_000_000;
    for (land, length, width, gap, body_width) in [
        ("BOURNS_CV201210", 1000, 1000, 1000, 1450),
        ("COILCRAFT_0402DC_15NXGRW", 360, 660, 610, 660),
        ("VISHAY_CRCW2512_REFLOW", 1450, 3500, 4750, 3300),
        ("VISHAY_WSL2512_5M_6M9", 2110, 3680, 3180, 3434),
        ("VISHAY_WSL2512_7M_500M", 1650, 3680, 4060, 3434),
    ] {
        let fp = &c.world.footprints[&format!("passive::FP_{land}")];
        assert!(fp.mount_holes.is_empty());
        assert_eq!(fp.pads.len(), 2);
        for (p, (number, sign)) in fp.pads.iter().zip([("1", -1), ("2", 1)]) {
            assert_eq!(p.number.text, number);
            assert_eq!(p.x.femto * 2, sign * (length + gap) * UM, "{land}");
            assert_eq!((p.y.femto, p.rotate), (0, 0));
            let pad = &c.world.pads[&p.pad.name];
            assert_eq!(pad.shape.unwrap().0, PadShape::Rect);
            assert_eq!(pad.layer.unwrap().0, PadLayer::TopCopper);
            assert_eq!(pad.plating.unwrap().0, PadPlating::Smd);
            assert!(pad.drill.is_none());
            assert_eq!(pad.size[0].femto, length * UM);
            assert_eq!(pad.size[1].femto, width * UM);
        }
        let court = fp.courtyard.as_ref().unwrap();
        assert_eq!(court.shape.0, PadShape::Rect);
        assert_eq!((court.at.0.femto, court.at.1.femto), (0, 0));
        assert!(court.size[0].femto >= (2 * length + gap + 500) * UM);
        assert!(court.size[1].femto >= (width.max(body_width) + 500) * UM);
    }

    // At 1.72 mm pitch, widening both existing courtyards would turn
    // 0.11 mm clearance into 0.11 mm overlap. Keep that migration separate.
    for value in ["2N0", "3N0"] {
        let part = &c.world.parts[&format!("passive::IND_{value}_COILCRAFT_0402DC")];
        assert_eq!(
            part.primary.footprint.as_ref().unwrap().name,
            "passive::FP_COILCRAFT_0402DC"
        );
    }
    for (land, width) in [
        ("FP_COILCRAFT_0402DC", 1610),
        ("FP_COILCRAFT_0402DC_15NXGRW", 1830),
    ] {
        let fp = &c.world.footprints[&format!("passive::{land}")];
        let court = fp.courtyard.as_ref().unwrap();
        assert_eq!(court.size[0].femto, width * UM);
        assert_eq!(court.size[1].femto, 1160 * UM);
    }
}
