//! Diff two neutral netlists. Equivalence is defined in
//! docs/schematic_equiv.md: equal designator sets, equal partitions of
//! physical pins into nets, and equal values unless the caller opts out.

use super::{value::same_value, Component, Net, PinRef, RefDes, SchematicNetlist};
use crate::emit::json::json_str;
use std::collections::{BTreeMap, BTreeSet};
use std::fmt::Write as _;

/// Bumped only on a breaking change to the JSON shape.
pub const SCHEMA_VERSION: u32 = 1;

#[derive(Debug, Clone, Copy, Default)]
pub struct Options {
    pub ignore_values: bool,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord)]
pub enum Side {
    Design,
    Schematic,
}

impl Side {
    fn name(self) -> &'static str {
        match self {
            Side::Design => "design",
            Side::Schematic => "schematic",
        }
    }
}

/// Where some pins of one side's net are on the other side.
#[derive(Debug, Clone, PartialEq, Eq)]
pub enum Place {
    /// On a net that connects at least two pins.
    Net(String),
    /// Present, and connected to nothing.
    Unconnected,
    /// The component exists but has no pin with this number.
    Absent,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Fragment {
    pub place: Place,
    pub pins: BTreeSet<PinRef>,
    /// Of the unconnected pins, those alone on a net that a label or power
    /// symbol names: the end of a cut that still has its label. Text report
    /// only.
    pub alone: BTreeMap<PinRef, String>,
}

/// A finding that does not affect equivalence.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Warning {
    pub text: String,
    /// The pins it is about, listed after the text; empty if none.
    pub pins: Vec<String>,
}

impl Warning {
    pub fn new(text: impl Into<String>) -> Self {
        Warning {
            text: text.into(),
            pins: Vec::new(),
        }
    }

    fn render(&self, pins: String) -> String {
        if self.pins.is_empty() {
            self.text.clone()
        } else {
            format!("{}: {pins}", self.text)
        }
    }
}

/// The most pins the text report lists in one place. JSON lists all.
const MAX_LISTED: usize = 16;

fn shorten(pins: &[String]) -> String {
    match pins.len().checked_sub(MAX_LISTED) {
        None | Some(0) => pins.join(", "),
        Some(more) => format!(
            "{} … and {more} more (--json lists all)",
            pins[..MAX_LISTED].join(", ")
        ),
    }
}

fn short_pins<'a>(pins: impl IntoIterator<Item = &'a PinRef>) -> String {
    let pins: Vec<String> = pins.into_iter().map(PinRef::to_string).collect();
    shorten(&pins)
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub enum Difference {
    /// In the design, not in the schematic.
    MissingComponent(RefDes, Component, Vec<(String, String)>),
    /// In the schematic, not in the design.
    ExtraComponent(RefDes, Component, Vec<(String, String)>),
    ValueMismatch {
        refdes: RefDes,
        design: String,
        /// The MPN that would have matched too. Text report only.
        mpn: Option<String>,
        schematic: String,
    },
    /// One design net whose pins are not all together in the schematic.
    NetSplit {
        net: String,
        /// The schematic net holding most of it, if any.
        matched: Option<String>,
        missing: BTreeSet<PinRef>,
        fragments: Vec<Fragment>,
    },
    /// One schematic net that joins pins the design keeps apart.
    NetShort {
        net: String,
        /// The design net it mostly corresponds to, if any.
        matched: Option<String>,
        extra: BTreeSet<PinRef>,
        fragments: Vec<Fragment>,
    },
}

impl Difference {
    pub fn kind(&self) -> &'static str {
        match self {
            Difference::MissingComponent(..) => KINDS[0],
            Difference::ExtraComponent(..) => KINDS[1],
            Difference::ValueMismatch { .. } => KINDS[2],
            Difference::NetSplit { .. } => KINDS[3],
            Difference::NetShort { .. } => KINDS[4],
        }
    }
}

/// Every difference kind, in report order.
pub const KINDS: [&str; 5] = [
    "missing_component",
    "extra_component",
    "value_mismatch",
    "net_split",
    "net_short",
];

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Counts {
    pub components: usize,
    /// Nets joining at least two pins.
    pub nets: usize,
    pub connected_pins: usize,
    pub no_connects: usize,
}

