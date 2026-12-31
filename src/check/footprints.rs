//! RFC-018: the footprint/device pad-consistency check — the check RFC-017
//! deferred, now real because footprint pad lists are real structured data.
//!
//! Declaration-complete (review R5-4): the check walks `world.parts`, not
//! the instantiated IR, so a bad part is caught whether or not a design
//! happens to instantiate it — the correctness of a declaration-only
//! library must not depend on a consumer exercising every exported part.
//! It runs at BUILD (RFC-018 pins the pad/device comparison to `cohdl build`;
//! review R6-5), but declaration-complete — it walks `world.parts`, not the
//! instantiated IR, so an unused part is still checked. Every AVL entry's footprint is checked — an
//! alt-sourced part must fit the same land pattern, or the mismatch stays
//! latent until a fab swaps sources. A footprint with a fully EMPTY body is
//! RFC-017's stage-one placeholder and is exempt (a courtyard-only
//! footprint is real content whose pad set is ∅, not a placeholder). The
//! permanence of that exemption is a documented deviation from RFC-018's
//! exact-match rule (docs/compliance-report.md, review R5-4).

use crate::ast::FootprintDef;
use crate::diag::{Diagnostic, Diagnostics};
use crate::resolve::{short, World};
use std::collections::BTreeSet;

/// A footprint with no body content at all — RFC-017's stage-one
/// placeholder shape, exempt from the pad-consistency check and from
/// geometry projection.
pub fn is_placeholder(fp: &FootprintDef) -> bool {
    fp.pads.is_empty()
        && fp.mount_holes.is_empty()
        && fp.board_fit.is_empty()
        && fp.plated_elbows.is_empty()
        && fp.courtyard.is_none()
        && fp.keepouts.is_empty()
        && fp.silkscreen_ref.is_none()
}

/// RFC-035 §2: why a `model` path is not package-relative or not a model
/// file, with the byte range (within the path string) of the offending
/// segment — `None` when the path is acceptable. One rule set, two callers:
/// the declaration check (E816) and the `publish` pre-flight probe (E817),
/// which runs without a check and must never join an absolute or escaping
/// path under the package root. The package-relative rules mirror RFC-020's
/// `board_outline` hygiene (no absolute, `..`, drive letter or URL), plus
/// the RFC-035 refusal of variable paths (`$…`, `${…}`).
pub fn model_path_problem(path: &str) -> Option<(std::ops::Range<usize>, String)> {
    if path.is_empty() {
        return Some((0..0, "the model path is empty".to_string()));
    }
    let b = path.as_bytes();
    if b[0] == b'/' || b[0] == b'\\' {
        return Some((
            0..1,
            format!(
                "`{path}` is an absolute path — a model path is relative to its own package root"
            ),
        ));
    }
    if b.len() >= 2 && b[0].is_ascii_alphabetic() && b[1] == b':' {
        return Some((
            0..2,
            format!("`{path}` starts with a drive letter — a model path is relative to its own package root"),
        ));
    }
    if let Some(i) = path.find("://") {
        return Some((
            0..i + 3,
            format!("`{path}` is a URL — a model is a file vendored inside the package"),
        ));
    }
    // Segments with their byte offsets, split on either separator.
    let mut segs: Vec<(usize, &str)> = Vec::new();
    let mut start = 0;
    for (i, c) in path.char_indices() {
        if c == '/' || c == '\\' {
            segs.push((start, &path[start..i]));
            start = i + 1;
        }
    }
    segs.push((start, &path[start..]));
    if let Some((at, seg)) = segs.iter().find(|(_, seg)| seg.contains('$')) {
        return Some((
            *at..*at + seg.len(),
            format!("`{seg}` is a variable — a model reached through an environment variable is not pinned by the package hash; vendor the file inside the package"),
        ));
    }
    if let Some((at, _)) = segs.iter().find(|(_, seg)| *seg == "..") {
        return Some((
            *at..*at + 2,
            "`..` leaves the package root — a model path stays inside its own package".to_string(),
        ));
    }
    let (last_at, last) = *segs.last().expect("split yields at least one segment");
    let ext_ok = match last.rfind('.') {
        Some(dot) => {
            let ext = last[dot + 1..].to_ascii_lowercase();
            ext == "step" || ext == "stp" || ext == "wrl"
        }
        None => false,
    };
    if !ext_ok {
        let range = match last.rfind('.') {
            Some(dot) => last_at + dot..last_at + last.len(),
            None => last_at..last_at + last.len(),
        };
        return Some((
            range,
            format!("`{last}` is not a model file — the extension must be `.step`, `.stp` or `.wrl` (any case)"),
        ));
    }
    None
}

