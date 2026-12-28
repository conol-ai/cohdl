//! Bourns 3314 Rev. 07/24. Page 1 shows both the marked face and an
//! unnumbered land sketch with the pair on the opposite side.
use cohdl::ast::{Obligation, PadLayer, PadPlating, PadShape, PinRole, SpecValue};
use cohdl::resolve::World;
use cohdl::units::{UnitType, UnitValue};

fn literal<'a>(w: &'a World, dev: &str, key: &str) -> &'a UnitValue {
    let field = w.devices[dev]
        .spec_fields_for(None)
        .into_iter()
        .find(|f| f.name.name == key)
        .unwrap();
    let SpecValue::Lit(v, _) = &field.value else {
        panic!("{dev}.{key}")
    };
    v
}

// Preserve each style's pins and rated conditions on the concrete orders.
// Check maximality as well as safety, without computing a floating-point root.
fn check_order(w: &World, fq: &str, family: &str, code: &str, ohms: i128) {
    const MILLI: i128 = 1_000_000_000_000;
    let ty = &w.parts[fq].device;
    let dev = &ty.name.name;
    assert_eq!(dev, &format!("{family}_{code}"));
    assert!(ty.generic_args.is_empty() && w.devices[dev].generics.is_empty());
    assert_eq!(w.designator_prefix(dev), "RV");
    let pins = w.devices[dev].pins_for(None);
    assert_eq!(pins.len(), 3);
    for (name, number) in [("CCW", "1"), ("WIPER", "2"), ("CW", "3")] {
        let pin = pins.iter().find(|p| p.name.name == name).unwrap();
        assert_eq!(pin.obligation, Obligation::Required);
        assert_eq!(pin.role_or_default(), PinRole::Passive);
        assert_eq!(pin.numbers.len(), 1);
        assert_eq!(pin.numbers[0].text, number);
    }
    for key in [
        "power_rating",
        "tolerance",
        "rated_power_temperature",
        "zero_power_temperature",
        "operating_min",
        "operating_max",
    ] {
        assert_eq!(
            literal(w, dev, key).text,
            literal(w, family, key).text,
            "{fq} {key}"
        );
    }
    let r = literal(w, dev, "resistance");
    assert_eq!(r.unit, UnitType::Resistance);
    assert_eq!(r.femto, ohms * 1000 * MILLI);
    let cap = literal(w, dev, "element_voltage_limit");
    assert_eq!(cap.text, literal(w, family, "voltage_rating").text);
    let v = literal(w, dev, "voltage_rating");
    assert_eq!(v.unit, UnitType::Voltage);
    assert_eq!(v.femto % MILLI, 0);
    let mw = literal(w, dev, "power_rating").femto / MILLI;
    let within = |mv: i128| mv * MILLI <= cap.femto && mv * mv <= 1000 * mw * ohms;
    let mv = v.femto / MILLI;
    assert!(within(mv) && !within(mv + 1), "{fq} {mv} mV");
}

#[test]
fn unloaded_track_d001_boundaries() {
    // Power, family voltage, tabulated element current and working voltage.
    for (order, mv) in [
        ("RV_BOURNS_3223W_1_101E", 3535),
        ("RV_BOURNS_3223W_1_105E", 200000),
        ("RV_VISHAY_TSM4YL501KR05", 11000),
        ("RV_VISHAY_TSM4YL102KR05", 15800),
    ] {
        for applied in [mv, mv + 1] {
            let design = format!(
                "design Probe {{
                    inst rv: {order}
                    net H [{applied}mV]: rv.CW
                    net L [0V]: rv.CCW
                    nc: rv.WIPER
                }}"
            );
            let (checked, diagnostics) = super::super::check(
                "trimmer",
                &[
                    (
                        "src/bourns3314.cohdl",
                        include_str!("../../lib/trimmer/src/bourns3314.cohdl"),
                    ),
                    (
                        "src/bourns3223.cohdl",
                        include_str!("../../lib/trimmer/src/bourns3223.cohdl"),
                    ),
                    (
                        "src/vishay_tsm4yl.cohdl",
                        include_str!("../../lib/trimmer/src/vishay_tsm4yl.cohdl"),
                    ),
                    ("src/main.cohdl", &design),
                ],
            );
            let codes: Vec<_> = checked.diags.iter().map(|d| d.code).collect();
            let expected: &[&str] = if applied == mv { &[] } else { &["D001"] };
            assert_eq!(codes, expected, "{order} at {applied} mV\n{diagnostics}");
        }
    }
}

