//! Component value equality. A schematic may spell a quantity the way people
//! draw it (`10k`, `4k7`, `0.1uF`, `10 kΩ`) where CoHDL requires `10kohm`.
//! Equality is exact on the number: there is no rounding and no tolerance.

/// Unit spellings, matched without regard to ASCII case, and the unit they
/// denote. A spelling that ends with another one comes before it.
const UNITS: [(&str, &str); 8] = [
    ("ohms", "ohm"),
    ("ohm", "ohm"),
    ("\u{3a9}", "ohm"),
    ("\u{2126}", "ohm"),
    ("R", "ohm"),
    ("Hz", "Hz"),
    ("F", "F"),
    ("H", "H"),
];

/// A number with its unit. Equal quantities have equal parts.
#[derive(Debug, PartialEq, Eq)]
struct Quantity {
    /// No trailing zeros.
    mantissa: u128,
    /// Power of ten, the prefix included.
    exponent: i32,
    unit: Unit,
}

#[derive(Debug, PartialEq, Eq)]
enum Unit {
    Written(&'static str),
    /// None written. Holds what drawing convention lets it stand for, which
    /// depends on the prefix.
    Implied(&'static [&'static str]),
}

/// What a value with this prefix means when no unit is written: `10k` is a
/// resistance and `100n` a capacitance or an inductance. Hertz is never
/// implied, so `12M` is 12 Mohm and not a 12 MHz crystal.
fn implied_units(prefix_exponent: i32) -> &'static [&'static str] {
    match prefix_exponent {
        ..=-4 => &["F", "H"],
        -3..=-1 => &["ohm", "F", "H"],
        0.. => &["ohm"],
    }
}

/// True when both texts are the same, or are the same quantity. Two different
/// units never match, and a unit missing on one side must be one that the
/// value's prefix implies.
pub fn same_value(a: &str, b: &str) -> bool {
    let (a, b) = (a.trim(), b.trim());
    if a == b {
        return true;
    }
    let (Some(a), Some(b)) = (quantity(a), quantity(b)) else {
        return false;
    };
    (a.mantissa, a.exponent) == (b.mantissa, b.exponent)
        && match (&a.unit, &b.unit) {
            (Unit::Written(a), Unit::Written(b)) => a == b,
            (Unit::Written(unit), Unit::Implied(units))
            | (Unit::Implied(units), Unit::Written(unit)) => units.contains(unit),
            (Unit::Implied(a), Unit::Implied(b)) => a.iter().any(|unit| b.contains(unit)),
        }
}

fn prefix_exponent(c: char) -> Option<i32> {
    Some(match c {
        'f' => -15,
        'p' => -12,
        'n' => -9,
        'u' | '\u{b5}' | '\u{3bc}' => -6,
        'm' => -3,
        'k' | 'K' => 3,
        'M' => 6,
        'G' => 9,
        _ => return None,
    })
}

/// Split a unit off the end of `text`, which is what follows the digits.
fn split_unit(text: &str) -> (&str, Option<&'static str>) {
    // Directly after the number, a lower-case `f` is the prefix femto.
    if text == "f" {
        return (text, None);
    }
    for (spelling, unit) in UNITS {
        let Some(at) = text.len().checked_sub(spelling.len()) else {
            continue;
        };
        if text.is_char_boundary(at) && text[at..].eq_ignore_ascii_case(spelling) {
            return (&text[..at], Some(unit));
        }
    }
    (text, None)
}

