//! Regression checks for the exact orders in the CERN comparison.
//! Run inside the existing library walk so that each package is resolved once.
use cohdl::{ast::PartDef, resolve::World};
use std::collections::{BTreeMap, BTreeSet};

const ORDERS: &str = include_str!("../../docs/library/cern-793/parts.tsv");
const FOLLOW_UP: &str = include_str!("../../docs/library/cern-62/parts.tsv");

pub fn device_and_pins(part: &PartDef, world: &World) -> (String, String) {
    let variant = part.device.variant.as_ref().map(|v| v.name.as_str());
    let device = &part.device.name.name;
    let mut pins = world.devices[device]
        .pins_for(variant)
        .iter()
        .map(|pin| {
            let mut numbers = pin
                .numbers
                .iter()
                .map(|n| n.text.as_str())
                .collect::<Vec<_>>();
            numbers.sort_unstable();
            format!(
                "{}={}:{}:{}",
                pin.name.name,
                numbers.join(","),
                pin.role_or_default().name(),
                pin.obligation.keyword()
            )
        })
        .collect::<Vec<_>>();
    pins.sort_unstable();
    (
        format!("{}[{}]", device, variant.unwrap_or("-")),
        cohdl::hash::sha256_hex(pins.join("|").as_bytes()),
    )
}

type Row = [&'static str; 9];

pub fn inventory() -> BTreeMap<&'static str, Vec<Row>> {
    let mut by_package = BTreeMap::new();
    let mut ids = BTreeSet::new();
    let mut declarations = BTreeSet::new();
    let mut options = 0;
    for line in ORDERS.lines().skip(1) {
        let row: Row = line
            .split('\t')
            .collect::<Vec<_>>()
            .try_into()
            .expect("nine columns");
        let [id, original, package, part, _, order, ..] = row;
        assert!(ids.insert(id), "duplicate id {id}");
        assert!(
            declarations.insert((package, part)),
            "duplicate part {part}"
        );
        if id.starts_with('K') {
            // A complete Part Number is a separate order. Never fill in the
            // shorter Manufacturer Part Number with an assumed suffix.
            assert_ne!(original, order, "{id}");
            options += 1;
        } else {
            assert!(id.starts_with('R'), "{id}");
            assert_eq!(original, order, "{id}");
        }
        by_package.entry(package).or_insert_with(Vec::new).push(row);
    }
    assert_eq!((ids.len(), options), (793, 46));

    let mut exact = 0;
    let mut packaged = 0;
    for line in FOLLOW_UP.lines().skip(1) {
        let row: Row = line
            .split('\t')
            .collect::<Vec<_>>()
            .try_into()
            .expect("nine columns");
        let [id, original, package, part, mfr, order, ..] = row;
        assert!(
            id.starts_with('R') && ids.insert(id),
            "invalid or duplicate {id}"
        );
        assert!(
            declarations.insert((package, part)),
            "duplicate part {part}"
        );
        if mfr == "Nexperia" {
            // These source names lack a packing suffix. Test the separately
            // documented order without assigning it to the short name.
            assert!(original.starts_with("BZV55-"), "{id}");
            assert_eq!(order, format!("{original},115"), "{id}");
            packaged += 1;
        } else {
            assert_eq!(original, order, "{id}");
            exact += 1;
        }
        by_package.entry(package).or_default().push(row);
    }
    assert_eq!((exact, packaged), (30, 32));
    add_te_orders(&mut ids, &mut declarations, &mut by_package);
    add_littelfuse_orders(&mut ids, &mut declarations, &mut by_package);
    add_smc_orders(&mut ids, &mut declarations, &mut by_package);
    add_smf_orders(&mut ids, &mut declarations, &mut by_package);
    add_vishay_axial_orders(&mut ids, &mut declarations, &mut by_package);
    add_drum_orders(&mut ids, &mut declarations, &mut by_package);
    add_bourns_ohmite_orders(&mut ids, &mut declarations, &mut by_package);
    by_package
}

const TE: &str = include_str!("../../docs/library/cern-te/parts.tsv");

fn add_te_orders(
    ids: &mut BTreeSet<&'static str>,
    declarations: &mut BTreeSet<(&'static str, &'static str)>,
    by_package: &mut BTreeMap<&'static str, Vec<Row>>,
) {
    let mut numbers = BTreeSet::new();
    let mut axial = 0;
    for line in TE.lines().skip(1) {
        let row: Row = line
            .split('\t')
            .collect::<Vec<_>>()
            .try_into()
            .expect("nine columns");
        let [id, source, package, part, mfr, order, land, ..] = row;
        assert!(id.starts_with('R') && ids.insert(id), "{id}");
        assert!(
            !matches!(id, "R11200" | "R11065" | "R11066" | "R11069"),
            "held {id}"
        );
        assert!(declarations.insert((package, part)), "{id}");
        assert_eq!((package, mfr), ("passive", "TE Connectivity"), "{id}");
        assert_eq!(part, format!("passive::R_TE_{order}"), "{id}");
        // The two source families put the TE numeric ID on opposite sides.
        let (left, right) = source.strip_suffix(')').unwrap().split_once(" (").unwrap();
        let number = if order.starts_with("YR1B") {
            assert_eq!(left, order, "{id}");
            assert!(order.ends_with("CC"), "{id}");
            assert_eq!(land, "passive::FP_TE_YR1B_H1524", "{id}");
            axial += 1;
            right.trim()
        } else {
            assert_eq!(right, order, "{id}");
            assert!(order.starts_with("3522") && order.ends_with('T'), "{id}");
            assert_eq!(land, "passive::FP_TE_3522_REFLOW", "{id}");
            left
        };
        assert!(numbers.insert(number), "duplicate TE number {number}");
        assert!(
            number
                .split('-')
                .all(|s| !s.is_empty() && s.bytes().all(|c| c.is_ascii_digit())),
            "{id}"
        );
        by_package.entry(package).or_default().push(row);
    }
    assert_eq!((numbers.len(), axial), (93, 85));
}