#[test]
fn bourns_3314g_order_codes_contacts_and_adjuster_view() {
    let (checked, diagnostics) = super::super::check(
        "trimmer",
        &[(
            "src/bourns3314.cohdl",
            include_str!("../../lib/trimmer/src/bourns3314.cohdl"),
        )],
    );
    assert!(!checked.diags.has_errors(), "{diagnostics}");
    let world = checked.world;
    let device = "trimmer::Bourns3314G";
    assert_eq!(world.designator_prefix(device), "RV");
    let pins = world.devices[device].pins_for(None);
    assert_eq!(pins.len(), 3);
    // Page 4 circuit, clockwise travel toward 3.
    for (name, number) in [("CCW", "1"), ("WIPER", "2"), ("CW", "3")] {
        let pin = pins.iter().find(|p| p.name.name == name).unwrap();
        assert_eq!(pin.obligation, Obligation::Required);
        assert_eq!(pin.role_or_default(), PinRole::Passive);
        assert_eq!(pin.numbers.len(), 1);
        assert_eq!(pin.numbers[0].text, number);
    }
    let specs = world.devices[device].spec_fields_for(None);
    let spec = |key: &str| &specs.iter().find(|f| f.name.name == key).unwrap().value;
    assert!(matches!(spec("resistance"), SpecValue::GenericRef(r) if r.name == "R"));
    for (key, value) in [
        ("tolerance", "20%"),
        ("voltage_rating", "300V"),
        ("power_rating", "250mW"),
        ("rated_power_temperature", "70C"),
        ("zero_power_temperature", "125C"),
        ("operating_min", "-55C"),
        ("operating_max", "125C"),
    ] {
        assert!(
            matches!(spec(key), SpecValue::Lit(v, _) if v.text == value),
            "{key}"
        );
    }

    // Page 6 resistance table and G order options.
    for (slot, code, ohms) in [
        (1, "101", 100),
        (1, "102", 1000),
        (1, "103", 10000),
        (1, "201", 200),
        (1, "502", 5000),
        (2, "501", 500),
    ] {
        let fq = format!("trimmer::RV_BOURNS_3314G_{slot}_{code}E");
        let part = &world.parts[&fq];
        assert!(world.symbols[&fq].is_pub);
        check_order(&world, &fq, device, code, ohms);
        assert_eq!(part.primary.field_value("mfr"), "Bourns");
        assert_eq!(
            part.primary.field_value("mpn"),
            format!("3314G-{slot}-{code}E")
        );
        assert_eq!(
            part.primary.footprint.as_ref().unwrap().name,
            format!("trimmer::FP_Bourns_3314G_{slot}")
        );
    }

    const UM: i128 = 1_000_000_000_000;
    for slot in [1, 2] {
        let land = format!("FP_Bourns_3314G_{slot}");
        let fp = &world.footprints[&format!("trimmer::{land}")];
        assert_eq!(
            fp.model.as_ref().unwrap().path,
            format!("models/{land}.step")
        );
        assert_eq!(fp.pads.len(), 3);
        for (number, x, y, width) in [
            ("1", 1150, 2750, 1300),
            ("2", 0, -2750, 2000),
            ("3", -1150, 2750, 1300),
        ] {
            let p = fp.pads.iter().find(|p| p.number.text == number).unwrap();
            assert_eq!((p.x.femto, p.y.femto, p.rotate), (x * UM, y * UM, 0));
            let pad = &world.pads[&p.pad.name];
            assert_eq!(pad.layer.unwrap().0, PadLayer::TopCopper);
            assert_eq!(pad.plating.unwrap().0, PadPlating::Smd);
            assert_eq!(pad.shape.unwrap().0, PadShape::Rect);
            assert_eq!(
                (pad.size[0].femto, pad.size[1].femto),
                (width * UM, 1300 * UM)
            );
        }
    }
}

