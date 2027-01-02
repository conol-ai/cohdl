//! Orderable Littelfuse chip protection parts, checked from a consuming design.

use cohdl::ast::{PadLayer, PadPlating, PadShape, PinRole};
use cohdl::lock::LockState;
use cohdl::pipeline::{build_artifacts, check_files_in_with_deps, Checked};
use cohdl::units::UnitType;
use std::path::Path;

const BASE: i128 = 1_000_000_000_000_000;
const MILLI: i128 = BASE / 1000;

#[derive(Clone, Copy)]
enum Protection {
    FastActing(i128),
    TimeDelay(i128),
    Resettable { hold_ma: i128, trip_ma: i128 },
}

fn check_device(checked: &Checked, name: &str, protection: Protection, volts: i128) {
    let world = &checked.world;
    let implements = |t: &str| {
        world
            .impls
            .iter()
            .any(|i| i.device_name.name == name && i.trait_name.name == t)
    };
    let pptc = matches!(protection, Protection::Resettable { .. });
    assert!(implements("std::TwoTerminal"), "{name}");
    assert!(!implements("std::Polarized"), "{name}");
    assert_eq!(implements("fuse::Fuse"), !pptc, "{name}");
    assert_eq!(implements("fuse::ResettablePptc"), pptc, "{name}");

    let pins = world.devices[name].pins_for(None);
    assert_eq!(pins.len(), 2, "{name}");
    for (label, number) in [("A", "1"), ("B", "2")] {
        let pin = pins.iter().find(|p| p.name.name == label).unwrap();
        assert_eq!(
            pin.role.map(|(role, _)| role),
            Some(PinRole::Passive),
            "{name}.{label}"
        );
        assert_eq!(pin.numbers.len(), 1, "{name}.{label}");
        assert_eq!(pin.numbers[0].text, number, "{name}.{label}");
    }

    let specs = &checked.ir.as_ref().unwrap().instances["Probe::dut"].specs;
    let rating = |key: &str, unit, value| {
        let spec = &specs[key];
        assert_eq!((spec.unit, spec.femto), (unit, value), "{name}.{key}");
    };
    rating("voltage_rating", UnitType::Voltage, volts * BASE);
    match protection {
        Protection::FastActing(ma) | Protection::TimeDelay(ma) => {
            rating("current_rating", UnitType::Current, ma * MILLI);
            assert!(
                !specs.contains_key("hold_current") && !specs.contains_key("trip_current"),
                "{name}"
            );
        }
        Protection::Resettable { hold_ma, trip_ma } => {
            rating("hold_current", UnitType::Current, hold_ma * MILLI);
            rating("trip_current", UnitType::Current, trip_ma * MILLI);
            assert!(!specs.contains_key("current_rating"), "{name}");
        }
    }
}

fn check_land(checked: &Checked, footprint: &str, protection: Protection) {
    let fp = &checked.world.footprints[footprint];
    assert_eq!(fp.pads.len(), 2, "{footprint}");
    assert!(fp.mount_holes.is_empty(), "{footprint}");
    // Length uses mm as its base unit. Land dimensions and gaps below are in um.
    const UM: i128 = BASE / 1000;
    let (width, height, gap) = match protection {
        // 466/468 p. 3, reflow/infrared. Use copper and gap for the exact
        // 1.330 mm offset because the overall span is rounded separately.
        Protection::FastActing(_) | Protection::TimeDelay(_) => (1140, 2030, 1520),
        // 1206L p. 4.
        Protection::Resettable { .. } => (1000, 1800, 1800),
    };
    let centre = (gap + width) * UM / 2;
    for (number, sign) in [("1", -1), ("2", 1)] {
        let place = fp.pads.iter().find(|p| p.number.text == number).unwrap();
        let label = format!("{footprint} pad {number}");
        assert_eq!(place.x.femto, sign * centre, "{label} x");
        assert_eq!(place.y.femto, 0, "{label}");
        let pad = &checked.world.pads[&place.pad.name];
        assert_eq!(pad.shape.unwrap().0, PadShape::Rect, "{label}");
        assert_eq!(pad.layer.unwrap().0, PadLayer::TopCopper, "{label}");
        assert_eq!(pad.plating.unwrap().0, PadPlating::Smd, "{label}");
        let size = (pad.size[0].femto, pad.size[1].femto);
        let oriented = match place.rotate {
            0 | 180 => size,
            90 | 270 => (size.1, size.0),
            _ => panic!("{label} must be axis-aligned"),
        };
        assert_eq!(oriented, (width * UM, height * UM), "{label}");
    }
}

fn fuse_sources() -> (Vec<String>, Vec<(String, String)>) {
    let lib = Path::new(env!("CARGO_MANIFEST_DIR")).join("lib");
    let package = lib.join("fuse");
    let (_, manifest) = cohdl::project::peek_manifest(&package).unwrap();
    let mut deps = Vec::new();
    for (name, version, _) in manifest.deps_raw.unwrap() {
        let wanted = cohdl::deps::parse_exact_version(&version).unwrap();
        let (_, dir) = cohdl::deps::available_versions(&lib.join(&name), &name)
            .unwrap()
            .into_iter()
            .find(|(v, _)| *v == wanted)
            .unwrap_or_else(|| panic!("missing {name} {version}"));
        deps.push((name, dir));
    }
    deps.sort_by_key(|(name, _)| name != "std");
    let mut names: Vec<_> = deps.iter().map(|(name, _)| name.clone()).collect();
    let mut files = cohdl::project::load_project_with_deps(&package, &deps)
        .unwrap()
        .files;
    // Import fuse as a dependency so that each probe exercises the public part.
    for (path, _) in &mut files {
        if let Some(relative) = path.strip_prefix("src/") {
            *path = format!("fuse/{relative}");
        }
    }
    names.push("fuse".into());
    (names, files)
}

