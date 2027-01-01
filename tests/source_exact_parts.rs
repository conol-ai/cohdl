//! Exact parts backed by manufacturer documents and orderable identities.

use cohdl::ast::{PadDrill, PadLayer, PadPlating, PadShape};
use std::path::PathBuf;

fn load_package(path: &str) -> cohdl::pipeline::Checked {
    let root = PathBuf::from(env!("CARGO_MANIFEST_DIR"));
    let deps = vec![("std".to_string(), root.join("lib/std"))];
    let project = cohdl::project::load_project_with_deps(&root.join(path), &deps).unwrap();
    let mut checked = cohdl::pipeline::check_files_in_with_deps(
        &project.name,
        &["std".to_string()],
        &project.files,
        None,
    )
    .unwrap();
    checked.diags.sort(&checked.sm);
    assert!(
        !checked.diags.has_errors(),
        "{}",
        checked.diags.render(&checked.sm)
    );
    checked
}

fn assert_smd_rect(checked: &cohdl::pipeline::Checked, name: &str, size: [&str; 2]) {
    let pad = &checked.world.pads[name];
    assert_eq!(pad.shape.unwrap().0, PadShape::Rect);
    assert_eq!(pad.size[0].text, size[0]);
    assert_eq!(pad.size[1].text, size[1]);
    assert_eq!(pad.layer.unwrap().0, PadLayer::TopCopper);
    assert_eq!(pad.plating.unwrap().0, PadPlating::Smd);
}

fn assert_corner_radius(checked: &cohdl::pipeline::Checked, name: &str, radius: &str) {
    assert_eq!(
        checked.world.pads[name]
            .corner_radius
            .as_ref()
            .map(|(value, _)| value.text.as_str()),
        Some(radius)
    );
}

#[test]
fn exact_source_leds_match_manufacturer_polarity_and_lands() {
    let checked = load_package("lib/led");
    for (part_name, mpn, footprint) in [
        (
            "led::LED_XINGLIGHT_XL_1005UBC",
            "XL-1005UBC",
            "led::FP_XINGLIGHT_XL_1005UBC",
        ),
        (
            "led::LED_NATIONSTAR_NCD0402R1",
            "NCD0402R1",
            "led::FP_NATIONSTAR_NCD0402R1",
        ),
    ] {
        let part = &checked.world.parts[part_name];
        assert_eq!(part.primary.field("mpn").unwrap().value, mpn);
        assert_eq!(part.primary.footprint.as_ref().unwrap().name, footprint);
    }
    let device = &checked.world.devices["led::ChipLED"];
    let pins = device.pins_for(None);
    assert_eq!(pins[0].name.name, "Cathode");
    assert_eq!(pins[0].numbers[0].text, "1");
    assert_eq!(pins[1].name.name, "Anode");
    assert_eq!(pins[1].numbers[0].text, "2");

    assert_smd_rect(&checked, "led::P_XINGLIGHT_XL_1005UBC", ["0.3mm", "0.55mm"]);
    assert_smd_rect(&checked, "led::P_NATIONSTAR_NCD0402R1", ["0.35mm", "0.5mm"]);
    assert_smd_rect(&checked, "led::P_EVERLIGHT_17_21SURC", ["0.6mm", "1.25mm"]);
    let everlight = &checked.world.footprints["led::FP_EVERLIGHT_17_21SURC"];
    assert_eq!(everlight.pads[0].x.text, "-0.9mm");
    assert_eq!(everlight.pads[1].x.text, "0.9mm");
}