impl Counts {
    fn of(side: &SchematicNetlist) -> Self {
        let connections = side.nets.iter().filter(|n| n.is_connection());
        Counts {
            components: side.components.len(),
            nets: connections.clone().count(),
            connected_pins: connections.map(|n| n.pins.len()).sum(),
            no_connects: side.no_connects.len(),
        }
    }
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Report {
    pub design: Counts,
    pub schematic: Counts,
    pub values_compared: bool,
    pub differences: Vec<Difference>,
    pub warnings: Vec<Warning>,
}

pub fn compare(
    design: &SchematicNetlist,
    schematic: &SchematicNetlist,
    options: Options,
) -> Report {
    let mut differences = Vec::new();
    let only_in = |a: &SchematicNetlist, b: &SchematicNetlist| -> Vec<RefDes> {
        let keys = a.components.keys();
        keys.filter(|r| !b.components.contains_key(r))
            .cloned()
            .collect()
    };
    for refdes in only_in(design, schematic) {
        let connections = connections(design, &refdes);
        let component = design.components[&refdes].clone();
        differences.push(Difference::MissingComponent(refdes, component, connections));
    }
    for refdes in only_in(schematic, design) {
        let connections = connections(schematic, &refdes);
        let component = schematic.components[&refdes].clone();
        differences.push(Difference::ExtraComponent(refdes, component, connections));
    }
    if !options.ignore_values {
        for (refdes, component) in &design.components {
            let Some(other) = schematic.components.get(refdes) else {
                continue;
            };
            let mpn = component.mpn_as_value.as_deref().map(str::trim);
            if !same_value(&component.value, &other.value) && mpn != Some(other.value.trim()) {
                differences.push(Difference::ValueMismatch {
                    refdes: refdes.clone(),
                    design: component.value.clone(),
                    mpn: component.mpn_as_value.clone(),
                    schematic: other.value.clone(),
                });
            }
        }
    }

    // A component on one side only is reported above, once. Its pins are left
    // out of the net comparison so they do not repeat it on every net.
    let shared = |side: &SchematicNetlist| -> Vec<Net> {
        side.nets
            .iter()
            .map(|net| Net {
                name: net.name.clone(),
                pins: net
                    .pins
                    .iter()
                    .filter(|p| {
                        design.components.contains_key(&p.refdes)
                            && schematic.components.contains_key(&p.refdes)
                    })
                    .cloned()
                    .collect(),
            })
            .filter(Net::is_connection)
            .collect()
    };
    let (design_nets, schematic_nets) = (shared(design), shared(schematic));
    for net in &design_nets {
        let fragments = locate(net, &schematic_nets, schematic);
        if fragments.len() > 1 || !matches!(fragments[0].place, Place::Net(_)) {
            let (matched, missing) = best_match(&fragments);
            differences.push(Difference::NetSplit {
                net: net.name.clone(),
                matched,
                missing,
                fragments,
            });
        }
    }
    for net in &schematic_nets {
        let fragments = locate(net, &design_nets, design);
        if fragments.len() > 1 || !matches!(fragments[0].place, Place::Net(_)) {
            let (matched, extra) = best_match(&fragments);
            differences.push(Difference::NetShort {
                net: net.name.clone(),
                matched,
                extra,
                fragments,
            });
        }
    }

    Report {
        design: Counts::of(design),
        schematic: Counts::of(schematic),
        values_compared: !options.ignore_values,
        differences,
        warnings: warnings(design, schematic),
    }
}

/// `(pin, net name)` for each connected pin of one component.
fn connections(side: &SchematicNetlist, refdes: &RefDes) -> Vec<(String, String)> {
    let mut out: BTreeMap<&PinRef, &str> = BTreeMap::new();
    for net in side.nets.iter().filter(|n| n.is_connection()) {
        for pin in net.pins.iter().filter(|p| p.refdes == *refdes) {
            out.insert(pin, &net.name);
        }
    }
    out.into_iter()
        .map(|(pin, net)| (pin.pin.clone(), net.to_string()))
        .collect()
}

/// Group a net's pins by where they are on the other side: nets first, in
/// order of their smallest shared pin, then unconnected pins, then absent ones.
fn locate(net: &Net, other_nets: &[Net], other: &SchematicNetlist) -> Vec<Fragment> {
    let mut on_nets: BTreeMap<usize, BTreeSet<PinRef>> = BTreeMap::new();
    let (mut unconnected, mut absent) = (BTreeSet::new(), BTreeSet::new());
    for pin in &net.pins {
        if let Some(i) = other_nets.iter().position(|n| n.pins.contains(pin)) {
            on_nets.entry(i).or_default().insert(pin.clone());
            continue;
        }
        let known = &other.components[&pin.refdes].pins;
        if known.is_empty() || known.contains(&pin.pin) {
            unconnected.insert(pin.clone());
        } else {
            absent.insert(pin.clone());
        }
    }
    let mut fragments: Vec<Fragment> = on_nets
        .into_iter()
        .map(|(i, pins)| Fragment {
            place: Place::Net(other_nets[i].name.clone()),
            pins,
            alone: BTreeMap::new(),
        })
        .collect();
    fragments.sort_by(|a, b| a.pins.cmp(&b.pins));
    for (place, pins) in [(Place::Unconnected, unconnected), (Place::Absent, absent)] {
        if !pins.is_empty() {
            let alone = match place {
                Place::Unconnected => alone_on_named_nets(&pins, other),
                _ => BTreeMap::new(),
            };
            fragments.push(Fragment { place, pins, alone });
        }
    }
    fragments
}

fn alone_on_named_nets(
    pins: &BTreeSet<PinRef>,
    side: &SchematicNetlist,
) -> BTreeMap<PinRef, String> {
    // Names made up for unnamed nets, by our reader and by KiCad.
    let generated = |name: &str| name.starts_with("Net-(") || name.starts_with("unconnected-(");
    side.nets
        .iter()
        .filter(|net| net.pins.len() == 1 && !generated(&net.name))
        .filter_map(|net| Some((net.pins.first()?, &net.name)))
        .filter(|(pin, _)| pins.contains(pin))
        .map(|(pin, name)| (pin.clone(), name.clone()))
        .collect()
}

/// The other side's net holding most of the pins (the first on a tie), and
/// every pin that is not on it.
fn best_match(fragments: &[Fragment]) -> (Option<String>, BTreeSet<PinRef>) {
    let mut best: Option<(usize, &str)> = None;
    for (i, fragment) in fragments.iter().enumerate() {
        if let Place::Net(name) = &fragment.place {
            if best.is_none_or(|(b, _)| fragment.pins.len() > fragments[b].pins.len()) {
                best = Some((i, name));
            }
        }
    }
    let rest = fragments
        .iter()
        .enumerate()
        .filter(|(i, _)| best.is_none_or(|(b, _)| b != *i))
        .flat_map(|(_, f)| f.pins.iter().cloned())
        .collect();
    (best.map(|(_, name)| name.to_string()), rest)
}

/// Findings that do not affect equivalence.
fn warnings(design: &SchematicNetlist, schematic: &SchematicNetlist) -> Vec<Warning> {
    let mut out: Vec<Warning> = schematic.warnings.iter().map(Warning::new).collect();
    let mut push = |what: &str, pins: BTreeSet<&PinRef>| {
        if !pins.is_empty() {
            out.push(Warning {
                text: what.to_string(),
                pins: pins.iter().map(|p| p.to_string()).collect(),
            });
        }
    };
    let connected: BTreeSet<&PinRef> = schematic
        .nets
        .iter()
        .filter(|n| n.is_connection())
        .flat_map(|n| &n.pins)
        .collect();
    push(
        "connected in the schematic but also marked no-connect there",
        schematic
            .no_connects
            .iter()
            .filter(|p| connected.contains(p))
            .collect(),
    );
    push(
        "`nc` in the design, unconnected but not marked no-connect in the schematic",
        design
            .no_connects
            .difference(&schematic.no_connects)
            .filter(|p| !connected.contains(p) && !schematic.unconnectable.contains(p))
            .filter(|p| {
                let component = schematic.components.get(&p.refdes);
                component.is_some_and(|c| c.pins.contains(&p.pin))
            })
            .collect(),
    );
    push(
        "marked no-connect in the schematic but not `nc` in the design",
        schematic
            .no_connects
            .difference(&design.no_connects)
            .filter(|p| !connected.contains(p) && design.components.contains_key(&p.refdes))
            .collect(),
    );
    for (refdes, component) in &design.components {
        let Some(other) = schematic.components.get(refdes) else {
            continue;
        };
        if component.pins.is_empty() || other.pins.is_empty() {
            continue; // pinless, or the format does not list pins
        }
        let numbers = |a: &BTreeSet<String>, b: &BTreeSet<String>, text: String| {
            let pins: BTreeSet<PinRef> =
                a.difference(b).map(|n| PinRef::new(&refdes.0, n)).collect();
            let pins: Vec<String> = pins.into_iter().map(|p| p.pin).collect();
            (!pins.is_empty()).then_some(Warning { text, pins })
        };
        let name = &refdes.0;
        out.extend(numbers(
            &component.pins,
            &other.pins,
            format!("the symbol for {name} lacks pins"),
        ));
        out.extend(numbers(
            &other.pins,
            &component.pins,
            format!("the symbol for {name} has pins the design's device lacks"),
        ));
    }
    out
}

// ---- rendering ------------------------------------------------------------

/// What was compared, for report headers.
pub struct Subject<'a> {
    pub design: &'a str,
    pub path: &'a str,
    pub format: &'a str,
}