// Pages 1 and 2 of 3223 Rev. 06/24 and 3224 Rev. 10/26.
// Lock the numbered top views independently of each land sketch.
#[test]
fn multiturn_contacts_orders_and_land_chirality() {
    let (checked, diagnostics) = super::super::check(
        "trimmer",
        &[
            (
                "src/bourns3314.cohdl",
                include_str!("../../lib/trimmer/src/bourns3314.cohdl"),
            ),
            (
                "src/bourns3223.cohdl",
                include_str!("../../lib/trimmer/src/bourns3223.cohdl"),
            ),
            (
                "src/bourns3224.cohdl",
                include_str!("../../lib/trimmer/src/bourns3224.cohdl"),
            ),
        ],
    );
    assert!(!checked.diags.has_errors(), "{diagnostics}");
    let w = checked.world;
    const UM: i128 = 1_000_000_000_000;
    // Style, pin 1 centre, end size, wiper size (um), supplied order codes.
    for (style, [x, y], end, wiper, codes) in [
        (
            "3223W",
            [1220, 1395],
            [1550, 890],
            [1270, 1270],
            "101 102 103 104 105 201 202 203 204 205 500 501 502 503 504",
        ),
        (
            "3224G",
            [2600, -1150],
            [1300, 1300],
            [1300, 2000],
            "102 103 104 202 203 204 502 503",
        ),
        (
            "3224J",
            [2000, -1150],
            [2000, 1300],
            [2000, 2000],
            "100 104",
        ),
        (
            "3224W",
            [-1450, -1250],
            [1600, 1300],
            [1600, 2000],
            "101 102 103 104 105 201 202 203 500 501 502 503",
        ),
        (
            "3224X",
            [-2550, -1250],
            [1900, 1300],
            [1900, 2000],
            "101 102 103 104 200 201 202 203 501 502 503",
        ),
    ] {
        let device = format!("trimmer::Bourns{style}");
        let land = format!("trimmer::FP_Bourns_{style}");
        let fp = &w.footprints[&land];
        assert_eq!(w.designator_prefix(&device), "RV");
        let pins = w.devices[&device].pins_for(None);
        assert_eq!(pins.len(), 3);
        assert_eq!(fp.pads.len(), 3);
        for (n, name, dx, dy, [width, height]) in [
            ("1", "CCW", x, y, end),
            ("2", "WIPER", -x, 0, wiper),
            ("3", "CW", x, -y, end),
        ] {
            let pin = pins.iter().find(|p| p.name.name == name).unwrap();
            assert_eq!(pin.obligation, Obligation::Required);
            assert_eq!(pin.role_or_default(), PinRole::Passive);
            assert_eq!(pin.numbers.len(), 1);
            assert_eq!(pin.numbers[0].text, n);
            let p = fp.pads.iter().find(|p| p.number.text == n).unwrap();
            assert_eq!(
                (p.x.femto, p.y.femto, p.rotate),
                (dx * UM, dy * UM, 0),
                "{style} pad {n}"
            );
            let pad = &w.pads[&p.pad.name];
            assert_eq!(pad.layer.unwrap().0, PadLayer::TopCopper);
            assert_eq!(pad.plating.unwrap().0, PadPlating::Smd);
            assert_eq!(pad.shape.unwrap().0, PadShape::Rect);
            assert_eq!(
                (pad.size[0].femto, pad.size[1].femto),
                (width * UM, height * UM)
            );
        }
        let ratings = if style == "3223W" {
            ["20%", "200V", "125mW", "70C"]
        } else {
            ["10%", "300V", "250mW", "85C"]
        };
        let specs = w.devices[&device].spec_fields_for(None);
        for (key, val) in [
            "tolerance",
            "voltage_rating",
            "power_rating",
            "rated_power_temperature",
            "zero_power_temperature",
            "operating_min",
            "operating_max",
        ]
        .into_iter()
        .zip(ratings.into_iter().chain(["150C", "-65C", "150C"]))
        {
            let f = specs.iter().find(|f| f.name.name == key).unwrap();
            assert!(
                matches!(&f.value,SpecValue::Lit(v,_) if v.text==val),
                "{style} {key}"
            );
        }
        for code in codes.split_whitespace() {
            let fq = format!("trimmer::RV_BOURNS_{style}_1_{code}E");
            let p = &w.parts[&fq];
            assert!(w.symbols[&fq].is_pub);
            let ohms = code[..2].parse::<i128>().unwrap() * 10i128.pow(code[2..].parse().unwrap());
            check_order(&w, &fq, &device, code, ohms);
            assert_eq!(p.primary.field_value("mfr"), "Bourns");
            assert_eq!(p.primary.field_value("mpn"), format!("{style}-1-{code}E"));
            assert_eq!(p.primary.footprint.as_ref().unwrap().name, land);
        }
    }
}