#[test]
fn exact_xfcn_header_and_lailan_fpc_match_layouts() {
    let checked = load_package("lib/connectors");
    let pz = &checked.world.parts["connectors::headers::xfcn_pz127v::CON_XFCN_PZ127V_11_04_0720"];
    assert_eq!(pz.primary.field("mpn").unwrap().value, "PZ127V-11-04-0720");
    let pz_fp = &checked.world.footprints["connectors::headers::xfcn_pz127v::FP_XFCN_PZ127V_4P"];
    let pz_x: Vec<_> = pz_fp.pads.iter().map(|pad| pad.x.text.as_str()).collect();
    assert_eq!(pz_x, ["-1.905mm", "-0.635mm", "0.635mm", "1.905mm"]);
    let pz_pad = &checked.world.pads["connectors::headers::xfcn_pz127v::P_XFCN_PZ127V_4P"];
    assert_eq!(pz_pad.size[0].text, "1.0mm");
    match &pz_pad.drill {
        Some((PadDrill::Round(drill), _)) => assert_eq!(drill.text, "0.65mm"),
        other => panic!("unexpected PZ127V drill: {other:?}"),
    }
    assert_eq!(pz_pad.layer.unwrap().0, PadLayer::ThroughAll);
    assert_eq!(pz_pad.plating.unwrap().0, PadPlating::PlatedThroughHole);

    let fpc =
        &checked.world.parts["connectors::fpc::lailan_cx01_31p::CON_LAILAN_FPC_CX01_31P0_3_GW"];
    assert_eq!(
        fpc.primary.field("mpn").unwrap().value,
        "LAIL-FPC-CX01-31P0.3-GW"
    );
    let fpc_fp =
        &checked.world.footprints["connectors::fpc::lailan_cx01_31p::FP_LAILAN_FPC_CX01_31P0_3_GW"];
    assert_eq!(fpc_fp.pads.len(), 33);
    assert_eq!(
        (
            fpc_fp.pads[0].x.text.as_str(),
            fpc_fp.pads[0].y.text.as_str(),
            fpc_fp.pads[1].x.text.as_str(),
            fpc_fp.pads[1].y.text.as_str(),
        ),
        ("-4.5mm", "1.4375mm", "-4.2mm", "-1.4375mm")
    );
    assert_eq!(fpc_fp.pads[31].number.text, "32");
    assert_eq!(fpc_fp.pads[31].x.text, "5.15mm");
    assert_eq!(fpc_fp.pads[32].number.text, "33");
    assert_eq!(fpc_fp.pads[32].x.text, "-5.15mm");
}

#[test]
fn exact_xunpu_switch_matches_normally_open_two_pad_drawing() {
    let checked = load_package("lib/switches");
    let part = &checked.world.parts["switches::SW_XUNPU_TS_1088R_02026"];
    assert_eq!(part.primary.field("mfr").unwrap().value, "XUNPU");
    assert_eq!(part.primary.field("mpn").unwrap().value, "TS-1088R-02026");
    assert_smd_rect(&checked, "switches::P_XUNPU_TS_1088R", ["1.05mm", "2.0mm"]);
    let footprint = &checked.world.footprints["switches::FP_XUNPU_TS_1088R"];
    assert_eq!(footprint.pads[0].x.text, "-2.225mm");
    assert_eq!(footprint.pads[1].x.text, "2.225mm");
}

#[test]
fn hirose_ufl_matches_locked_kicad_roundrect_geometry() {
    let checked = load_package("lib/connectors");
    let module = "connectors::coax::hirose_ufl";
    let part = &checked.world.parts[&format!("{module}::CON_HIROSE_UFL_R_SMT_1_10")];
    assert_eq!(
        part.primary.field("mpn").map(|field| field.value.as_str()),
        Some("U.FL-R-SMT-1(10)")
    );
    assert_smd_rect(
        &checked,
        &format!("{module}::P_HIROSE_UFL_SIGNAL"),
        ["1.05mm", "1.0mm"],
    );
    assert_corner_radius(
        &checked,
        &format!("{module}::P_HIROSE_UFL_SIGNAL"),
        "0.25mm",
    );
    assert_smd_rect(
        &checked,
        &format!("{module}::P_HIROSE_UFL_GROUND"),
        ["2.2mm", "1.05mm"],
    );
    assert_corner_radius(
        &checked,
        &format!("{module}::P_HIROSE_UFL_GROUND"),
        "0.25mm",
    );

    let footprint = &checked.world.footprints[&format!("{module}::FP_HIROSE_UFL_R_SMT_1")];
    assert_eq!(footprint.pads.len(), 3);
    let placements = footprint
        .pads
        .iter()
        .map(|pad| {
            (
                pad.number.text.as_str(),
                pad.x.text.as_str(),
                pad.y.text.as_str(),
            )
        })
        .collect::<Vec<_>>();
    assert_eq!(
        placements,
        [
            ("1", "-1.05mm", "0mm"),
            ("2", "0.475mm", "-1.475mm"),
            ("2", "0.475mm", "1.475mm"),
        ]
    );
}