#[test]
fn te_resistors_check_every_grounded_voltage_and_rating() {
    // Decode the exact order, independently of the declared R and V.
    let mut orders = Vec::new();
    for line in TE.lines().skip(1) {
        let mpn = line.split('\t').nth(5).unwrap();
        let (value, tenths_pct, mw) = if let Some(axial) = mpn.strip_prefix("YR1B") {
            (axial.strip_suffix("CC").unwrap(), 1_i128, 250_i128)
        } else {
            let chip = mpn.strip_prefix("3522").unwrap();
            if let Some(value) = chip.strip_suffix("FT") {
                (value, 10, 3000)
            } else {
                (chip.strip_suffix("JT").unwrap(), 50, 3000)
            }
        };
        let (int, frac) = value.split_once(['K', 'R']).unwrap();
        let scale = if value.contains('K') { 1_000_000 } else { 1000 };
        let digits = format!("{int}{frac}").parse::<i128>().unwrap();
        let milliohms = scale * digits / 10_i128.pow(frac.len() as u32);
        let limit = (mw * milliohms).isqrt().min(250_000);
        orders.push((mpn, tenths_pct, mw, milliohms, limit));
    }
    assert_eq!(orders.len(), 93);
    // D001 checks annotated net potentials. Excite just one end at a time.
    for extra in [0, 1] {
        let mut board = String::from("design Probe {\n");
        for (i, &(mpn, _, _, _, mv)) in orders.iter().enumerate() {
            board.push_str(&format!(
                "inst r{i}: R_TE_{mpn}\nnet V{i} [{}mV]: r{i}.A\nnet G{i} [gnd]: r{i}.B\n",
                mv + extra
            ));
        }
        board.push_str("}\n");
        let checked = cohdl::pipeline::check_files_in_with_deps(
            "passive",
            &["std".into()],
            &[
                (
                    "std/src/prelude.cohdl".into(),
                    include_str!("../../lib/std/src/prelude.cohdl").into(),
                ),
                (
                    "src/te_yr1b.cohdl".into(),
                    include_str!("../../lib/passive/src/te_yr1b.cohdl").into(),
                ),
                (
                    "src/te_3522.cohdl".into(),
                    include_str!("../../lib/passive/src/te_3522.cohdl").into(),
                ),
                ("src/main.cohdl".into(), board),
            ],
            None,
        )
        .unwrap();
        let codes: Vec<_> = checked.diags.iter().map(|d| d.code).collect();
        let expected = if extra == 0 { 0 } else { orders.len() };
        assert_eq!(
            codes,
            vec!["D001"; expected],
            "{}",
            checked.diags.render(&checked.sm)
        );
        if extra == 0 {
            const MILLI: i128 = 1_000_000_000_000;
            let instances = &checked.ir.as_ref().unwrap().instances;
            for (i, &(mpn, tenths_pct, mw, milliohms, mv)) in orders.iter().enumerate() {
                let specs = &instances[&format!("Probe::r{i}")].specs;
                for (key, milli) in [
                    ("resistance", milliohms),
                    ("power_rating", mw),
                    ("voltage_rating", mv),
                    ("operating_voltage_max", 250_000),
                    ("tolerance", tenths_pct * 100),
                ] {
                    assert_eq!(specs[key].femto, milli * MILLI, "{mpn} {key}");
                }
            }
        }
    }
}