// Bourns 3266 Rev. 07/24 pp. 1–2 and 3296 Rev. 02/26 p. 1.
// Turn the pin views over to the component side with 1 on the left.
// The P styles have the opposite handedness to the upright staggered cases.
#[test]
fn through_hole_orders_ratings_and_numbered_rows() {
    use cohdl::ast::PadDrill;
    let (checked, diagnostics) = super::super::check(
        "trimmer",
        &[
            (
                "src/bourns3314.cohdl",
                include_str!("../../lib/trimmer/src/bourns3314.cohdl"),
            ),
            (
                "src/bourns3266.cohdl",
                include_str!("../../lib/trimmer/src/bourns3266.cohdl"),
            ),
            (
                "src/bourns3296.cohdl",
                include_str!("../../lib/trimmer/src/bourns3296.cohdl"),
            ),
        ],
    );
    assert!(!checked.diags.has_errors(), "{diagnostics}");
    let w = checked.world;
    const UM: i128 = 1_000_000_000_000;
    let full = "100 101 102 103 104 105 201 202 203 204 501 502 503 504";
    for (style, wiper_y, power, codes) in [
        ("3266P", 1270, "250mW", "101 104"),
        ("3266W", -1270, "250mW", full),
        ("3296P", 1270, "500mW", "203"),
        ("3296W", 0, "500mW", "103"),
        ("3296X", 0, "500mW", "503"),
        ("3296Y", -1270, "500mW", full),
        (
            "3296Z",
            -1270,
            "500mW",
            "101 102 103 104 105 201 202 203 204 501 502 503 504",
        ),
    ] {
        let dev = format!("trimmer::Bourns{style}");
        let land = format!("trimmer::FP_Bourns_{style}");
        let fp = &w.footprints[&land];
        assert_eq!(w.designator_prefix(&dev), "RV");
        let pins = w.devices[&dev].pins_for(None);
        assert_eq!(pins.len(), 3);
        assert_eq!(fp.pads.len(), 3);
        for (n, name, x, y, shape) in [
            ("1", "CCW", -2540, -wiper_y, PadShape::Rect),
            ("2", "WIPER", 0, wiper_y, PadShape::Circle),
            ("3", "CW", 2540, -wiper_y, PadShape::Circle),
        ] {
            let pin = pins.iter().find(|p| p.name.name == name).unwrap();
            assert_eq!(pin.obligation, Obligation::Required);
            assert_eq!(pin.role_or_default(), PinRole::Passive);
            assert_eq!(pin.numbers.len(), 1);
            assert_eq!(pin.numbers[0].text, n);
            let p = fp.pads.iter().find(|p| p.number.text == n).unwrap();
            assert_eq!(
                (p.x.femto, p.y.femto, p.rotate),
                (x * UM, y * UM, 0),
                "{style} pad {n}"
            );
            let pad = &w.pads[&p.pad.name];
            assert_eq!(pad.layer.unwrap().0, PadLayer::ThroughAll);
            assert_eq!(pad.plating.unwrap().0, PadPlating::PlatedThroughHole);
            assert_eq!(pad.shape.unwrap().0, shape);
            assert!(pad.size.iter().all(|d| d.femto == 2050 * UM));
            assert!(matches!(&pad.drill,Some((PadDrill::Round(d),_)) if d.femto==1400*UM));
        }
        let specs = w.devices[&dev].spec_fields_for(None);
        let spec = |key: &str| &specs.iter().find(|f| f.name.name == key).unwrap().value;
        assert!(matches!(spec("resistance"), SpecValue::GenericRef(r) if r.name=="R"));
        for (key, value) in [
            ("tolerance", "10%"),
            ("voltage_rating", "300V"),
            ("power_rating", power),
            ("rated_power_temperature", "70C"),
            ("zero_power_temperature", "125C"),
            ("operating_min", "-55C"),
            ("operating_max", "125C"),
        ] {
            assert!(
                matches!(spec(key), SpecValue::Lit(v,_) if v.text==value),
                "{style} {key}"
            );
        }
        for code in codes.split_whitespace() {
            let fq = format!("trimmer::RV_BOURNS_{style}_1_{code}LF");
            let p = &w.parts[&fq];
            assert!(w.symbols[&fq].is_pub);
            let ohms = code[..2].parse::<i128>().unwrap() * 10i128.pow(code[2..].parse().unwrap());
            check_order(&w, &fq, &dev, code, ohms);
            assert_eq!(p.primary.field_value("mfr"), "Bourns");
            assert_eq!(p.primary.field_value("mpn"), format!("{style}-1-{code}LF"));
            assert_eq!(p.primary.footprint.as_ref().unwrap().name, land);
        }
    }
}

