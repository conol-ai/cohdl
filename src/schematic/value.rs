//! Component value equality. A schematic may spell a quantity the way people
//! draw it (`10k`, `4k7`, `0.1uF`, `10 kΩ`) where CoHDL requires `10kohm`.
//! Equality is exact on the number: there is no rounding and no tolerance.

/// Unit spellings and the unit they denote. Longer spellings come first.
const UNITS: [(&str, &str); 8] = [
    ("ohms", "ohm"),
    ("ohm", "ohm"),
    ("Ohm", "ohm"),
    ("\u{3a9}", "ohm"),
    ("\u{2126}", "ohm"),
    ("Hz", "Hz"),
    ("F", "F"),
    ("H", "H"),
];

/// True when both texts are the same, or are the same quantity.
///
/// A unit missing on one side is accepted (`100n` for `100nF`): the symbol
/// says what the part is. Two different units never match.
pub fn same_value(a: &str, b: &str) -> bool {
    let (a, b) = (a.trim(), b.trim());
    if a == b {
        return true;
    }
    match (quantity(a), quantity(b)) {
        (Some((m1, e1, u1)), Some((m2, e2, u2))) => {
            (m1, e1) == (m2, e2) && (u1.is_none() || u2.is_none() || u1 == u2)
        }
        _ => false,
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

/// Parse to `(mantissa, power of ten, unit)` with no trailing zeros in the
/// mantissa, so equal quantities have equal parts. `None` if not a quantity.
fn quantity(text: &str) -> Option<(u128, i32, Option<&'static str>)> {
    let end = text
        .find(|c: char| !c.is_ascii_digit() && c != '.')
        .unwrap_or(text.len());
    let (number, rest) = text.split_at(end);
    let (whole, mut fraction) = number.split_once('.').unwrap_or((number, ""));
    if whole.is_empty() && fraction.is_empty() || fraction.contains('.') {
        return None;
    }
    let mut rest = rest.trim_start();
    let mut unit = None;
    for (spelling, canonical) in UNITS {
        if let Some(before) = rest.strip_suffix(spelling) {
            (rest, unit) = (before, Some(canonical));
            break;
        }
    }
    let mut exponent = 0;
    let mut chars = rest.chars();
    if let Some(marker) = chars.next() {
        // `R` is the resistor code's decimal point or bare unit: 4R7, 100R.
        if marker == 'R' {
            if unit.is_some_and(|u| u != "ohm") {
                return None;
            }
            unit = Some("ohm");
        } else {
            exponent = prefix_exponent(marker)?;
        }
        // Letter-as-decimal-point: 4k7, 2u2F.
        let tail = chars.as_str();
        if !tail.is_empty() {
            if number.contains('.') || !tail.bytes().all(|b| b.is_ascii_digit()) {
                return None;
            }
            fraction = tail;
        }
    }
    let digits = format!("{whole}{fraction}");
    let mut mantissa: u128 = digits.parse().ok()?;
    exponent -= i32::try_from(fraction.len()).ok()?;
    if mantissa == 0 {
        return Some((0, 0, unit));
    }
    while mantissa.is_multiple_of(10) {
        mantissa /= 10;
        exponent += 1;
    }
    Some((mantissa, exponent, unit))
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
            ("12MHz", "12M"),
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
            ("1Mohm", "1m"),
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