pub fn check_orders(rows: &[Row], package: &str, world: &World) {
    let prefix = format!("{}::", cohdl::pipeline::package_root(package));
    if matches!(package, "passive" | "fuse") {
        check_bourns_ohmite_entries(rows, world);
    }
    if package == "passive" {
        check_kelvin_terminals(world, "passive::OhmiteLVK25");
        check_kelvin_terminals(world, "passive::OhmiteLVK25R005D");
    }
    for &[id, _, _, name, mfr, mpn, footprint, device, pin_hash] in rows {
        assert!(
            name.starts_with(&prefix),
            "{id} {name} is outside {package}"
        );
        assert!(
            world.symbols.get(name).is_some_and(|s| s.is_pub),
            "{id} missing public {name}"
        );
        let part = &world.parts[name];
        let primary = &part.primary;
        if footprint == DO_LAND {
            check_drum_inductance(part, mpn);
        }
        if footprint == DO_LAND
            || name.starts_with("passive::R_TE_")
            || name.starts_with("fuse::FUSE_LITTELFUSE_")
            || name.starts_with("diode::TVS_LITTELFUSE_1_5KE")
            || name.starts_with("diode::TVS_LITTELFUSE_1_5SMC")
            || name.starts_with("diode::TVS_LITTELFUSE_SMCJ")
            || name.starts_with("diode::TVS_LITTELFUSE_SMF")
        {
            assert!(primary.suppliers.is_empty() && part.alts.is_empty(), "{id}");
        }
        for (key, value) in [("mfr", mfr), ("mpn", mpn)] {
            assert_eq!(
                primary.field(key).map(|f| f.value.as_str()),
                Some(value),
                "{id} {name} {key}"
            );
        }
        assert_eq!(
            primary.footprint.as_ref().map(|f| f.name.as_str()),
            Some(footprint),
            "{id} {name}"
        );
        let (got_device, got_hash) = device_and_pins(part, world);
        assert_eq!(got_device, device, "{id} {name} device or variant");
        assert_eq!(got_hash, pin_hash, "{id} {name} pin map");
    }
}

const LF: &str = include_str!("../../docs/library/cern-littelfuse/parts.tsv");

fn add_littelfuse_orders(
    ids: &mut BTreeSet<&'static str>,
    declarations: &mut BTreeSet<(&'static str, &'static str)>,
    by_package: &mut BTreeMap<&'static str, Vec<Row>>,
) {
    let mut orders = BTreeSet::new();
    let mut counts = [0; 5];
    for line in LF.lines().skip(1) {
        let row: Row = line
            .split('\t')
            .collect::<Vec<_>>()
            .try_into()
            .expect("nine columns");
        let [id, source, package, part, mfr, mpn, land, ..] = row;
        assert!(id.starts_with('R') && ids.insert(id), "{id}");
        assert!(
            !matches!(
                id,
                "R06128" | "R06130" | "R06131" | "R06132" | "R06188" | "R06778" | "R06788"
            ),
            "held {id}"
        );
        assert!(
            declarations.insert((package, part)) && orders.insert(mpn),
            "{id}"
        );
        assert_eq!((mfr, source), ("Littelfuse", mpn), "{id}");
        let (prefix, position, expected_land) = if mpn.starts_with("0154") {
            ("fuse::FUSE_", 4, "fuse::FP_LITTELFUSE_154")
        } else {
            match (mpn.starts_with("1.5KE"), mpn.ends_with("CA")) {
                (true, false) => ("diode::TVS_", 0, "diode::LITTELFUSE_DO201_A"),
                (true, true) => ("diode::TVS_", 1, "diode::LITTELFUSE_DO201_CA"),
                (false, false) => ("diode::TVS_", 2, "diode::LITTELFUSE_SMC_A"),
                (false, true) => ("diode::TVS_", 3, "diode::LITTELFUSE_SMC_CA"),
            }
        };
        assert_eq!(
            part,
            format!("{prefix}LITTELFUSE_{}", mpn.replace('.', "_")),
            "{id}"
        );
        assert_eq!(land, expected_land, "{id}");
        counts[position] += 1;
        by_package.entry(package).or_default().push(row);
    }
    assert_eq!(counts, [7, 7, 4, 8, 14]);
}

fn add_smf_orders(
    ids: &mut BTreeSet<&'static str>,
    declarations: &mut BTreeSet<(&'static str, &'static str)>,
    by_package: &mut BTreeMap<&'static str, Vec<Row>>,
) {
    let mut expected = BTreeMap::from([
        ("R06192", "SMF17CA"),
        ("R06194", "SMF24CA"),
        ("R06195", "SMF28CA"),
        ("R06197", "SMF5.0CA"),
    ]);
    let mut lines = include_str!("../../docs/library/cern-smf/parts.tsv").lines();
    assert_eq!(lines.next(), ORDERS.lines().next());
    for line in lines {
        let row: Row = line
            .split('\t')
            .collect::<Vec<_>>()
            .try_into()
            .expect("nine columns");
        let [id, source, pkg, part, maker, order, ..] = row;
        assert_eq!(expected.remove(id), Some(source), "{id}");
        assert!(
            ids.insert(id) && declarations.insert((pkg, part)),
            "{id} {part}"
        );
        assert_eq!((pkg, maker), ("diode", "Littelfuse"), "{id}");
        assert_eq!(order, source, "{id}");
        let code = order.replace('.', "_");
        assert_eq!(part, format!("diode::TVS_LITTELFUSE_{code}"), "{id}");
        assert_eq!(row[6], "diode::LITTELFUSE_SOD123FL_CA", "{id}");
        assert_eq!(row[7], format!("diode::LITTELFUSE_{code}[-]"), "{id}");
        by_package.entry(pkg).or_default().push(row);
    }
    assert!(expected.is_empty(), "missing {expected:?}");
}

