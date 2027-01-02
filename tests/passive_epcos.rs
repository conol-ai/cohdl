//! EPCOS SIMID 0805-F, 11 November 2004, pp. 2–5, and the ChipInductor source map.
use cohdl::ast::{PadLayer, PadPlating, PadShape};
use cohdl::pipeline::{build_artifacts, check_files_in_with_deps};
use std::path::Path;

fn passive_project() -> cohdl::project::Project {
    let lib = Path::new(env!("CARGO_MANIFEST_DIR")).join("lib");
    cohdl::project::load_project_with_deps(&lib.join("passive"), &[("std".into(), lib.join("std"))])
        .unwrap()
}

#[test]
fn simid_order_codes_ratings_and_layout() {
    // Full order code, nH, fL, Qmin, fQ, IR, Rmax, fres,min (MHz, mA, ohm).
    let rows = [
        (
            "B82498F1222J000",
            2200,
            "7.96",
            20,
            "7.96",
            130,
            "1.60",
            330,
        ),
        ("B82498F3151J000", 150, "100", 45, "250", 400, "0.42", 1150),
        ("B82498F3331J000", 330, "100", 45, "250", 220, "1.50", 800),
        ("B82498F3470J000", 47, "200", 65, "500", 600, "0.13", 2000),
    ];
    let mut p = passive_project();
    let mut design = String::from("design Simid {\n");
    for (i, (mpn, ..)) in rows.iter().enumerate() {
        design.push_str(&format!(
            "inst l{i}: passive::IND_EPCOS_{mpn}\nnet a{i}: l{i}.A\nnet b{i}: l{i}.B\n"
        ));
    }
    design.push('}');
    p.files.push(("src/simid.cohdl".into(), design));
    let mut c = check_files_in_with_deps("passive", &["std".into()], &p.files, None).unwrap();
    let out = build_artifacts(&mut c, &cohdl::lock::LockState::default());
    assert!(
        out.is_some() && !c.diags.has_errors(),
        "{}",
        c.diags.render(&c.sm)
    );

    let land = "passive::FP_EPCOS_B82498F_SIMID_0805_F";
    let evidence = "docs/epcos_b82498f.evidence.md";
    assert_eq!(c.world.docs[land], [evidence]);
    for (i, (mpn, nh, fl, q, fq, ir, dcr, srf)) in rows.into_iter().enumerate() {
        let inst = &c.ir.as_ref().unwrap().instances[&format!("Simid::l{i}")];
        assert_eq!(inst.specs["inductance"].femto, nh * 1_000_000);
        let key = inst.part.as_ref().unwrap();
        let part = &c.world.parts[key];
        assert_eq!(c.world.docs[key], [evidence, "docs/chip_inductor.md"]);
        assert_eq!(part.primary.field("mfr").unwrap().value, "EPCOS");
        assert_eq!(part.primary.field("mpn").unwrap().value, mpn);
        assert!(part.alts.is_empty() && part.primary.suppliers.is_empty());
        assert_eq!(part.primary.footprint.as_ref().unwrap().name, land);
        let ratings = format!("+/-5% at {fl} MHz, Q >= {q} at {fq} MHz, IR {ir} mA, DCR <= {dcr} ohm, SRF >= {srf} MHz");
        assert!(c.world.intents[key].contains(&ratings), "{mpn}");
    }
    let fp = &c.world.footprints[land];
    assert_eq!(fp.pads.len(), 2);
    for (pad, (number, x)) in fp.pads.iter().zip([("1", "-1.05mm"), ("2", "1.05mm")]) {
        assert_eq!(pad.number.text, number);
        assert_eq!(pad.x.text, x);
        assert_eq!(pad.y.text, "0mm");
        assert_eq!(pad.rotate, 0);
        let copper = &c.world.pads[&pad.pad.name];
        assert_eq!(copper.shape.unwrap().0, PadShape::Rect);
        assert_eq!(copper.layer.unwrap().0, PadLayer::TopCopper);
        assert_eq!(copper.plating.unwrap().0, PadPlating::Smd);
        assert_eq!(copper.size[0].text, "1.1mm");
        assert_eq!(copper.size[1].text, "1.5mm");
    }
    let court = fp.courtyard.as_ref().unwrap();
    assert_eq!(court.size[0].text, "3.7mm");
    assert_eq!(court.size[1].text, "2.2mm");
}