// Page 1 of 3006 Rev. 11/26 and 3059 Rev. 07/25. The dimensioned
// spans both start at 3. Neither wiper is halfway between the ends.
#[test]
fn side_adjust_rectangular_trimmers() {
    use cohdl::ast::PadDrill;
    let (checked, diagnostics) = super::super::check(
        "trimmer",
        &[
            (
                "src/bourns3314.cohdl",
                include_str!("../../lib/trimmer/src/bourns3314.cohdl"),
            ),
            (
                "src/bourns3006.cohdl",
                include_str!("../../lib/trimmer/src/bourns3006.cohdl"),
            ),
            (
                "src/bourns3059.cohdl",
                include_str!("../../lib/trimmer/src/bourns3059.cohdl"),
            ),
        ],
    );
    assert!(!checked.diags.has_errors(), "{diagnostics}");
    let w = checked.world;
    const UM: i128 = 1_000_000_000_000;
    for (style, x3, end_y, span, to_wiper, width, bore, power, hot, codes) in [
        (
            "3006P",
            19050 / 2 - 3300,
            1400 - 4830 / 2,
            12700,
            5080,
            2200,
            1400,
            "750mW",
            "125C",
            "101 105 202 500 503",
        ),
        (
            "3059Y",
            31750 / 2 - 6600,
            -2540 / 2,
            17780,
            7620,
            2400,
            1600,
            "1000mW",
            "150C",
            "101 102 103 104 201 202 203 204 254 501 502",
        ),
    ] {
        let dev = format!("trimmer::Bourns{style}");
        let land = format!("trimmer::FP_Bourns_{style}");
        let fp = &w.footprints[&land];
        let pins = w.devices[&dev].pins_for(None);
        assert_eq!(w.designator_prefix(&dev), "RV");
        assert_eq!((pins.len(), fp.pads.len()), (3, 3));
        for (number, contact, x, y, shape) in [
            ("1", "CCW", x3 - span, end_y, PadShape::Rect),
            ("2", "WIPER", x3 - to_wiper, end_y + 2540, PadShape::Circle),
            ("3", "CW", x3, end_y, PadShape::Circle),
        ] {
            let pin = pins.iter().find(|p| p.name.name == contact).unwrap();
            assert_eq!(pin.obligation, Obligation::Required);
            assert_eq!(pin.role_or_default(), PinRole::Passive);
            assert_eq!(pin.numbers.len(), 1);
            assert_eq!(pin.numbers[0].text, number);
            let p = fp.pads.iter().find(|p| p.number.text == number).unwrap();
            assert_eq!(
                (p.x.femto, p.y.femto, p.rotate),
                (x * UM, y * UM, 0),
                "{style} pad {number}"
            );
            let pad = &w.pads[&p.pad.name];
            assert_eq!(pad.layer.unwrap().0, PadLayer::ThroughAll);
            assert_eq!(pad.plating.unwrap().0, PadPlating::PlatedThroughHole);
            assert_eq!(pad.shape.unwrap().0, shape);
            assert!(pad.size.iter().all(|v| v.femto == width * UM));
            assert!(matches!(&pad.drill, Some((PadDrill::Round(d),_)) if d.femto == bore * UM));
        }
        let specs = w.devices[&dev].spec_fields_for(None);
        for (key, expected) in [
            ("tolerance", "10%"),
            ("voltage_rating", "400V"),
            ("power_rating", power),
            ("rated_power_temperature", "70C"),
            ("zero_power_temperature", hot),
            ("operating_min", "-55C"),
            ("operating_max", hot),
        ] {
            let field = specs.iter().find(|f| f.name.name == key).unwrap();
            assert!(
                matches!(&field.value,SpecValue::Lit(v,_) if v.text == expected),
                "{style} {key}"
            );
        }
        for code in codes.split_whitespace() {
            let fq = format!("trimmer::RV_BOURNS_{style}_1_{code}LF");
            let part = &w.parts[&fq];
            assert!(w.symbols[&fq].is_pub);
            let ohms = code[..2].parse::<i128>().unwrap() * 10i128.pow(code[2..].parse().unwrap());
            check_order(&w, &fq, &dev, code, ohms);
            assert_eq!(part.primary.field_value("mfr"), "Bourns");
            assert_eq!(
                part.primary.field_value("mpn"),
                format!("{style}-1-{code}LF")
            );
            assert_eq!(part.primary.footprint.as_ref().unwrap().name, land);
        }
    }
}