fn add_vishay_axial_orders(
    ids: &mut BTreeSet<&'static str>,
    declarations: &mut BTreeSet<(&'static str, &'static str)>,
    by_package: &mut BTreeMap<&'static str, Vec<Row>>,
) {
    let mut expected = BTreeMap::from(super::vishay_axial::CASES.map(|(id, bare, _)| (id, bare)));
    let mut lines = include_str!("../../docs/library/cern-vishay-axial/parts.tsv").lines();
    assert_eq!(lines.next(), ORDERS.lines().next());
    for line in lines {
        let row: Row = line
            .split('\t')
            .collect::<Vec<_>>()
            .try_into()
            .expect("nine columns");
        let [id, source, pkg, part, maker, order, ..] = row;
        assert_eq!(expected.remove(id), Some(source), "{id}");
        assert!(
            ids.insert(id) && declarations.insert((pkg, part)),
            "{id} {part}"
        );
        assert_eq!((pkg, maker), ("diode", "Vishay"), "{id}");
        assert_eq!(order, format!("{source}-TR"), "{id}");
        assert_eq!(part, format!("diode::D_VISHAY_{source}_TR"), "{id}");
        by_package.entry(pkg).or_default().push(row);
    }
    assert!(expected.is_empty(), "missing {expected:?}");
}

const SMC: &str = include_str!("../../docs/library/cern-15smc/parts.tsv");

// The order suffix is nominal breakdown voltage. VR comes from p. 2.
const SMC_STANDOFF: [(&str, &str, u32); 3] = [
    ("R06136", "1.5SMC300A", 256_000),
    ("R06137", "1.5SMC440A", 376_000),
    ("R06138", "1.5SMC480A", 408_000),
];

fn add_smc_orders(
    ids: &mut BTreeSet<&'static str>,
    declarations: &mut BTreeSet<(&'static str, &'static str)>,
    by_package: &mut BTreeMap<&'static str, Vec<Row>>,
) {
    let mut expected = BTreeMap::from(SMC_STANDOFF.map(|(id, order, _)| (id, order)));
    let mut lines = SMC.lines();
    assert_eq!(lines.next(), ORDERS.lines().next());
    for line in lines {
        let row: Row = line
            .split('\t')
            .collect::<Vec<_>>()
            .try_into()
            .expect("nine columns");
        let [id, source, pkg, part, maker, order, land, device, _] = row;
        let mpn = expected
            .remove(id)
            .unwrap_or_else(|| panic!("unexpected or duplicate {id}"));
        let code = mpn.replace('.', "_");
        assert!(
            ids.insert(id) && declarations.insert((pkg, part)),
            "{id} {part}"
        );
        assert_eq!((pkg, maker), ("diode", "Littelfuse"), "{id}");
        assert_eq!((source, order), (mpn, mpn), "{id}");
        assert_eq!(part, format!("diode::TVS_LITTELFUSE_{code}"), "{id}");
        assert_eq!(device, format!("diode::LITTELFUSE_{code}[-]"), "{id}");
        assert_eq!(land, "diode::LITTELFUSE_SMC_A", "{id}");
        by_package.entry(pkg).or_default().push(row);
    }
    assert!(expected.is_empty(), "missing {expected:?}");
}

#[test]
fn tvs_15smc_standoff_and_polarity_are_independent() {
    for (_, order, mv) in SMC_STANDOFF {
        let part = format!("TVS_LITTELFUSE_{}", order.replace('.', "_"));
        check_diode(&part, "Cathode", "Anode", mv, &[]);
        check_diode(&part, "Cathode", "Anode", mv + 1, &["D001"]);
        check_diode(&part, "Anode", "Cathode", mv, &["D002"]);
        check_diode(&part, "Anode", "Cathode", mv + 1, &["D001", "D002"]);
    }
}

fn diode_probe(board: &str) -> cohdl::pipeline::Checked {
    let lib = std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("lib");
    let names = ["std", "do214", "sod", "sot"].map(String::from);
    let deps: Vec<_> = names
        .iter()
        .map(|name| (name.clone(), lib.join(name)))
        .collect();
    let mut p = cohdl::project::load_project_with_deps(&lib.join("diode"), &deps).unwrap();
    p.files.push(("src/probe.cohdl".into(), board.into()));
    cohdl::pipeline::check_files_in_with_deps("diode", &names, &p.files, None).unwrap()
}