fn plural(n: usize, noun: &str) -> String {
    format!("{n} {noun}{}", if n == 1 { "" } else { "s" })
}

impl Report {
    pub fn equivalent(&self) -> bool {
        self.differences.is_empty()
    }

    pub fn render_human(&self, subject: &Subject) -> String {
        let mut out = String::new();
        for difference in &self.differences {
            render_difference(&mut out, difference);
        }
        for warning in &self.warnings {
            let _ = writeln!(out, "warning: {}", warning.render(shorten(&warning.pins)));
        }
        for (label, c) in [("design", &self.design), ("schematic", &self.schematic)] {
            let _ = writeln!(
                out,
                "{label}: {}, {} joining {}",
                plural(c.components, "component"),
                plural(c.nets, "net"),
                plural(c.connected_pins, "pin"),
            );
        }
        let verdict = if self.equivalent() {
            "EQUIVALENT".to_string()
        } else {
            format!(
                "NOT EQUIVALENT: {}",
                plural(self.differences.len(), "difference")
            )
        };
        let values = if self.values_compared {
            ""
        } else {
            " (values not compared)"
        };
        let _ = writeln!(
            out,
            "`{}` and `{}` ({}): {verdict}{values}",
            subject.design, subject.path, subject.format
        );
        out
    }