/// `None` if the text is not a quantity.
fn quantity(text: &str) -> Option<Quantity> {
    let end = text
        .find(|c: char| !c.is_ascii_digit() && c != '.')
        .unwrap_or(text.len());
    let (number, rest) = text.split_at(end);
    let (whole, mut fraction) = number.split_once('.').unwrap_or((number, ""));
    if whole.is_empty() && fraction.is_empty() || fraction.contains('.') {
        return None;
    }
    let (rest, mut unit) = split_unit(rest.trim_start());
    let mut prefix = 0;
    if let Some(marker) = rest.chars().next() {
        let mut length = marker.len_utf8();
        if rest.get(..3).is_some_and(|m| m.eq_ignore_ascii_case("meg")) {
            // SPICE, where a bare `M` would be milli.
            (prefix, length) = (6, 3);
        } else if matches!(marker, 'R' | 'r') {
            // The resistor code's decimal point: 4R7.
            if unit.is_some_and(|u| u != "ohm") {
                return None;
            }
            unit = Some("ohm");
        } else {
            prefix = prefix_exponent(marker)?;
        }
        // Letter-as-decimal-point: 4k7, 2u2F.
        let tail = &rest[length..];
        if !tail.is_empty() {
            if number.contains('.') || !tail.bytes().all(|b| b.is_ascii_digit()) {
                return None;
            }
            fraction = tail;
        }
    }
    let digits = format!("{whole}{fraction}");
    let mut mantissa: u128 = digits.parse().ok()?;
    let mut exponent = prefix - i32::try_from(fraction.len()).ok()?;
    if mantissa == 0 {
        exponent = 0;
    }
    while mantissa != 0 && mantissa.is_multiple_of(10) {
        mantissa /= 10;
        exponent += 1;
    }
    let unit = unit.map_or_else(|| Unit::Implied(implied_units(prefix)), Unit::Written);
    Some(Quantity {
        mantissa,
        exponent,
        unit,
    })
}

#[cfg(test)]
mod tests {
    use super::same_value;

    #[test]
    fn equal_quantities_in_different_spellings() {
        for (design, schematic) in [
            ("10kohm", "10k"),
            ("10kohm", "10K"),
            ("10kohm", "10 k\u{3a9}"),
            ("10kohm", "0.01M"),
            ("4.7kohm", "4k7"),
            ("4.7ohm", "4R7"),
            ("100ohm", "100R"),
            ("0ohm", "0R"),
            ("0ohm", "0"),
            ("100nF", "100n"),
            ("100nF", "0.1uF"),
            ("100nF", ".1\u{b5}F"),
            ("2.2uF", "2u2"),
            ("2.2uH", "2u2"),
            ("10mohm", "10m"),
            // `R` as the unit after a prefix, and SPICE's mega.
            ("10mohm", "10mR"),
            ("1mohm", "1mR"),
            ("0.01ohm", "10mR"),
            ("4.7kohm", "4.7kR"),
            ("1Mohm", "1MEG"),
            ("1Mohm", "1Meg"),
            ("1Mohm", "1meg"),
            ("2.2Mohm", "2.2MegOhm"),
            ("16MHz", "16MEGHz"),
            // Units in any case.
            ("10kohm", "10kOhm"),
            ("10kohm", "10kOHM"),
            ("100ohm", "100r"),
            ("4.7ohm", "4r7"),
            ("4.7uH", "4.7uh"),
            ("100nF", "100nf"),
            ("100fF", "100f"),
            ("48MHz", "48Mhz"),
            ("32.768kHz", "32.768KHZ"),
            ("RP2040", " RP2040 "),
        ] {
            assert!(same_value(design, schematic), "{design} vs {schematic}");
        }
    }

    #[test]
    fn different_values_stay_different() {
        for (design, schematic) in [
            ("10kohm", "10kF"),
            ("10kohm", "10"),
            // Prefixes keep their case: m is milli and M is mega.
            ("1Mohm", "1m"),
            ("1Mohm", "1mohm"),
            ("10mohm", "10MR"),
            ("48MHz", "48mhz"),
            ("4.7uH", "4.7Uh"),
            // A missing unit is only read as one its prefix implies.
            ("12MHz", "12M"),
            ("12MHz", "12MEG"),
            ("32.768kHz", "32.768k"),
            ("50Hz", "50"),
            ("10uohm", "10u"),
            ("1kF", "1k"),
            ("1uF", "0.000001"),
            ("1nF", "1f"),
            ("10mohm", "10mRF"),
            ("100ohm", "100RR7"),
            ("100nF", "100nH"),
            ("100nF", "100nF/16V"),
            ("4.7kohm", "4.7k7"),
            ("1.2kohm", "1.2.0k"),
            ("RP2040", "RP2350"),
            ("100nF", ""),
            ("100nF", "C"),
            ("100nF", "999999999999999999999999999999999999999999n"),
        ] {
            assert!(!same_value(design, schematic), "{design} vs {schematic}");
        }
    }
}