#[test]
fn tvs_marker_coverage() {
    let world = diode_probe("").world;
    let marker = "diode::ReverseBiased";
    assert!(world.symbols[marker].is_pub);
    assert!(world.traits[marker].designator_prefix.is_none());
    assert_eq!(world.traits[marker].super_traits[0].name, "std::Polarized");

    // Several orders can share a device. Identify the unidirectional
    // devices by their actual terminals, independently of the marker.
    let mut expected = BTreeSet::new();
    for (name, part) in &world.parts {
        if name.starts_with("diode::TVS_") {
            let device = &part.device.name.name;
            let pins = world.devices[device].pins_for(None);
            if pins.iter().any(|pin| pin.name.name == "Anode") {
                assert!(world
                    .resolved_impls
                    .contains_key(&("std::Diode".into(), device.clone())));
                let polarity = &world.resolved_impls[&("std::Polarized".into(), device.clone())];
                assert_eq!(polarity.pin_map["Cathode"], "Cathode", "{device}");
                assert_eq!(polarity.pin_map["Anode"], "Anode", "{device}");
                expected.insert(device.as_str());
            }
        }
    }
    assert_eq!(expected.len(), 39);
    // The Vishay shunts are D_ parts. Keep a closed list so a marker
    // on an unrelated Zener or ordinary diode still fails this test.
    expected.extend([
        "diode::VISHAY_BZX55C",
        "diode::VISHAY_BZT03C7V5",
        "diode::VISHAY_BZT03C10",
        "diode::VISHAY_BZT03C12",
        "diode::VISHAY_BZT03C13",
        "diode::VISHAY_BZT03C15",
        "diode::VISHAY_BZT03C20",
        "diode::VISHAY_BZT03C51",
    ]);
    assert_eq!(expected.len(), 47);
    let marked: BTreeSet<_> = world
        .resolved_impls
        .keys()
        .filter(|(key, _)| key == marker)
        .map(|(_, device)| device.as_str())
        .collect();
    assert_eq!(marked, expected);
}

fn check_diode(part: &str, line: &str, ground: &str, mv: u32, expected: &[&str]) {
    let board = format!(
        "design Probe {{
            inst dut: diode::{part}
            net Line [{mv}mV]: dut.{line}
            net Return [gnd]: dut.{ground}
        }}"
    );
    let checked = diode_probe(&board);
    let codes: Vec<_> = checked.diags.iter().map(|d| d.code).collect();
    assert_eq!(
        codes,
        expected,
        "{part} with {line} at {mv} mV and {ground} grounded\n{}",
        checked.diags.render(&checked.sm)
    );
}

#[test]
fn tvs_positive_shunt() {
    check_diode("TVS_VISHAY_SMBJ30A", "Cathode", "Anode", 30_000, &[]);
}

#[test]
fn tvs_reversed_shunt() {
    check_diode("TVS_VISHAY_SMBJ30A", "Anode", "Cathode", 30_000, &["D002"]);
}

#[test]
fn tvs_above_standoff() {
    check_diode("TVS_VISHAY_SMBJ30A", "Cathode", "Anode", 31_000, &["D001"]);
}

#[test]
fn tvs_polarity_controls() {
    check_diode("D_1N4148W", "Anode", "Cathode", 5_000, &[]);
    check_diode("D_1N4148W", "Cathode", "Anode", 5_000, &["D002"]);
    check_diode("TVS_VISHAY_SMBJ30CA", "IO1", "IO2", 30_000, &[]);
    check_diode("TVS_VISHAY_SMBJ30CA", "IO2", "IO1", 30_000, &[]);
}

#[test]
fn littelfuse_ratings() {
    // VR is the standoff column, not the number in a 1.5KE order.
    // Check each new device once at its limit and once 1 mV over.
    let lib = std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("lib");
    for (package, dep_names) in [
        ("diode", &["std", "do214", "sod", "sot"][..]),
        ("fuse", &["std"][..]),
    ] {
        let deps: Vec<_> = dep_names
            .iter()
            .map(|&s| (s.to_owned(), lib.join(s)))
            .collect();
        let names: Vec<_> = dep_names.iter().map(|&s| s.to_owned()).collect();
        let p = cohdl::project::load_project_with_deps(&lib.join(package), &deps).unwrap();
        let mut cases = Vec::new();
        let mut slow = 0;
        for line in LF.lines().skip(1) {
            let fields: Vec<_> = line.split('\t').collect();
            if fields[2] != package {
                continue;
            }
            let (part, mpn) = (fields[3], fields[5]);
            let (mv, ma, first, second) = if let Some(code) = mpn.strip_prefix("0154") {
                let raw = if let Some(t) = code.strip_suffix("DRT") {
                    slow += 1;
                    t
                } else {
                    code.strip_suffix("DR").unwrap()
                };
                let (whole, fractional) = raw.split_once('.').unwrap();
                assert_eq!(raw.len(), 4);
                let ma = format!("{whole}{fractional:0<3}").parse::<i128>().unwrap();
                (125000, ma, "A", "B")
            } else {
                let (ends, s) = if let Some(s) = mpn.strip_suffix("CA") {
                    (("IO1", "IO2"), s)
                } else {
                    (("Cathode", "Anode"), mpn.strip_suffix('A').unwrap())
                };
                let mv = if let Some(s) = s.strip_prefix("SMCJ") {
                    s.parse::<i128>().unwrap() * 1000
                } else {
                    match s.strip_prefix("1.5KE").unwrap() {
                        "6.8" => 5800,
                        "8.2" => 7020,
                        "10" => 8550,
                        "12" => 10200,
                        "15" => 12800,
                        "18" => 15300,
                        "24" => 20500,
                        "33" => 28200,
                        "200" => 171000,
                        _ => panic!("missing VR for {mpn}"),
                    }
                };
                (mv, 0, ends.0, ends.1)
            };
            cases.push((part, mv, ma, first, second));
        }
        if package == "fuse" {
            assert_eq!(slow, 6);
        }
        for delta in [0, 1] {
            let mut board = String::from("design Probe {\n");
            for (i, (part, mv, _, a, b)) in cases.iter().enumerate() {
                let ground = if *b == "Anode" { " [gnd]" } else { "" };
                board.push_str(&format!(
                    "inst m{i}: {part}\nnet V{i} [{}mV]: m{i}.{a}\nnet RET{i}{ground}: m{i}.{b}\n",
                    mv + delta
                ));
            }
            board.push_str("}\n");
            let mut sources = p.files.clone();
            sources.push(("src/probe.cohdl".into(), board));
            let checked =
                cohdl::pipeline::check_files_in_with_deps(package, &names, &sources, None).unwrap();
            let codes: Vec<_> = checked.diags.iter().map(|d| d.code).collect();
            let expected = if delta == 0 { 0 } else { cases.len() };
            assert_eq!(
                codes,
                vec!["D001"; expected],
                "{}",
                checked.diags.render(&checked.sm)
            );
            if delta == 0 {
                let instances = &checked.ir.as_ref().unwrap().instances;
                for (i, (part, mv, ma, _, _)) in cases.iter().enumerate() {
                    let specs = &instances[&format!("Probe::m{i}")].specs;
                    const MILLI: i128 = 1_000_000_000_000;
                    assert_eq!(specs["voltage_rating"].femto, mv * MILLI, "{part}");
                    if package == "fuse" {
                        assert_eq!(specs["current_rating"].femto, ma * MILLI, "{part}");
                    }
                }
            }
        }
    }
}

