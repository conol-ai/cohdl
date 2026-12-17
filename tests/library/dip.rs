//! DIP-4 land: pin order against KiCad's Package_DIP DIP-4_W7.62mm (and the
//! Sharp PC817 page-2 drawing). CoHDL's y axis points down, so pin 1 is at
//! −y (upper left). The vertical mirror that put pin 1 at +y is the defect
//! class this oracle rejects — a rotation cannot undo a reflection.

use cohdl::ast::{PadDrill, PadLayer, PadPlating, PadShape};
use cohdl::resolve::World;

/// Femto-units (10^-15 mm) per micrometre.
const UM: i128 = 1_000_000_000_000;

/// KiCad-centred DIP-4 pads in micrometres, CoHDL frame (+y down): pin 1
/// upper-left, then counter-clockwise — matching DIP-4_W7.62mm.kicad_mod
/// centres (0,0), (0,2.54), (7.62,2.54), (7.62,0) once the 0.005 mm KiCad
/// origin offset on each axis is dropped.
const DIP4_PADS: &[(&str, i128, i128)] = &[
    ("1", -3810, -1270),
    ("2", -3810, 1270),
    ("3", 3810, 1270),
    ("4", 3810, -1270),
];

fn shipped_source() -> String {
    let root = std::path::Path::new(env!("CARGO_MANIFEST_DIR"));
    std::fs::read_to_string(root.join("lib/dip/src/footprints.cohdl")).unwrap()
}

fn world_of(source: &str) -> World {
    let files = vec![("src/footprints.cohdl".to_string(), source.to_string())];
    let mut checked = cohdl::pipeline::check_files_in("dip", &files, None).unwrap();
    checked.diags.sort(&checked.sm);
    assert!(
        !checked.diags.has_errors(),
        "{}",
        checked.diags.render(&checked.sm)
    );
    checked.world
}

fn derive(source: &str, edits: &[(&str, &str)]) -> String {
    let mut out = source.to_string();
    for (from, to) in edits {
        assert_eq!(
            out.matches(from).count(),
            1,
            "defect fixture edit `{from}` must match the shipped source exactly once"
        );
        out = out.replacen(from, to, 1);
    }
    out
}

fn pad_xy(world: &World) -> Vec<(String, String, String)> {
    let fp = &world.footprints["dip::DIP4P254X762X460N"];
    fp.pads
        .iter()
        .map(|pad| {
            (
                pad.number.text.clone(),
                pad.x.text.clone(),
                pad.y.text.clone(),
            )
        })
        .collect()
}

#[test]
fn dip4_land_matches_kicad_top_view_pin_order() {
    let world = world_of(&shipped_source());
    let fp = &world.footprints["dip::DIP4P254X762X460N"];
    assert_eq!(fp.pads.len(), 4);
    for (place, (number, x, y)) in fp.pads.iter().zip(DIP4_PADS) {
        assert_eq!(place.number.text, *number);
        assert_eq!(
            (place.x.femto, place.y.femto),
            (*x * UM, *y * UM),
            "pad {number}"
        );
    }
    let pad = &world.pads["dip::P_DIP4P254X762X460N_LEAD"];
    assert_eq!(pad.shape.unwrap().0, PadShape::Circle);
    assert_eq!(pad.size[0].text, "1.6mm");
    assert_eq!(pad.layer.unwrap().0, PadLayer::ThroughAll);
    assert_eq!(pad.plating.unwrap().0, PadPlating::PlatedThroughHole);
    match &pad.drill {
        Some((PadDrill::Round(drill), _)) => assert_eq!(drill.text, "0.8mm"),
        other => panic!("unexpected DIP-4 drill: {other:?}"),
    }
    let courtyard = fp.courtyard.as_ref().expect("courtyard");
    assert_eq!(courtyard.shape.0, PadShape::Rect);
    assert_eq!(
        (courtyard.at.0.femto, courtyard.at.1.femto),
        (0, 0)
    );
    let size: Vec<i128> = courtyard.size.iter().map(|v| v.femto).collect();
    assert_eq!(size, [9730 * UM, 5590 * UM]);
}

#[test]
fn vertically_mirrored_dip4_is_rejected() {
    // The pre-fix land: pin 1 at +y (bottom-left with y down). That reflection
    // is exactly what put Sharp's pin 1 on the wrong side of the package.
    let mirrored = derive(
        &shipped_source(),
        &[
            (
                "pad 1: P_DIP4P254X762X460N_LEAD at (-3.81mm, -1.27mm)",
                "pad 1: P_DIP4P254X762X460N_LEAD at (-3.81mm, 1.27mm)",
            ),
            (
                "pad 2: P_DIP4P254X762X460N_LEAD at (-3.81mm, 1.27mm)",
                "pad 2: P_DIP4P254X762X460N_LEAD at (-3.81mm, -1.27mm)",
            ),
            (
                "pad 3: P_DIP4P254X762X460N_LEAD at (3.81mm, 1.27mm)",
                "pad 3: P_DIP4P254X762X460N_LEAD at (3.81mm, -1.27mm)",
            ),
            (
                "pad 4: P_DIP4P254X762X460N_LEAD at (3.81mm, -1.27mm)",
                "pad 4: P_DIP4P254X762X460N_LEAD at (3.81mm, 1.27mm)",
            ),
        ],
    );
    let found = pad_xy(&world_of(&mirrored));
    assert_eq!(
        found,
        [
            ("1".into(), "-3.81mm".into(), "1.27mm".into()),
            ("2".into(), "-3.81mm".into(), "-1.27mm".into()),
            ("3".into(), "3.81mm".into(), "-1.27mm".into()),
            ("4".into(), "3.81mm".into(), "1.27mm".into()),
        ]
    );
    let world = world_of(&mirrored);
    let fp = &world.footprints["dip::DIP4P254X762X460N"];
    let mismatches: Vec<_> = fp
        .pads
        .iter()
        .zip(DIP4_PADS)
        .filter(|(place, (_, x, y))| (place.x.femto, place.y.femto) != (*x * UM, *y * UM))
        .map(|(place, _)| place.number.text.clone())
        .collect();
    assert_eq!(
        mismatches,
        ["1", "2", "3", "4"],
        "a vertically mirrored DIP-4 must disagree on every pad centre"
    );
}