#[test]
fn max16054_matches_locked_kicad_roundrect_geometry() {
    let checked = load_package("lib/switches");
    let part = &checked.world.parts["switches::PUSHBUTTON_CTRL_MAX16054AZT_T"];
    assert_eq!(
        part.primary.field("mpn").map(|field| field.value.as_str()),
        Some("MAX16054AZT+T")
    );
    assert_smd_rect(
        &checked,
        "switches::P_MAX16054_SOT23_6_LEAD",
        ["1.325mm", "0.6mm"],
    );
    assert_corner_radius(&checked, "switches::P_MAX16054_SOT23_6_LEAD", "0.15mm");

    let footprint = &checked.world.footprints["switches::FP_MAX16054_THIN_SOT23_6"];
    assert_eq!(footprint.pads.len(), 6);
    let placements = footprint
        .pads
        .iter()
        .map(|pad| {
            (
                pad.number.text.as_str(),
                pad.x.text.as_str(),
                pad.y.text.as_str(),
            )
        })
        .collect::<Vec<_>>();
    assert_eq!(
        placements,
        [
            ("1", "-1.1375mm", "-0.95mm"),
            ("2", "-1.1375mm", "0mm"),
            ("3", "-1.1375mm", "0.95mm"),
            ("4", "1.1375mm", "0.95mm"),
            ("5", "1.1375mm", "0mm"),
            ("6", "1.1375mm", "-0.95mm"),
        ]
    );
}

#[test]
fn exact_alps_sktd_switch_matches_side_push_land() {
    let checked = load_package("lib/switches");
    for (part_name, mpn) in [
        ("switches::SW_ALPS_SKTDLDE010", "SKTDLDE010"),
        ("switches::SW_ALPS_SKTDLGE010", "SKTDLGE010"),
    ] {
        let part = &checked.world.parts[part_name];
        assert_eq!(part.primary.field("mfr").unwrap().value, "Alps Alpine");
        assert_eq!(part.primary.field("mpn").unwrap().value, mpn);
        assert_eq!(
            part.primary.footprint.as_ref().unwrap().name,
            "switches::FP_ALPS_SKTD"
        );
    }
    // Alps Alpine SKTD Drawing No.1: 0.7 x 1.1 terminals and a 1.4 x 1.1
    // centre hold-down, both rectangular SMD.
    assert_smd_rect(
        &checked,
        "switches::P_ALPS_SKTD_TERMINAL",
        ["0.7mm", "1.1mm"],
    );
    assert_smd_rect(&checked, "switches::P_ALPS_SKTD_HOLD", ["1.4mm", "1.1mm"]);
    for boss in [
        "switches::P_ALPS_SKTD_BOSS_LEFT",
        "switches::P_ALPS_SKTD_BOSS_RIGHT",
    ] {
        let pad = &checked.world.pads[boss];
        assert_eq!(pad.layer.unwrap().0, PadLayer::ThroughAll);
        assert_eq!(pad.plating.unwrap().0, PadPlating::PlatedThroughHole);
        match pad.drill.as_ref() {
            Some((PadDrill::Round(drill), _)) => assert_eq!(drill.text, "0.55mm"),
            other => panic!("expected a round 0.55 mm drill, got {other:?}"),
        }
    }
    let footprint = &checked.world.footprints["switches::FP_ALPS_SKTD"];
    let placements = footprint
        .pads
        .iter()
        .map(|pad| {
            (
                pad.number.text.as_str(),
                pad.pad.name.as_str(),
                pad.x.text.as_str(),
                pad.y.text.as_str(),
            )
        })
        .collect::<Vec<_>>();
    assert_eq!(
        placements,
        [
            ("1", "switches::P_ALPS_SKTD_TERMINAL", "1.4mm", "0.925mm"),
            ("2", "switches::P_ALPS_SKTD_TERMINAL", "-1.4mm", "0.925mm"),
            ("MP", "switches::P_ALPS_SKTD_HOLD", "0mm", "1.075mm"),
            (
                "MP",
                "switches::P_ALPS_SKTD_BOSS_LEFT",
                "-1.85mm",
                "-0.425mm"
            ),
            (
                "MP",
                "switches::P_ALPS_SKTD_BOSS_RIGHT",
                "1.85mm",
                "-0.425mm"
            ),
        ]
    );
}