// The index combines both declarations. A series sheet on ChipInductor
// would leak into every other series, including same-vendor matches.
#[test]
fn each_chip_inductor_has_its_own_series_source() {
    let package = Path::new(env!("CARGO_MANIFEST_DIR")).join("lib/passive");
    let p = passive_project();
    let c = check_files_in_with_deps("passive", &["std".into()], &p.files, None).unwrap();
    assert!(!c.diags.has_errors(), "{}", c.diags.render(&c.sm));
    let world = &c.world;
    let map = "docs/chip_inductor.md";
    assert_eq!(world.docs["passive::ChipInductor"], [map]);
    let mapping = std::fs::read_to_string(package.join(map)).unwrap();
    assert!(!mapping.contains("https://"));
    let sources = std::fs::read_to_string(package.join("docs/README.md")).unwrap();
    let mut seen = std::collections::BTreeSet::new();
    for (key, p) in &world.parts {
        if p.device.name.name != "passive::ChipInductor" {
            continue;
        }
        let mpn = p.primary.field("mpn").unwrap().value.as_str();
        assert!(seen.insert(mpn));
        let (file, url) = match mpn {
            "DFE201612E-2R2M=P2" => (
                "murata_dfe201612e_detailed_specification.pdf",
                "TE243A-0006_",
            ),
            "LQH2MCN3R3M52L" => (
                "murata_lqh2mcn_detailed_specification.pdf",
                "JELF243A-0060_",
            ),
            "WPN201610U4R7MT" => ("sunlord_wpn_series.pdf", "/WPN%C2%A0"),
            "0402DC-2N0XJRW" | "0402DC-3N0XJRW" | "0402DC-15NXGRW" => {
                ("coilcraft_0402dc.evidence.md", "/0402dc.pdf")
            }
            "0805CS-151XGLC" | "0805CS-470XGLC" => ("coilcraft_0805cs.evidence.md", "/0805cs.pdf"),
            "B82498F1222J000" | "B82498F3151J000" | "B82498F3331J000" | "B82498F3470J000" => (
                "epcos_b82498f.evidence.md",
                "https://media.digikey.com/pdf/Data%20Sheets/Epcos%20PDFs/B82498F.pdf",
            ),
            "DO3316P-102MLD" | "DO3316P-103MLD" | "DO3316P-104MLD" | "DO3316P-223MLD"
            | "DO3316P-332MLD" | "DO3316P-472MLD" | "DO3316P-473MLD" | "DO3316P-682MLD" => {
                ("coilcraft_do3316p.evidence.md", "/do3316p.pdf")
            }
            "SRR1260-1R5Y" | "SRR1260-221K" | "SRR1260-2R2Y" => (
                "bourns_srr1260.evidence.md",
                "https://www.bourns.com/docs/Product-Datasheets/SRR1260.pdf",
            ),
            "SRR6038-100Y" | "SRR6038-5R0Y" | "SRR6038-8R2Y" => (
                "bourns_srr6038.evidence.md",
                "https://www.bourns.com/docs/Product-Datasheets/SRR6038.pdf",
            ),
            "SDR0302-271KL" | "SDR0302-4R7ML" => (
                "bourns_sdr0302.evidence.md",
                "https://www.bourns.com/docs/product-datasheets/sdr0302.pdf",
            ),
            _ => panic!("unmapped ChipInductor {mpn}"),
        };
        let path = format!("docs/{file}");
        assert_eq!(world.docs[key], [path.as_str(), map], "{mpn}");
        let [cohdl::ast::GenericArg::Unit(l, _)] = p.device.generic_args.as_slice() else {
            panic!("expected literal inductance for {mpn}");
        };
        let land = &p.primary.footprint.as_ref().unwrap().name;
        let mfr = &p.primary.field("mfr").unwrap().value;
        let prefix = format!(
            "| {mfr} | {mpn} | {} | {} | [",
            l.text,
            land.strip_prefix("passive::").unwrap()
        );
        let cell = format!("| {mpn} |");
        let mut rows = mapping.lines().filter(|s| s.contains(&cell));
        let row = rows.next().unwrap_or_else(|| panic!("missing {mpn}"));
        assert!(rows.next().is_none(), "duplicate {mpn}");
        assert!(row.starts_with(&prefix), "{mpn}: {row}");
        assert_eq!(row.matches("](").count(), 1, "{mpn}");
        assert!(row.contains(&format!("]({file})")), "{mpn}: {row}");

        if file.starts_with("bourns_") {
            let (series, suffix) = mpn.split_once('-').unwrap();
            let hash = match series {
                "SRR1260" => "63df6a6f7b86505210bf5ceb5a374ddbccfabf002331b3cc95877dc1b38b1e5f",
                "SRR6038" => "41015c6c7799b552f1d7a604f483e3c8ded2bbfa50204c581a022e96739383f7",
                "SDR0302" => "322191373cfe11ac77363846691a5cc5da69271de58fabb4b8ad6663b2900d70",
                _ => unreachable!(),
            };
            assert_eq!(mfr, "Bourns");
            assert_eq!(key, &format!("passive::IND_BOURNS_{series}_{suffix}"));
            assert_eq!(land, &format!("passive::FP_BOURNS_{series}"));
            assert_eq!(world.docs[land], [path.as_str()]);
            assert_eq!(
                world.docs[&format!("passive::P_BOURNS_{series}")],
                [path.as_str()]
            );
            assert!(p.alts.is_empty() && p.primary.suppliers.is_empty());
            let record = std::fs::read_to_string(package.join(path)).unwrap();
            assert_eq!(record.matches(&cell).count(), 1, "{mpn}");
            let pdf = format!("]({url})");
            assert_eq!(record.matches("https://").count(), 1, "{mpn}");
            assert!(record.contains(&pdf) && record.contains(hash), "{mpn}");

            // A register row must join this exact order to one series only.
            let order = format!("`{mpn}`");
            let mut entries = sources
                .lines()
                .filter(|s| s.starts_with('|') && s.contains(&order));
            let entry = entries
                .next()
                .unwrap_or_else(|| panic!("unregistered {mpn}"));
            assert!(entries.next().is_none(), "duplicate source for {mpn}");
            assert_eq!(entry.matches("https://").count(), 1, "{mpn}");
            assert!(
                entry.contains(&pdf)
                    && entry.contains(hash)
                    && entry.contains(&format!("]({file})")),
                "{mpn}: {entry}"
            );
            continue;
        }
        if file == "coilcraft_do3316p.evidence.md" {
            // Document 179 is shared. Each order also has its own value page.
            let pdf = "https://www.coilcraft.com/getmedia/68efbd05-4ed7-4d0c-b638-adab500812f7/do3316p.pdf";
            let series = "https://www.coilcraft.com/en-us/products/power/unshielded-inductors/ferrite-drum-surface-mount/do/do3316p/";
            let record = std::fs::read_to_string(package.join(path)).unwrap();
            let value = mpn.strip_suffix("MLD").unwrap().to_ascii_lowercase();
            let page = format!("| [{mpn}]({series}{value}/) |");
            assert_eq!(record.matches(&page).count(), 1, "{mpn}");
            assert_eq!(sources.matches(pdf).count(), 1);
            assert_eq!(record.matches(pdf).count(), 1);
            for line in record.lines().filter(|s| s.contains("https://")) {
                assert!(line.contains(pdf) || line.contains(series), "{mpn}: {line}");
                assert_eq!(line.matches("https://").count(), 1);
            }
            continue;
        }
        let matches: Vec<_> = sources
            .lines()
            .filter(|s| s.contains(file) && s.contains("https://"))
            .collect();
        // Two byte-identical sources for 1153. The mirror register
        // instead uses one line per order code.
        assert_eq!(
            matches.iter().filter(|s| s.contains(mpn)).count(),
            if mpn.starts_with("0402DC-") { 2 } else { 1 },
            "{mpn}"
        );
        for line in matches {
            assert!(line.contains(url), "{mpn}: {line}");
            assert_eq!(line.matches("https://").count(), 1);
            if mpn.starts_with("B82498F") {
                assert!(line
                    .contains("41718c2204676ccfaaa701706637bb7e721ef643f4f0d8dbab22d052079a6847"));
            }
        }
        if file.ends_with(".md") {
            let record = std::fs::read_to_string(package.join(path)).unwrap();
            for line in record.lines().filter(|s| s.contains("https://")) {
                assert!(line.contains(url), "{mpn}: {line}");
            }
        }
    }
    assert_eq!(seen.len(), 28);
    assert_eq!(
        mapping
            .lines()
            .filter(|s| s.starts_with("| ") && s.contains("]("))
            .count(),
        seen.len()
    );
}
