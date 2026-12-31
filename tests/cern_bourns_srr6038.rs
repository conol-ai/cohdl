//! Bourns SRR6038 REV. 03/18, Electrical Characteristics and Recommended Layout, p. 1.
use cohdl::ast::{Obligation, PadLayer, PadPlating, PadShape, PinRole};
use cohdl::pipeline::{build_artifacts, check_files_in_with_deps};
use std::path::Path;

const LAND: &str = "passive::FP_BOURNS_SRR6038";
const PAD: &str = "passive::P_BOURNS_SRR6038";
const DOC: &str = "docs/bourns_srr6038.evidence.md";

// In nm, bound the entire edge, including the closest point between vertices.
// A chord with both ends on R2.70 can still cut across the opening.
fn within_arc_band((x, y): (i128, i128), (u, v): (i128, i128)) -> bool {
    let (dx, dy) = (u - x, v - y);
    let len2 = dx * dx + dy * dy;
    let foot = -(x * dx + y * dy);
    let radial = 2_700_000i128.pow(2)..=2_700_150i128.pow(2);
    dy > 0
        && radial.contains(&(x * x + y * y))
        && radial.contains(&(u * u + v * v))
        && (foot <= 0 || foot >= len2 || (x * v - y * u).pow(2) >= *radial.start() * len2)
}

#[test]
fn reject_chord_that_passes_a_vertex_only_check() {
    // Both endpoints are exactly 2.7 mm from the origin (3:4:5 triangle).
    assert!(!within_arc_band(
        (2_160_000, -1_620_000),
        (2_160_000, 1_620_000)
    ));
}