#[test]
fn exact_mornsun_urb_ymd_modules_match_the_page6_layout() {
    let checked = load_package("lib/dcdc");
    for (part_name, mpn) in [
        ("dcdc::DCDC_URB2403YMD_6WR3", "URB2403YMD-6WR3"),
        ("dcdc::DCDC_URB2405YMD_6WR3", "URB2405YMD-6WR3"),
        ("dcdc::DCDC_URB2409YMD_6WR3", "URB2409YMD-6WR3"),
        ("dcdc::DCDC_URB2412YMD_6WR3", "URB2412YMD-6WR3"),
        ("dcdc::DCDC_URB2415YMD_6WR3", "URB2415YMD-6WR3"),
        ("dcdc::DCDC_URB2424YMD_6WR3", "URB2424YMD-6WR3"),
        ("dcdc::DCDC_URB4803YMD_6WR3", "URB4803YMD-6WR3"),
        ("dcdc::DCDC_URB4805YMD_6WR3", "URB4805YMD-6WR3"),
        ("dcdc::DCDC_URB4812YMD_6WR3", "URB4812YMD-6WR3"),
        ("dcdc::DCDC_URB4815YMD_6WR3", "URB4815YMD-6WR3"),
        ("dcdc::DCDC_URB4824YMD_6WR3", "URB4824YMD-6WR3"),
    ] {
        let part = &checked.world.parts[part_name];
        assert_eq!(
            part.primary.field("mfr").unwrap().value,
            "MORNSUN Guangzhou Science & Technology"
        );
        assert_eq!(part.primary.field("mpn").unwrap().value, mpn);
        assert_eq!(
            part.primary.footprint.as_ref().unwrap().name,
            "dcdc::YMD5P254X2032X1170N"
        );
    }
    // Mornsun URB_YMD-6WR3 page 6: recommended layout grids dia 1.50 mm
    // holes on 2.54 mm, so the pad is this library's 0.4 mm annulus.
    let pad = &checked.world.pads["dcdc::P_YMD_6WR3_LEAD"];
    assert_eq!(pad.shape.unwrap().0, PadShape::Circle);
    assert_eq!(pad.size[0].text, "2.3mm");
    assert_eq!(pad.layer.unwrap().0, PadLayer::ThroughAll);
    assert_eq!(pad.plating.unwrap().0, PadPlating::PlatedThroughHole);
    match pad.drill.as_ref() {
        Some((PadDrill::Round(drill), _)) => assert_eq!(drill.text, "1.5mm"),
        other => panic!("expected a round 1.5 mm drill, got {other:?}"),
    }
    // Page 6 top view: pin 1 above pin 2 at (-10.16, +2.54) and
    // (-10.16, -2.54), pin 5 above pin 4 above pin 3 at (+10.16, +10.16),
    // (+10.16, 0) and (+10.16, -10.16).
    let footprint = &checked.world.footprints["dcdc::YMD5P254X2032X1170N"];
    let placements = footprint
        .pads
        .iter()
        .map(|pad| {
            (
                pad.number.text.as_str(),
                pad.pad.name.as_str(),
                pad.x.text.as_str(),
                pad.y.text.as_str(),
            )
        })
        .collect::<Vec<_>>();
    assert_eq!(
        placements,
        [
            ("1", "dcdc::P_YMD_6WR3_LEAD", "-10.16mm", "2.54mm"),
            ("2", "dcdc::P_YMD_6WR3_LEAD", "-10.16mm", "-2.54mm"),
            ("3", "dcdc::P_YMD_6WR3_LEAD", "10.16mm", "-10.16mm"),
            ("4", "dcdc::P_YMD_6WR3_LEAD", "10.16mm", "0mm"),
            ("5", "dcdc::P_YMD_6WR3_LEAD", "10.16mm", "10.16mm"),
        ]
    );
}