const DO3316P: &str = include_str!("../../docs/library/cern-coilcraft/parts.tsv");
const DO_LAND: &str = "passive::FP_COILCRAFT_DO3316P";

fn add_drum_orders(
    ids: &mut BTreeSet<&'static str>,
    declarations: &mut BTreeSet<(&'static str, &'static str)>,
    by_package: &mut BTreeMap<&'static str, Vec<Row>>,
) {
    let mut stems = BTreeSet::new();
    for line in DO3316P.lines().skip(1) {
        let row: Row = line
            .split('\t')
            .collect::<Vec<_>>()
            .try_into()
            .expect("nine columns");
        let [id, short, pkg, part, maker, order, land, ..] = row;
        assert!(id.starts_with('R') && ids.insert(id), "{id}");
        assert!(declarations.insert((pkg, part)), "{id}");
        assert_eq!(
            (pkg, maker, land),
            ("passive", "Coilcraft", DO_LAND),
            "{id}"
        );
        let stem = short
            .strip_prefix("DO3316P-")
            .unwrap()
            .strip_suffix("ML")
            .unwrap();
        assert_eq!(order, format!("{short}D"), "{id}");
        assert_eq!(
            part,
            format!("passive::IND_COILCRAFT_DO3316P_{stem}MLD"),
            "{id}"
        );
        assert!(stems.insert(stem), "{id}");
        by_package.entry(pkg).or_default().push(row);
    }
    // Keep 334 out pending reconciliation of maximum DCR and typical SRF.
    assert_eq!(
        stems,
        BTreeSet::from(["102", "103", "104", "223", "332", "472", "473", "682"])
    );
}

fn check_drum_inductance(part: &PartDef, order: &str) {
    let stem = order
        .strip_prefix("DO3316P-")
        .unwrap()
        .strip_suffix("MLD")
        .unwrap();
    // Two significant digits and a decimal multiplier in nanohenries.
    let mantissa: i128 = stem[..2].parse().unwrap();
    let exponent: u32 = stem[2..].parse().unwrap();
    let [cohdl::ast::GenericArg::Unit(arg, _)] = part.device.generic_args.as_slice() else {
        panic!("{order} must supply one inductance literal")
    };
    assert_eq!(arg.unit, cohdl::units::UnitType::Inductance, "{order}");
    assert_eq!(
        arg.femto,
        mantissa * 10_i128.pow(exponent) * 1_000_000,
        "{order}"
    );
}

const BOURNS_OHMITE: &str = include_str!("../../docs/library/cern-bourns-ohmite/parts.tsv");
const BOURNS_OHMITE_EXACT: [(&str, &str); 13] = [
    ("R06742", "SF-0603F050-2"),
    ("R06743", "SF-0603F100-2"),
    ("R06744", "SF-0603F250-2"),
    ("R06745", "SF-0603F300-2"),
    ("R06985", "SRR1260-1R5Y"),
    ("R06986", "SRR1260-221K"),
    ("R06987", "SRR1260-2R2Y"),
    ("R06953", "SDR0302-271KL"),
    ("R06954", "SDR0302-4R7ML"),
    ("R10858", "LVK25R003FER"),
    ("R10859", "LVK25R005DER"),
    ("R10860", "LVK25R005FER"),
    ("R10861", "LVK25R010FER"),
];