// Vishay 51009 Rev. 02-Apr-2026, pp. 1-5. The solder pattern uses
// 2.50 mm between ends, the terminals themselves use 2.54 mm.
#[test]
fn vishay_tsm4yl_lands_and_per_resistance_limits() {
    let (checked, diagnostics) = super::super::check(
        "trimmer",
        &[
            (
                "src/bourns3314.cohdl",
                include_str!("../../lib/trimmer/src/bourns3314.cohdl"),
            ),
            (
                "src/vishay_tsm4yl.cohdl",
                include_str!("../../lib/trimmer/src/vishay_tsm4yl.cohdl"),
            ),
        ],
    );
    assert!(!checked.diags.has_errors(), "{diagnostics}");
    let w = checked.world;
    let land = "trimmer::FP_Vishay_TSM4YL";
    let fp = &w.footprints[land];
    assert_eq!(fp.pads.len(), 3);
    const UM: i128 = 1_000_000_000_000;
    for (number, x, y, width) in [
        ("1", -1250, 2550, 1300),
        ("2", 0, -2550, 2000),
        ("3", 1250, 2550, 1300),
    ] {
        let p = fp.pads.iter().find(|p| p.number.text == number).unwrap();
        assert_eq!((p.x.femto, p.y.femto, p.rotate), (x * UM, y * UM, 0));
        let pad = &w.pads[&p.pad.name];
        assert_eq!(pad.layer.unwrap().0, PadLayer::TopCopper);
        assert_eq!(pad.plating.unwrap().0, PadPlating::Smd);
        assert_eq!(pad.shape.unwrap().0, PadShape::Rect);
        assert!(pad.drill.is_none());
        assert_eq!(
            (pad.size[0].femto, pad.size[1].femto),
            (width * UM, 1900 * UM)
        );
    }
    for (code, resistance, voltage, current) in [
        ("101", "100ohm", "5V", "50mA"),
        ("501", "500ohm", "11.2V", "22mA"),
        ("102", "1kohm", "15.8V", "15.8mA"),
        ("202", "2kohm", "22.3V", "11.2mA"),
        ("502", "5kohm", "35.3V", "7.1mA"),
        ("103", "10kohm", "50V", "5mA"),
        ("203", "20kohm", "70.7V", "3.5mA"),
        ("503", "50kohm", "112V", "2.2mA"),
        ("104", "100kohm", "158V", "1.6mA"),
    ] {
        let mpn = format!("TSM4YL{code}KR05");
        let fq = format!("trimmer::RV_VISHAY_{mpn}");
        let part = &w.parts[&fq];
        assert!(w.symbols[&fq].is_pub);
        assert_eq!(part.primary.field_value("mpn"), mpn);
        assert_eq!(part.primary.field_value("mfr"), "Vishay");
        assert_eq!(part.primary.footprint.as_ref().unwrap().name, land);
        let dev = &part.device.name.name;
        assert_eq!(w.designator_prefix(dev), "RV");
        let pins = w.devices[dev].pins_for(None);
        assert_eq!(pins.len(), 3);
        for (name, number) in [("CCW", "1"), ("WIPER", "2"), ("CW", "3")] {
            let pin = pins.iter().find(|p| p.name.name == name).unwrap();
            assert_eq!(pin.obligation, Obligation::Required);
            assert_eq!(pin.role_or_default(), PinRole::Passive);
            assert_eq!(pin.numbers.len(), 1);
            assert_eq!(pin.numbers[0].text, number);
        }
        let fields = w.devices[dev].spec_fields_for(None);
        for (key, expected) in [
            ("resistance", resistance),
            ("tolerance", "10%"),
            ("element_voltage_limit", "300V"),
            ("max_working_voltage", voltage),
            (
                "voltage_rating",
                match code {
                    "501" => "11000mV",
                    "203" => "70000mV",
                    "503" => "110000mV",
                    _ => voltage,
                },
            ),
            ("max_element_current", current),
            ("power_rating", "250mW"),
            ("rated_power_temperature", "85C"),
            ("zero_power_temperature", "150C"),
            ("operating_min", "-65C"),
            ("operating_max", "150C"),
        ] {
            let field = fields.iter().find(|f| f.name.name == key).unwrap();
            assert!(
                matches!(&field.value, SpecValue::Lit(v, _) if v.text == expected),
                "{mpn} {key}"
            );
        }
    }
}