#[test]
fn exact_ti_tps6293x_parts_match_the_page49_layout() {
    let checked = load_package("lib/dcdc");
    for (part_name, device_name, mpn) in [
        (
            "dcdc::DCDC_TPS62932DRLR",
            "dcdc::TPS6293X_SS",
            "TPS62932DRLR",
        ),
        (
            "dcdc::DCDC_TPS62933DRLR",
            "dcdc::TPS6293X_SS",
            "TPS62933DRLR",
        ),
        (
            "dcdc::DCDC_TPS62933FDRLR",
            "dcdc::TPS6293X_SS",
            "TPS62933FDRLR",
        ),
        (
            "dcdc::DCDC_TPS62933PDRLR",
            "dcdc::TPS6293X_PG",
            "TPS62933PDRLR",
        ),
        (
            "dcdc::DCDC_TPS62933ODRLR",
            "dcdc::TPS6293X_PG",
            "TPS62933ODRLR",
        ),
    ] {
        let part = &checked.world.parts[part_name];
        assert_eq!(
            part.primary.field("mfr").unwrap().value,
            "Texas Instruments"
        );
        assert_eq!(part.primary.field("mpn").unwrap().value, mpn);
        assert_eq!(part.device.name.name, device_name);
        assert_eq!(
            part.primary.footprint.as_ref().unwrap().name,
            "dcdc::FP_TI_DRL0008A"
        );
    }
    // SLUSEA4D p49: 8X 0.67 x 0.3 mm lands on a 0.5 mm pitch, the two
    // columns (1.48) mm apart.
    assert_smd_rect(&checked, "dcdc::P_TPS6293X_DRL_LEAD", ["0.67mm", "0.3mm"]);
    let footprint = &checked.world.footprints["dcdc::FP_TI_DRL0008A"];
    let placements = footprint
        .pads
        .iter()
        .map(|pad| {
            (
                pad.number.text.as_str(),
                pad.pad.name.as_str(),
                pad.x.text.as_str(),
                pad.y.text.as_str(),
            )
        })
        .collect::<Vec<_>>();
    assert_eq!(
        placements,
        [
            ("1", "dcdc::P_TPS6293X_DRL_LEAD", "-0.74mm", "0.75mm"),
            ("2", "dcdc::P_TPS6293X_DRL_LEAD", "-0.74mm", "0.25mm"),
            ("3", "dcdc::P_TPS6293X_DRL_LEAD", "-0.74mm", "-0.25mm"),
            ("4", "dcdc::P_TPS6293X_DRL_LEAD", "-0.74mm", "-0.75mm"),
            ("5", "dcdc::P_TPS6293X_DRL_LEAD", "0.74mm", "-0.75mm"),
            ("6", "dcdc::P_TPS6293X_DRL_LEAD", "0.74mm", "-0.25mm"),
            ("7", "dcdc::P_TPS6293X_DRL_LEAD", "0.74mm", "0.25mm"),
            ("8", "dcdc::P_TPS6293X_DRL_LEAD", "0.74mm", "0.75mm"),
        ]
    );
}

#[test]
fn exact_ti_tps6282x_parts_match_the_page30_layout() {
    let checked = load_package("lib/dcdc");
    for (part_name, device_name, mpn) in [
        ("dcdc::DCDC_TPS62821DLCR", "dcdc::TPS6282X", "TPS62821DLCR"),
        ("dcdc::DCDC_TPS62822DLCR", "dcdc::TPS6282X", "TPS62822DLCR"),
        ("dcdc::DCDC_TPS62823DLCR", "dcdc::TPS6282X", "TPS62823DLCR"),
    ] {
        let part = &checked.world.parts[part_name];
        assert_eq!(
            part.primary.field("mfr").unwrap().value,
            "Texas Instruments"
        );
        assert_eq!(part.primary.field("mpn").unwrap().value, mpn);
        assert_eq!(part.device.name.name, device_name);
        assert_eq!(
            part.primary.footprint.as_ref().unwrap().name,
            "dcdc::FP_TI_DLC0008B"
        );
    }
    // SLVSDV6C p30: 8X 0.6 x 0.25 mm lands on a (0.5) mm pitch, the two
    // columns (1.3) mm apart.
    assert_smd_rect(&checked, "dcdc::P_TPS6282X_DLC_LEAD", ["0.6mm", "0.25mm"]);
    let footprint = &checked.world.footprints["dcdc::FP_TI_DLC0008B"];
    let placements = footprint
        .pads
        .iter()
        .map(|pad| {
            (
                pad.number.text.as_str(),
                pad.pad.name.as_str(),
                pad.x.text.as_str(),
                pad.y.text.as_str(),
            )
        })
        .collect::<Vec<_>>();
    assert_eq!(
        placements,
        [
            ("1", "dcdc::P_TPS6282X_DLC_LEAD", "-0.65mm", "0.75mm"),
            ("2", "dcdc::P_TPS6282X_DLC_LEAD", "-0.65mm", "0.25mm"),
            ("3", "dcdc::P_TPS6282X_DLC_LEAD", "-0.65mm", "-0.25mm"),
            ("4", "dcdc::P_TPS6282X_DLC_LEAD", "-0.65mm", "-0.75mm"),
            ("5", "dcdc::P_TPS6282X_DLC_LEAD", "0.65mm", "-0.75mm"),
            ("6", "dcdc::P_TPS6282X_DLC_LEAD", "0.65mm", "-0.25mm"),
            ("7", "dcdc::P_TPS6282X_DLC_LEAD", "0.65mm", "0.25mm"),
            ("8", "dcdc::P_TPS6282X_DLC_LEAD", "0.65mm", "0.75mm"),
        ]
    );
}