    pub fn render_json(&self, subject: &Subject) -> String {
        let mut out = String::from("{\n");
        let _ = writeln!(out, "  \"schema_version\": {SCHEMA_VERSION},");
        let _ = writeln!(out, "  \"equivalent\": {},", self.equivalent());
        let _ = writeln!(out, "  \"values_compared\": {},", self.values_compared);
        let counts = |c: &Counts| {
            format!(
                "\"components\": {}, \"nets\": {}, \"connected_pins\": {}, \"no_connects\": {}",
                c.components, c.nets, c.connected_pins, c.no_connects
            )
        };
        let _ = writeln!(
            out,
            "  \"design\": {{ \"name\": {}, {} }},",
            json_str(subject.design),
            counts(&self.design)
        );
        let _ = writeln!(
            out,
            "  \"schematic\": {{ \"path\": {}, \"format\": {}, {} }},",
            json_str(subject.path),
            json_str(subject.format),
            counts(&self.schematic)
        );
        let by_kind: Vec<String> = KINDS
            .iter()
            .map(|kind| {
                let n = self.differences.iter().filter(|d| d.kind() == *kind);
                format!("\"{kind}\": {}", n.count())
            })
            .collect();
        let _ = writeln!(out, "  \"counts\": {{ {} }},", by_kind.join(", "));
        let differences: Vec<String> = self.differences.iter().map(difference_json).collect();
        let _ = writeln!(out, "  \"differences\": {},", lines(&differences));
        let warnings: Vec<String> = self
            .warnings
            .iter()
            .map(|w| json_str(&w.render(w.pins.join(", "))))
            .collect();
        let _ = writeln!(out, "  \"warnings\": {}", lines(&warnings));
        out.push_str("}\n");
        out
    }
}

/// A JSON array with one element per line.
fn lines(items: &[String]) -> String {
    if items.is_empty() {
        return "[]".to_string();
    }
    format!("[\n    {}\n  ]", items.join(",\n    "))
}