/// The `Span` of a byte range inside a string literal's span (which
/// includes its opening and closing quotes).
pub fn span_in_string(lit: crate::span::Span, range: std::ops::Range<usize>) -> crate::span::Span {
    crate::span::Span::new(
        lit.file,
        lit.start + 1 + range.start as u32,
        lit.start + 1 + range.end as u32,
    )
}

pub fn check_pad_consistency(world: &World, diags: &mut Diagnostics) {
    // One report per (part, footprint) pair.
    let mut reported: BTreeSet<(&str, &str)> = BTreeSet::new();
    for (part_name, part) in &world.parts {
        let Some(device) = world.devices.get(&part.device.name.name) else {
            continue; // unresolved device: reported at declaration check
        };
        // A part pins its own structural variant (RFC-008).
        let variant = part.device.variant.as_ref().map(|v| v.name.as_str());
        // Skip the pad comparison unless the variant selection is structurally
        // VALID (review R6-5/R7-8): `pins_for` returns an empty set for any
        // ill-formed selection, which would fabricate a spurious "extra pad"
        // E807 on top of the real E903 (unknown variant) / E904 (missing
        // selector) / E905 (selector on a non-variant device).
        let variant_ok = match (device.has_variants(), variant) {
            (true, Some(v)) => device.variants.iter().any(|dv| dv.name == v),
            (true, None) => false, // E904: a variant device needs a selector
            (false, None) => true, // ordinary device, no selector: fine
            (false, Some(_)) => false, // E905: selector on a non-variant device
        };
        if !variant_ok {
            continue;
        }
        for entry in std::iter::once(&part.primary).chain(part.alts.iter()) {
            let Some(fp_ref) = &entry.footprint else {
                continue;
            };
            let Some(fp) = world.footprints.get(&fp_ref.name) else {
                continue; // unresolved footprint: reported at declaration check
            };
            if is_placeholder(fp) {
                continue; // stage-one placeholder (RFC-017 migration)
            }
            if !reported.insert((part_name.as_str(), fp_ref.name.as_str())) {
                continue;
            }
            let device_pins: BTreeSet<&str> = device
                .pins_for(variant)
                .iter()
                .flat_map(|p| p.numbers.iter().map(|n| n.text.as_str()))
                .collect();
            let fp_pads: BTreeSet<&str> = fp.pads.iter().map(|p| p.number.text.as_str()).collect();
            if device_pins == fp_pads {
                continue;
            }
            let missing: Vec<&str> = device_pins.difference(&fp_pads).copied().collect();
            let extra: Vec<&str> = fp_pads.difference(&device_pins).copied().collect();
            let mut parts_msg = Vec::new();
            if !missing.is_empty() {
                parts_msg.push(format!(
                    "missing pad{} {}",
                    if missing.len() == 1 { "" } else { "s" },
                    missing
                        .iter()
                        .map(|n| format!("`{}`", n))
                        .collect::<Vec<_>>()
                        .join(", ")
                ));
            }
            if !extra.is_empty() {
                parts_msg.push(format!(
                    "extra pad{} {}",
                    if extra.len() == 1 { "" } else { "s" },
                    extra
                        .iter()
                        .map(|n| format!("`{}`", n))
                        .collect::<Vec<_>>()
                        .join(", ")
                ));
            }
            diags.push(
                Diagnostic::error(
                    "E807",
                    fp_ref.span,
                    format!(
                        "footprint `{}` does not match device `{}`'s pins: {}",
                        short(&fp_ref.name),
                        short(&part.device.name.name),
                        parts_msg.join("; ")
                    ),
                )
                .with_secondary(
                    fp.name.span,
                    "the footprint's pads are declared here".to_string(),
                )
                .with_help(
                    "the footprint's distinct electrical pad-number set must exactly match the device pin-number set; one number may have multiple physical placements",
                ),
            );
        }
    }
}
