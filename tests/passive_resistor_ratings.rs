//! Panasonic AOA0000C304 pp. 2–4, Vishay 20035 pp. 1–3,
//! Vishay Dale 31021 pp. 1–2 and 30100 pp. 1–2.
use cohdl::pipeline::{build_artifacts, check_files_in_with_deps};
use std::path::Path;

#[test]
fn exact_orders_use_nominal_power_or_the_lower_working_ceiling() {
    // MPN, milliohms, milliwatts at 70 C, independent cap in V, component ppm/K.
    let orders: [(&str, i128, i128, Option<i128>, u16); 20] = [
        ("ERJ3EKF1052V", 10_500_000, 100, Some(75), 100),
        ("ERJ3EKF1181V", 1_180_000, 100, Some(75), 100),
        ("ERJ3EKF1823V", 182_000_000, 100, Some(75), 100),
        ("ERJ3EKF3300V", 330_000, 100, Some(75), 100),
        ("ERJ3EKF7320V", 732_000, 100, Some(75), 100),
        ("CRCW06032M61FKEA", 2_610_000_000, 100, Some(75), 100),
        ("CRCW08054M70FKEA", 4_700_000_000, 125, Some(150), 100),
        ("CRCW080510M0FKEA", 10_000_000_000, 125, Some(150), 100),
        ("CRCW08054M32FKEA", 4_320_000_000, 125, Some(150), 100),
        ("CRCW08054M53FKEA", 4_530_000_000, 125, Some(150), 100),
        ("CPF310K000FKE14", 10_000_000, 3000, Some(500), 100),
        ("CPF315K000FKE14", 15_000_000, 3000, Some(500), 100),
        ("CPF31R0000FKE14", 1000, 3000, Some(500), 100),
        ("CPF320K000FKE14", 20_000_000, 3000, Some(500), 100),
        ("CPF328K000FKE14", 28_000_000, 3000, Some(500), 100),
        ("CPF36R8000FKE14", 6800, 3000, Some(500), 100),
        ("CPF38R0000FEE14", 8000, 3000, Some(500), 25),
        ("CPF38R2000FHE14", 8200, 3000, Some(500), 50),
        ("WSL1206R0400FEA", 40, 250, None, 75),
        ("WSL25123L000FEA", 3, 1000, None, 150),
    ];
    let lib = Path::new(env!("CARGO_MANIFEST_DIR")).join("lib");
    let mut project = cohdl::project::load_project_with_deps(
        &lib.join("passive"),
        &[("std".into(), lib.join("std"))],
    )
    .unwrap();
    let mut design = String::from("design Ratings {\n");
    for (i, (mpn, ..)) in orders.iter().enumerate() {
        design.push_str(&format!(
            "inst r{i}: passive::R_{mpn}\nnet a{i}: r{i}.A\nnet b{i}: r{i}.B\n"
        ));
    }
    design.push('}');
    project.files.push(("src/ratings.cohdl".into(), design));
    let mut c = check_files_in_with_deps("passive", &["std".into()], &project.files, None).unwrap();
    let out = build_artifacts(&mut c, &cohdl::lock::LockState::default());
    assert!(
        out.is_some() && !c.diags.has_errors(),
        "{}",
        c.diags.render(&c.sm)
    );

    for (i, (mpn, r, p, cap, ppm)) in orders.into_iter().enumerate() {
        let inst = &c.ir.as_ref().unwrap().instances[&format!("Ratings::r{i}")];
        let key = inst.part.as_ref().unwrap();
        let part = &c.world.parts[key];
        let (family, land) = match &mpn[..4] {
            "ERJ3" => ("panasonic_erj3ek", "PANASONIC_ERJ3EK"),
            "CPF3" => ("vishay_cpf3", "VISHAY_CPF3_H3048"),
            "CRCW" if mpn[4..].starts_with("0603") => ("vishay_dcrcw", "VISHAY_CRCW0603_REFLOW"),
            "CRCW" => ("vishay_dcrcw", "VISHAY_CRCW0805_REFLOW"),
            "WSL1" => ("vishay_wsl", "VISHAY_WSL1206_6M_200M"),
            "WSL2" => ("vishay_wsl", "VISHAY_WSL2512_1M_4M9"),
            _ => unreachable!(),
        };
        let docs = [format!("docs/{family}.evidence.md")];
        assert_eq!(c.world.docs[key], docs);
        assert_eq!(c.world.docs[&part.device.name.name], docs);
        assert_eq!(part.primary.field("mpn").unwrap().value, mpn);
        assert!(part.alts.is_empty() && part.primary.suppliers.is_empty());
        assert_eq!(
            part.primary.footprint.as_ref().unwrap().name,
            format!("passive::FP_{land}")
        );
        assert!(c.world.intents[key].contains(&format!("+/-{ppm} ppm/K")));
        let specs = &inst.specs;
        const MILLI: i128 = 1_000_000_000_000;
        assert_eq!(specs["resistance"].femto, r * MILLI, "{mpn}");
        assert_eq!(specs["power_rating"].femto, p * MILLI, "{mpn}");
        assert_eq!(specs["tolerance"].text, "1%");
        assert_eq!(
            specs.get("operating_voltage_max").map(|v| v.femto),
            cap.map(|v| v * 1000 * MILLI)
        );
        let power_mv = (p * r).isqrt();
        let mv = cap.map_or(power_mv, |v| power_mv.min(v * 1000));
        assert_eq!(specs["voltage_rating"].femto, mv * MILLI, "{mpn}");
    }
}