#[test]
fn orders_share_one_recessed_land_pattern() {
    // Suffix, uH, nH, max mOhm, Irms A, Isat A.
    let rows = [
        ("100Y", "10", 10_000i128, 38, "2.00", "2.05"),
        ("5R0Y", "5", 5_000, 24, "2.90", "2.95"),
        ("8R2Y", "8.2", 8_200, 34, "2.20", "2.45"),
    ];
    let lib = Path::new(env!("CARGO_MANIFEST_DIR")).join("lib");
    let mut p = cohdl::project::load_project_with_deps(
        &lib.join("passive"),
        &[("std".into(), lib.join("std"))],
    )
    .unwrap();
    let mut design = String::from("design Coils {\n");
    for (i, (suffix, ..)) in rows.iter().enumerate() {
        design.push_str(&format!(
            "inst l{i}: passive::IND_BOURNS_SRR6038_{suffix}\nnet a{i}: l{i}.A\nnet b{i}: l{i}.B\n"
        ));
    }
    design.push('}');
    p.files.push(("src/coils.cohdl".into(), design));
    let mut c = check_files_in_with_deps("passive", &["std".into()], &p.files, None).unwrap();
    let a = build_artifacts(&mut c, &cohdl::lock::LockState::default());
    assert!(
        a.is_some() && !c.diags.has_errors(),
        "{}",
        c.diags.render(&c.sm)
    );
    let w = &c.world;
    let ir = c.ir.as_ref().unwrap();
    for (i, (suffix, uh, nh, dcr, rms, sat)) in rows.into_iter().enumerate() {
        let inst = &ir.instances[&format!("Coils::l{i}")];
        let key = inst.part.as_ref().unwrap();
        let part = &w.parts[key];
        assert_eq!(inst.device, "passive::ChipInductor");
        assert_eq!(
            inst.specs["inductance"].unit,
            cohdl::units::UnitType::Inductance
        );
        assert_eq!(inst.specs["inductance"].femto, nh * 1_000_000);
        assert_eq!(part.primary.field("mfr").unwrap().value, "Bourns");
        assert_eq!(
            part.primary.field("mpn").unwrap().value,
            format!("SRR6038-{suffix}")
        );
        assert_eq!(part.primary.footprint.as_ref().unwrap().name, LAND);
        assert!(part.alts.is_empty() && part.primary.suppliers.is_empty());
        assert_eq!(w.docs[key], [DOC, "docs/chip_inductor.md"]);
        let rating=format!("{uh} uH +/-30% at 100 kHz, 0.1 V. DCR max {dcr} mOhm. Irms {rms} A (30 C typical rise). Isat {sat} A (35% typical L drop).");
        assert!(w.intents[key].starts_with(&rating), "{key}");
    }
    let pins = w.devices["passive::ChipInductor"].pins_for(None);
    let fp = &w.footprints[LAND];
    assert_eq!(pins.len(), 2);
    assert_eq!(fp.pads.len(), 2);
    assert_eq!(w.docs[LAND], [DOC]);
    assert_eq!(w.docs[PAD], [DOC]);
    for (name, num, x, angle) in [("A", "1", "-2.85mm", 180), ("B", "2", "2.85mm", 0)] {
        let pin = pins.iter().find(|p| p.name.name == name).unwrap();
        assert_eq!(pin.obligation, Obligation::Required);
        assert_eq!(pin.role_or_default(), PinRole::Passive);
        assert_eq!(pin.numbers.len(), 1);
        assert_eq!(pin.numbers[0].text, num);
        let p = fp.pads.iter().find(|p| p.number.text == num).unwrap();
        assert_eq!(p.pad.name, PAD);
        assert_eq!((p.x.text.as_str(), p.y.femto, p.rotate), (x, 0, angle));
    }
    let land = &w.pads[PAD];
    assert_eq!(land.shape.unwrap().0, PadShape::Polygon);
    assert_eq!(land.layer.unwrap().0, PadLayer::TopCopper);
    assert_eq!(land.plating.unwrap().0, PadPlating::Smd);
    assert!(land.paste.is_none() && land.mask_expansion.is_none() && land.drill.is_none());
    let nm = |f: i128| {
        assert_eq!(f % 1_000_000_000, 0);
        f / 1_000_000_000
    };
    let v: Vec<_> = land
        .vertices
        .as_ref()
        .unwrap()
        .0
        .iter()
        .map(|(x, y)| (nm(x.femto) + 2_850_000, nm(y.femto)))
        .collect();
    assert_eq!(v.len(), 134);
    assert_eq!(
        &v[..3],
        &[
            (3_650_000, -3_650_000),
            (1_050_000, -3_650_000),
            (1_050_000, -2_487_470)
        ]
    );
    for (&(x, y), &(u, t)) in v.iter().zip(v.iter().rev()) {
        assert_eq!((x, y), (u, -t));
    }
    for edge in v[2..v.len() - 2].windows(2) {
        assert!(
            edge[0].0 >= 1_050_000 && within_arc_band(edge[0], edge[1]),
            "{edge:?}"
        );
    }
    assert_eq!(v[v.len() / 2].0, 2_700_001);
    let twice: i128 = v
        .iter()
        .zip(v.iter().cycle().skip(1))
        .map(|(&(x, y), &(u, t))| x * t - y * u)
        .sum();
    // Square-corner analytic target 13.052546799 mm², allow 0.0003 mm² loss.
    assert!((26_104_493_598_000..=26_105_093_598_000).contains(&twice.abs()));
    let court = fp.courtyard.as_ref().unwrap();
    assert_eq!((court.at.0.femto, court.at.1.femto), (0, 0));
    assert_eq!(
        [nm(court.size[0].femto), nm(court.size[1].femto)],
        [4_400_000 * 2, 3_900_000 * 2]
    );
    let mods = cohdl::emit::kicad_mod::emit_kicad_mods(w, ir).unwrap();
    assert_eq!(mods.len(), 1);
    let m = &mods[0].2;
    assert_eq!(m.matches("(pad \"").count(), 2);
    assert_eq!(
        m.matches("(layers \"F.Cu\" \"F.Paste\" \"F.Mask\")")
            .count(),
        2
    );
    assert_eq!(m.matches("(gr_poly (pts ").count(), 2);
    assert_eq!(m.matches("(xy ").count(), 268);
    assert!(m.contains("(pad \"1\" smd custom (at -2.85 0 180)"));
    assert!(m.contains("(pad \"2\" smd custom (at 2.85 0)"));
}