fn add_bourns_ohmite_orders(
    ids: &mut BTreeSet<&'static str>,
    declarations: &mut BTreeSet<(&'static str, &'static str)>,
    by_package: &mut BTreeMap<&'static str, Vec<Row>>,
) {
    let mut expected = BTreeMap::from(BOURNS_OHMITE_EXACT);
    for line in BOURNS_OHMITE.lines().skip(1) {
        let row: Row = line
            .split('\t')
            .collect::<Vec<_>>()
            .try_into()
            .expect("nine columns");
        let [id, source, pkg, part, maker, order, land, device, _] = row;
        assert!(
            ids.insert(id) && declarations.insert((pkg, part)),
            "{id} {part}"
        );
        assert_eq!(expected.remove(id), Some(source), "{id}");
        assert_eq!(source, order, "{id}");
        let code = order.replace('-', "_");
        if order.starts_with("SF-") {
            assert_eq!(
                (pkg, maker, land),
                ("fuse", "Bourns", "fuse::FP_BOURNS_SF0603F"),
                "{id}"
            );
            assert_eq!(part, format!("fuse::FUSE_BOURNS_{code}"), "{id}");
            assert_eq!(device, format!("fuse::BOURNS_{code}[-]"), "{id}");
        } else if order.starts_with("LVK25") {
            assert_eq!(
                (pkg, maker, land),
                ("passive", "Ohmite", "passive::FP_OHMITE_LVK25"),
                "{id}"
            );
            assert_eq!(part, format!("passive::R_{order}"), "{id}");
            let expected_device = match order {
                "LVK25R005DER" => "passive::OhmiteLVK25R005D[-]",
                _ => "passive::OhmiteLVK25[-]",
            };
            assert_eq!(device, expected_device, "{id}");
        } else {
            let (series, _) = order.split_once('-').unwrap();
            assert_eq!((pkg, maker), ("passive", "Bourns"), "{id}");
            assert_eq!(part, format!("passive::IND_BOURNS_{code}"), "{id}");
            assert_eq!(land, format!("passive::FP_BOURNS_{series}"), "{id}");
            assert_eq!(device, "passive::ChipInductor[-]", "{id}");
        }
        by_package.entry(pkg).or_default().push(row);
    }
    assert!(expected.is_empty(), "missing {expected:?}");
    assert!(!ids.contains("R06952"));
}

fn check_bourns_ohmite_entries(rows: &[Row], world: &World) {
    let mut owners: BTreeMap<_, _> = rows.iter().map(|row| (row[5], row[3])).collect();
    for (name, part) in &world.parts {
        for entry in std::iter::once(&part.primary).chain(&part.alts) {
            let Some(field) = entry.field("mpn") else {
                continue;
            };
            let order = field.value.as_str();
            // R06952 conflicts on DCR. Keep it out of alternates too.
            assert_ne!(order, "SDR0302-102KL", "held {order} on {name}");
            if !BOURNS_OHMITE_EXACT.iter().any(|&(_, mpn)| mpn == order) {
                continue;
            }
            assert_eq!(
                owners.remove(order),
                Some(name.as_str()),
                "unexpected or duplicate {order} on {name}"
            );
            assert!(entry.suppliers.is_empty() && part.alts.is_empty(), "{name}");

            // Both series specify L in µH on p. 1. Only L is typed.
            // Check tolerance and test conditions in the public intent.
            let (nh, intent) = match order {
                "SRR1260-1R5Y" => (1_500, "1.5 uH +/-30% at 100 kHz, 0.1 V."),
                "SRR1260-221K" => (220_000, "220 uH +/-10% at 1 kHz, 0.1 V."),
                "SRR1260-2R2Y" => (2_200, "2.2 uH +/-30% at 100 kHz, 0.1 V."),
                "SDR0302-271KL" => (270_000, "270 uH +/-10% at 100 kHz, 0.1 V."),
                "SDR0302-4R7ML" => (4_700, "4.7 uH +/-20% at 100 kHz, 0.1 V."),
                _ => continue,
            };
            let [cohdl::ast::GenericArg::Unit(arg, _)] = part.device.generic_args.as_slice() else {
                panic!("{order} must supply one inductance literal")
            };
            assert_eq!(arg.unit, cohdl::units::UnitType::Inductance, "{order}");
            assert_eq!(arg.femto, nh * 1_000_000, "{order}");
            assert!(
                world.intents[name].starts_with(intent),
                "{order} expected {intent}"
            );
        }
    }
}

// Ohmite p. 13, top view after a 90° CCW turn. The end numbers follow
// CERN. A swap within either row preserves the pad set and breaks sensing.
fn check_kelvin_terminals(world: &World, device: &str) {
    let kelvin = &world.resolved_impls[&("passive::KelvinResistor".into(), device.into())];
    let pins = world.devices[device].pins_for(None);
    let pads = &world.footprints["passive::FP_OHMITE_LVK25"].pads;
    assert_eq!((pins.len(), pads.len()), (4, 4));
    for (pin, x_um, y_um) in [
        ("I1", 2150, -1800),
        ("I2", 2150, 1800),
        ("V1", -2150, -1800),
        ("V2", -2150, 1800),
    ] {
        assert_eq!(kelvin.pin_map[pin], pin);
        let p = pins.iter().find(|p| p.name.name == pin).unwrap();
        assert_eq!(p.numbers.len(), 1);
        assert_eq!(p.numbers[0].text, pin);
        let pad = pads.iter().find(|p| p.number.text == pin).unwrap();
        assert_eq!(
            (pad.x.femto, pad.y.femto),
            (x_um * MILLI, y_um * MILLI),
            "{pin}"
        );
    }
}