#[test]
fn extra_src_directory_breaks_root_import() {
    let (names, mut files) = fuse_sources();
    for (path, _) in &mut files {
        if let Some(relative) = path.strip_prefix("fuse/") {
            *path = format!("fuse/src/{relative}");
        }
    }
    let part = "fuse::LF_0466_125NRHF";
    files.push(("src/main.cohdl".into(), format!("use {part};")));
    let checked = check_files_in_with_deps("board", &names, &files, None).unwrap();
    assert!(checked
        .diags
        .iter()
        .any(|d| d.code == "E202" && d.message.contains(part)));
}

#[test]
#[should_panic(expected = "fuse::FP_LITTELFUSE_466_REFLOW pad 1 x")]
fn reject_thousandfold_smaller_land_offset() {
    let (names, files) = fuse_sources();
    let mut checked = check_files_in_with_deps("board", &names, &files, None).unwrap();
    assert!(!checked.diags.has_errors());
    let footprint = "fuse::FP_LITTELFUSE_466_REFLOW";
    let fp = checked.world.footprints.get_mut(footprint).unwrap();
    for place in &mut fp.pads {
        place.x.femto /= 1000;
    }
    check_land(&checked, footprint, Protection::FastActing(125));
}

fn check_orders(orders: &[(&str, Protection, i128)]) {
    let (names, mut files) = fuse_sources();

    for &(mpn, protection, volts) in orders {
        let symbol = format!("LF_{}", mpn.replace(['.', '/'], "_"));
        let part_name = format!("fuse::{symbol}");
        let device = format!("fuse::DEV_{symbol}");
        let footprint = match protection {
            Protection::FastActing(_) => "fuse::FP_LITTELFUSE_466_REFLOW",
            Protection::TimeDelay(_) => "fuse::FP_LITTELFUSE_468_REFLOW",
            Protection::Resettable { .. } => "fuse::FP_LITTELFUSE_1206L_REFLOW",
        };
        let mut probe = |mv| {
            let board = format!(
                "use {part_name};
                design Probe {{
                    inst dut: {symbol}
                    net Rail [{mv}mV]: dut.A
                    net Return [gnd]: dut.B
                }}"
            );
            files.push(("src/main.cohdl".into(), board));
            let checked = check_files_in_with_deps("board", &names, &files, None).unwrap();
            files.pop();
            checked
        };
        let mut checked = probe(volts * 1000);
        assert!(
            !checked.diags.has_errors() && !checked.diags.iter().any(|d| d.code == "D001"),
            "{mpn}\n{}",
            checked.diags.render(&checked.sm)
        );
        let part = &checked.world.parts[&part_name];
        assert_eq!(part.device.name.name, device, "{mpn}");
        assert_eq!(
            part.primary.field("mfr").unwrap().value,
            "Littelfuse",
            "{mpn}"
        );
        assert_eq!(part.primary.field("mpn").unwrap().value, mpn, "{part_name}");
        assert!(
            part.alts.is_empty(),
            "{mpn} must have no automatic substitutes"
        );
        assert_eq!(
            part.primary.footprint.as_ref().unwrap().name,
            footprint,
            "{mpn}"
        );
        check_device(&checked, &device, protection, volts);
        check_land(&checked, footprint, protection);

        let artifacts = build_artifacts(&mut checked, &LockState::default()).expect("build probe");
        assert!(artifacts.bom.contains(mpn), "{mpn}");
        assert!(artifacts.netlist.contains(mpn), "{mpn}");
        assert!(
            artifacts
                .netlist
                .contains(&format!("(footprint \"{footprint}\")")),
            "{mpn}"
        );

        let over = probe(volts * 1000 + 1);
        assert!(
            over.diags.iter().any(|d| d.code == "D001"),
            "{mpn}\n{}",
            over.diags.render(&over.sm)
        );
    }
}

#[test]
fn littelfuse_466_fast_acting() {
    // 466 (2023-06-21), pp. 1 and 3. Rated mA and maximum V.
    use Protection::FastActing;
    check_orders(&[
        ("0466.125NRHF", FastActing(125), 125),
        ("0466.375NRHF", FastActing(375), 125),
        ("0466.750NRHF", FastActing(750), 63),
        ("0466004.NRHF", FastActing(4000), 32),
    ]);
}

#[test]
fn littelfuse_468_time_delay() {
    // 468 (2022-11-24), pp. 1 and 3. Rated mA and maximum V.
    use Protection::TimeDelay;
    check_orders(&[
        ("0468.500NRHF", TimeDelay(500), 63),
        ("0468001.NRHF", TimeDelay(1000), 63),
        ("0468003.NRHF", TimeDelay(3000), 32),
    ]);
}

#[test]
fn littelfuse_1206l_resettable() {
    // 1206L (2024-02-26), pp. 1 and 4. Hold/trip mA at 20 C and maximum V.
    use Protection::Resettable;
    check_orders(&[
        (
            "1206L005/60WR",
            Resettable {
                hold_ma: 50,
                trip_ma: 150,
            },
            60,
        ),
        (
            "1206L020/30YR",
            Resettable {
                hold_ma: 200,
                trip_ma: 420,
            },
            30,
        ),
        (
            "1206L035/30WR",
            Resettable {
                hold_ma: 350,
                trip_ma: 750,
            },
            30,
        ),
    ]);
}
