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
    by_package
}

pub fn check_orders(rows: &[Row], package: &str, world: &World) {
    let prefix = format!("{}::", cohdl::pipeline::package_root(package));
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