// Exercise the published names across package boundaries. Only I1 (or A)
// has an annotated positive potential, so exceeding its rating must give one D001.
fn check_probe(body: &str, expected: &[&str]) -> cohdl::pipeline::Checked {
    let checked = cohdl::pipeline::check_files_in_with_deps(
        "probe",
        &["std".into(), "fuse".into(), "passive".into()],
        &[
            (
                "std/prelude.cohdl".into(),
                include_str!("../../lib/std/src/prelude.cohdl").into(),
            ),
            (
                "fuse/littelfuse_451.cohdl".into(),
                include_str!("../../lib/fuse/src/littelfuse_451.cohdl").into(),
            ),
            (
                "fuse/bourns_sf0603f.cohdl".into(),
                include_str!("../../lib/fuse/src/bourns_sf0603f.cohdl").into(),
            ),
            (
                "passive/ohmite_lvk25.cohdl".into(),
                include_str!("../../lib/passive/src/ohmite_lvk25.cohdl").into(),
            ),
            (
                "src/main.cohdl".into(),
                format!("design Probe {{\n{body}\n}}\n"),
            ),
        ],
        None,
    )
    .unwrap();
    assert_eq!(
        checked.diags.iter().map(|d| d.code).collect::<Vec<_>>(),
        expected,
        "{body}\n{}",
        checked.diags.render(&checked.sm)
    );
    checked
}

const MILLI: i128 = 1_000_000_000_000;

#[test]
fn bourns_fuses_resolve_for_a_consumer() {
    // Exercise the public names in an importing design. The package test
    // in cern_bourns_ratings.rs checks ratings and D001 per instance.
    for (code, rail) in [("050", 50), ("100", 32), ("250", 32), ("300", 32)] {
        check_probe(
            &format!(
                "inst f: fuse::FUSE_BOURNS_SF_0603F{code}_2\nnet Supply [{rail}V]: f.A\nnet Load: f.B"
            ),
            &[],
        );
    }
}

#[test]
fn ohmite_kelvin_ratings_and_connections() {
    use cohdl::units::UnitType::{Power, Resistance, Tolerance, Voltage};
    // LVK25 pp. 12–14. Derive the nominal screen from P70 and R in mW and mΩ.
    // Tolerance is stored in percent units. D and F share the same 5 mΩ screen.
    for (mpn, mohm, milli_pct) in [
        ("LVK25R003FER", 3_i128, 1000),
        ("LVK25R005DER", 5, 500),
        ("LVK25R005FER", 5, 1000),
        ("LVK25R010FER", 10, 1000),
    ] {
        let mv = (2000 * mohm).isqrt();
        let board = |target: &str, v: i128| {
            format!(
                "inst r: passive::{target}\n\
                 net Force [{v}mV]: r.I1\n\
                 net Return [gnd]: r.I2\n\
                 net Plus: r.V1\n\
                 net Minus: r.V2"
            )
        };
        let part = format!("R_{mpn}");
        let nominal = board(&part, mv);
        let checked = check_probe(&nominal, &[]);
        let tcr = if mohm == 3 { 200 } else { 100 };
        assert!(checked.world.intents[&format!("passive::{part}")]
            .contains(&format!("TCR {tcr} ppm/K.")));
        let ir = checked.ir.unwrap();
        let inst = &ir.instances["Probe::r"];
        for (key, unit, value) in [
            ("resistance", Resistance, mohm),
            ("tolerance", Tolerance, milli_pct),
            ("power_rating", Power, 2000),
            ("voltage_rating", Voltage, mv),
        ] {
            let spec = &inst.specs[key];
            assert_eq!(
                (spec.unit, spec.femto),
                (unit, value * MILLI),
                "{mpn} {key}"
            );
        }

        // Positive current from I1 to I2 gives V1 minus V2. Even the
        // low-side sense lead must remain separate from the return.
        assert_eq!(ir.nets.len(), 4);
        for (pin, net) in [
            ("I1", "Force"),
            ("I2", "Return"),
            ("V1", "Plus"),
            ("V2", "Minus"),
        ] {
            let wire = ir.nets.iter().find(|n| n.name == net).unwrap();
            assert_eq!(
                wire.members,
                BTreeSet::from([(inst.path.clone(), pin.into())]),
                "{net}"
            );
        }
        check_probe(&board(&part, mv + 1), &["D001"]);
        check_probe(
            nominal.strip_suffix("\nnet Minus: r.V2").unwrap(),
            &["E701"],
        );

        // Existing callers may instantiate the two-argument 1% device directly.
        if mpn == "LVK25R005FER" {
            let legacy = board("OhmiteLVK25<5mohm, 100mV>", mv);
            let legacy_ir = check_probe(&legacy, &[]).ir.unwrap();
            let old = &legacy_ir.instances["Probe::r"];
            assert_eq!(old.device, inst.device);
            assert_eq!(old.specs, inst.specs);
        }
    }
}