fn pins_json(pins: &BTreeSet<PinRef>) -> String {
    let pins: Vec<String> = pins
        .iter()
        .map(|p| {
            format!(
                "{{ \"ref\": {}, \"pin\": {} }}",
                json_str(&p.refdes.0),
                json_str(&p.pin)
            )
        })
        .collect();
    format!("[{}]", pins.join(", "))
}

fn difference_json(difference: &Difference) -> String {
    let kind = json_str(difference.kind());
    match difference {
        Difference::MissingComponent(refdes, component, connections)
        | Difference::ExtraComponent(refdes, component, connections) => {
            let attributes: Vec<String> = component
                .attributes
                .iter()
                .map(|(k, v)| format!("{}: {}", json_str(k), json_str(v)))
                .collect();
            let connections: Vec<String> = connections
                .iter()
                .map(|(pin, net)| {
                    format!(
                        "{{ \"pin\": {}, \"net\": {} }}",
                        json_str(pin),
                        json_str(net)
                    )
                })
                .collect();
            format!(
                "{{ \"kind\": {kind}, \"ref\": {}, \"value\": {}, \"attributes\": {{{}}}, \"connections\": [{}] }}",
                json_str(&refdes.0),
                json_str(&component.value),
                attributes.join(", "),
                connections.join(", ")
            )
        }
        Difference::ValueMismatch {
            refdes,
            design,
            schematic,
            ..
        } => format!(
            "{{ \"kind\": {kind}, \"ref\": {}, \"design_value\": {}, \"schematic_value\": {} }}",
            json_str(&refdes.0),
            json_str(design),
            json_str(schematic)
        ),
        Difference::NetSplit {
            net,
            matched,
            missing,
            fragments,
        } => net_json(
            &kind,
            (Side::Design, net, matched),
            ("missing_pins", missing),
            fragments,
        ),
        Difference::NetShort {
            net,
            matched,
            extra,
            fragments,
        } => net_json(
            &kind,
            (Side::Schematic, net, matched),
            ("extra_pins", extra),
            fragments,
        ),
    }
}

fn net_json(
    kind: &str,
    (side, net, matched): (Side, &str, &Option<String>),
    (pins_key, pins): (&str, &BTreeSet<PinRef>),
    fragments: &[Fragment],
) -> String {
    let matched = matched.as_deref().map_or("null".to_string(), json_str);
    let own = json_str(net);
    let (design, schematic) = match side {
        Side::Design => (own, matched),
        Side::Schematic => (matched, own),
    };
    let fragments: Vec<String> = fragments
        .iter()
        .map(|f| {
            let (status, name) = match &f.place {
                Place::Net(name) => ("net", json_str(name)),
                Place::Unconnected => ("unconnected", "null".to_string()),
                Place::Absent => ("absent", "null".to_string()),
            };
            format!(
                "{{ \"status\": \"{status}\", \"net\": {name}, \"pins\": {} }}",
                pins_json(&f.pins)
            )
        })
        .collect();
    format!(
        "{{ \"kind\": {kind}, \"design_net\": {design}, \"schematic_net\": {schematic}, \"{pins_key}\": {}, \"fragments\": [{}] }}",
        pins_json(pins),
        fragments.join(", ")
    )
}

fn render_difference(out: &mut String, difference: &Difference) {
    let component =
        |out: &mut String, what: &str, r: &RefDes, c: &Component, nets: &[(String, String)]| {
            let _ = writeln!(out, "{what} component {} (value `{}`)", r.0, c.value);
            for (name, value) in &c.attributes {
                let _ = writeln!(out, "    {name}: {value}");
            }
            for (pin, net) in nets {
                let _ = writeln!(out, "    pin {pin} on net `{net}`");
            }
        };
    let fragments = |out: &mut String, side: Side, fragments: &[Fragment]| {
        for f in fragments {
            let place = match &f.place {
                Place::Net(name) => format!("on {} net `{name}`", side.name()),
                Place::Unconnected => format!("unconnected in the {}", side.name()),
                Place::Absent => format!("no such pin in the {}", side.name()),
            };
            for (pin, net) in &f.alone {
                let _ = writeln!(out, "    alone on {} net `{net}`: {pin}", side.name());
            }
            let rest: Vec<&PinRef> = f.pins.iter().filter(|p| !f.alone.contains_key(p)).collect();
            if !rest.is_empty() {
                let _ = writeln!(out, "    {place}: {}", short_pins(rest));
            }
        }
    };
    match difference {
        Difference::MissingComponent(refdes, c, nets) => {
            component(out, "missing", refdes, c, nets);
        }
        Difference::ExtraComponent(refdes, c, nets) => component(out, "extra", refdes, c, nets),
        Difference::ValueMismatch {
            refdes,
            design,
            mpn,
            schematic,
        } => {
            let mpn = mpn
                .as_ref()
                .filter(|mpn| *mpn != design)
                .map_or(String::new(), |mpn| format!(" (or MPN `{mpn}`)"));
            let _ = writeln!(
                out,
                "value of {}: design `{design}`{mpn}, schematic `{schematic}`",
                refdes.0
            );
        }
        Difference::NetSplit {
            net,
            matched,
            missing,
            fragments: parts,
        } => {
            let target = matched
                .as_ref()
                .map_or(String::new(), |m| format!(" from schematic net `{m}`"));
            let _ = writeln!(
                out,
                "split: design net `{net}` is not one net in the schematic; missing{target}: {}",
                short_pins(missing)
            );
            fragments(out, Side::Schematic, parts);
        }
        Difference::NetShort {
            net,
            matched,
            extra,
            fragments: parts,
        } => {
            let target = matched
                .as_ref()
                .map_or(String::new(), |m| format!(" beyond design net `{m}`"));
            let _ = writeln!(
                out,
                "short: schematic net `{net}` joins pins the design keeps apart; extra{target}: {}",
                short_pins(extra)
            );
            fragments(out, Side::Design, parts);
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    /// `side("A: R1.1 C1.1; B: R1.2", "C1.2")`, all parts with value `v`.
    fn side(nets: &str, no_connects: &str) -> SchematicNetlist {
        let pin = |p: &str| {
            let (r, n) = p.split_once('.').unwrap();
            PinRef::new(r, n)
        };
        let nets: Vec<Net> = nets
            .split(';')
            .map(|n| n.split_once(':').unwrap())
            .map(|(name, pins)| Net {
                name: name.trim().to_string(),
                pins: pins.split_whitespace().map(pin).collect(),
            })
            .collect();
        let no_connects: BTreeSet<PinRef> = no_connects.split_whitespace().map(pin).collect();
        let mut components: BTreeMap<RefDes, Component> = BTreeMap::new();
        for p in nets.iter().flat_map(|n| &n.pins).chain(&no_connects) {
            let c = components.entry(p.refdes.clone()).or_default();
            c.value = "v".to_string();
            c.pins.insert(p.pin.clone());
        }
        SchematicNetlist::assemble(components, nets, no_connects, Vec::new()).unwrap()
    }

    fn diff(design: &SchematicNetlist, schematic: &SchematicNetlist) -> Vec<Difference> {
        compare(design, schematic, Options::default()).differences
    }

    fn pins(text: &str) -> BTreeSet<PinRef> {
        side(&format!("x: {text}"), "").nets[0].pins.clone()
    }

    #[test]
    fn equal_partitions_ignore_names_and_single_pin_nets() {
        let a = side("A: R1.1 C1.1; B: R1.2; C: C1.2", "");
        let b = side("Net-1: C1.1 R1.1; Z: C1.2 ; Y: R1.2", "");
        assert_eq!(diff(&a, &b), vec![]);
        assert_eq!(diff(&b, &a), vec![]);
    }

    #[test]
    fn a_component_on_one_side_is_reported_once_with_its_wiring() {
        let a = side("A: R1.1 C1.1 C2.1; B: R1.2 C1.2 C2.2", "");
        let b = side("A: R1.1 C1.1; B: R1.2 C1.2", "");
        let want = vec![
            ("1".to_string(), "A".to_string()),
            ("2".to_string(), "B".to_string()),
        ];
        let d = diff(&a, &b);
        assert!(
            matches!(&d[..], [Difference::MissingComponent(r, _, nets)] if r.0 == "C2" && *nets == want),
            "{d:?}"
        );
        let d = diff(&b, &a);
        assert!(
            matches!(&d[..], [Difference::ExtraComponent(r, _, nets)] if r.0 == "C2" && *nets == want),
            "{d:?}"
        );
    }

    #[test]
    fn values_compare_by_quantity_and_can_be_ignored() {
        let mut a = side("A: R1.1 C1.1", "");
        let mut b = a.clone();
        let r1 = RefDes("R1".into());
        a.components.get_mut(&r1).unwrap().value = "10kohm".into();
        b.components.get_mut(&r1).unwrap().value = "10k".into();
        assert_eq!(diff(&a, &b), vec![]);
        b.components.get_mut(&r1).unwrap().value = "4.7k".into();
        assert!(
            matches!(&diff(&a, &b)[..], [Difference::ValueMismatch { refdes, .. }] if *refdes == r1)
        );
        let options = Options {
            ignore_values: true,
        };
        assert!(compare(&a, &b, options).equivalent());
    }

    #[test]
    fn an_mpn_stands_in_for_a_device_name_exactly() {
        let mut a = side("A: D1.1 C1.1", "");
        let mut b = a.clone();
        let d1 = RefDes("D1".into());
        let design = a.components.get_mut(&d1).unwrap();
        design.value = "X1N4148".into();
        design.mpn_as_value = Some("1N4148".into());
        for (value, matches) in [
            ("X1N4148", true),
            ("1N4148", true),
            (" 1N4148 ", true),
            ("1n4148", false),
            ("1N4148W", false),
            ("", false),
        ] {
            b.components.get_mut(&d1).unwrap().value = value.into();
            assert_eq!(diff(&a, &b).is_empty(), matches, "{value}");
        }
        let text = compare(&a, &b, Options::default()).render_human(&SUBJECT);
        let want = "value of D1: design `X1N4148` (or MPN `1N4148`), schematic ``\n";
        assert!(text.contains(want), "{text}");
    }

    #[test]
    fn split_short_and_moved_pins() {
        let whole = side("A: R1.1 C1.1 U1.1 U1.2", "");
        let halves = side("P: R1.1 C1.1 U1.1; Q: U1.2", "");
        let d = diff(&whole, &halves);
        let [Difference::NetSplit {
            net,
            matched,
            missing,
            fragments,
        }] = &d[..]
        else {
            panic!("{d:?}")
        };
        assert_eq!((net.as_str(), matched.as_deref()), ("A", Some("P")));
        assert_eq!(*missing, pins("U1.2"));
        assert_eq!(fragments[1].place, Place::Unconnected);

        let d = diff(&halves, &whole);
        assert!(
            matches!(&d[..], [Difference::NetShort { net, extra, .. }] if net == "A" && *extra == pins("U1.2")),
            "{d:?}"
        );

        // One wire on the wrong net shows both where it left and arrived.
        let a = side("A: R1.1 C1.1 U1.1; B: R1.2 C1.2 U1.2", "");
        let b = side("A: R1.1 C1.1; B: R1.2 C1.2 U1.2 U1.1", "");
        let d = diff(&a, &b);
        assert!(
            matches!(&d[..], [
                Difference::NetSplit { net: n1, missing, .. },
                Difference::NetShort { net: n2, extra, .. },
            ] if n1 == "A" && n2 == "B" && *missing == pins("U1.1") && missing == extra),
            "{d:?}"
        );
    }

    #[test]
    fn no_connect_rules() {
        let nc = side("A: R1.1 C1.1", "U1.4");
        let bare = side("A: R1.1 C1.1; x: U1.4", "");
        let wired = side("A: R1.1 C1.1 U1.4", "");
        // Marker or not, unconnected equals unconnected, with a warning.
        for (a, b, what) in [
            (&nc, &bare, "not marked no-connect"),
            (&bare, &nc, "not `nc` in the design"),
        ] {
            let r = compare(a, b, Options::default());
            assert!(r.equivalent());
            assert!(r.warnings[0].text.contains(what));
            assert_eq!(r.warnings[0].pins, ["U1.4"]);
        }
        // Connected against unconnected is always a difference.
        assert_eq!(diff(&nc, &wired)[0].kind(), "net_short");
        assert_eq!(diff(&wired, &nc)[0].kind(), "net_split");
        // A net with no counterpart at all has no match.
        let d = diff(&side("A: R1.1 C1.1", ""), &side("a: R1.1; b: C1.1", ""));
        assert!(
            matches!(&d[..], [Difference::NetSplit { matched: None, missing, .. }] if *missing == pins("R1.1 C1.1")),
            "{d:?}"
        );
    }

    #[test]
    fn a_pin_the_symbol_lacks_is_called_absent() {
        let a = side("A: R1.1 C1.1 U1.9", "U1.1");
        let b = side("A: R1.1 C1.1", "U1.1");
        let r = compare(&a, &b, Options::default());
        assert!(
            matches!(&r.differences[..], [Difference::NetSplit { fragments, .. }]
            if fragments[1].place == Place::Absent)
        );
        assert!(r
            .warnings
            .iter()
            .any(|w| w.text.ends_with("U1 lacks pins") && w.pins == ["9"]));
    }

    const SUBJECT: Subject = Subject {
        design: "B",
        path: "b.kicad_sch",
        format: "kicad",
    };

    #[test]
    fn a_marked_connected_pin_is_warned_about_alone() {
        let a = side("GND: R1.1 R2.1 R3.1", "");
        let b = side("GND: R1.1 R2.1 R3.1", "R1.1");
        let r = compare(&a, &b, Options::default());
        assert!(r.equivalent());
        assert_eq!(r.schematic.no_connects, 1);
        assert_eq!(r.warnings.len(), 1);
        assert!(r.warnings[0].text.contains("also marked no-connect"));
        assert_eq!(r.warnings[0].pins, ["R1.1"]);
    }

    #[test]
    fn the_text_report_shortens_long_pin_lists_and_json_does_not() {
        let refs = |n: usize| -> String { (1..=n).map(|i| format!("R{i}.1 ")).collect() };
        // R30 leaves a 30-pin net; both lists of 29 pins are shortened.
        let a = side(&format!("GND: {}; X: U1.1", refs(30)), "");
        let b = side(&format!("GND: {} U1.1; X: R30.1", refs(29)), "");
        let r = compare(&a, &b, Options::default());
        let text = r.render_human(&SUBJECT);
        assert_eq!(
            text.matches("R16.1 … and 13 more (--json").count(),
            2,
            "{text}"
        );
        assert!(!text.contains("R17.1"), "{text}");
        assert!(
            text.contains("missing from schematic net `GND`: R30.1\n"),
            "{text}"
        );
        let json = r.render_json(&SUBJECT);
        assert!(json.contains("\"R29\"") && !json.contains('…'), "{json}");
        let exact: Vec<String> = (0..MAX_LISTED).map(|i| i.to_string()).collect();
        assert_eq!(shorten(&exact), exact.join(", "));
    }

    #[test]
    fn a_cut_two_pin_net_tells_its_ends_apart() {
        let a = side("SIG: R1.1 U1.1", "");
        let b = side("SIG: R1.1; Net-(U1.1): U1.1", "");
        let text = compare(&a, &b, Options::default()).render_human(&SUBJECT);
        assert!(
            text.contains("    alone on schematic net `SIG`: R1.1\n"),
            "{text}"
        );
        assert!(
            text.contains("    unconnected in the schematic: U1.1\n"),
            "{text}"
        );
    }

    #[test]
    fn json_is_well_formed_and_escaped() {
        let a = side("A\"\\: R1.1 C1.1 U1.1; B: R2.1 U1.2", "");
        let b = side("P: R1.1 C1.1; Q: U1.1 U1.2; R: X9.1", "");
        let subject = Subject {
            design: "B",
            path: "a \"b\".kicad_sch",
            format: "kicad",
        };
        let r = compare(&a, &b, Options::default());
        let text = r.render_json(&subject);
        let v: serde_json::Value = serde_json::from_str(&text).expect(&text);
        assert_eq!(v["equivalent"], false);
        assert_eq!(v["schematic"]["path"], "a \"b\".kicad_sch");
        let total: u64 = KINDS.iter().map(|k| v["counts"][k].as_u64().unwrap()).sum();
        assert_eq!(total as usize, v["differences"].as_array().unwrap().len());
        assert_eq!(v["differences"][2]["design_net"], "A\"\\");
        assert_eq!(
            text,
            compare(&a, &b, Options::default()).render_json(&subject)
        );
    }
}
