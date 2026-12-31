//! Native KiCad schematics (`.kicad_sch`, KiCad 6 to 10), without KiCad.
//!
//! The connection rules below were established against `kicad-cli sch export
//! netlist` 10.0.9 and are held to it by tests/schematic_kicad.rs. Several are
//! narrower than a drawing suggests; docs/schematic_equiv.md lists them.

use super::sexpr::{self, Node};
use super::{Component, Net, PinRef, RefDes, SchematicError, SchematicFormat, SchematicNetlist};
use std::collections::{BTreeMap, BTreeSet};
use std::path::Path;

/// The last KiCad 6 and KiCad 10 schematic file versions.
const MIN_VERSION: u64 = 20211123;
const MAX_VERSION: u64 = 20260306;
/// The last KiCad 9 version. Later files mark alternate body styles explicitly.
const KICAD_9_VERSION: u64 = 20250114;

pub struct KicadSch;

impl SchematicFormat for KicadSch {
    fn id(&self) -> &'static str {
        "kicad"
    }

    fn description(&self) -> &'static str {
        "KiCad schematic, KiCad 6 to 10, single sheet"
    }

    fn extensions(&self) -> &'static [&'static str] {
        &["kicad_sch"]
    }

    fn read(&self, path: &Path) -> Result<SchematicNetlist, SchematicError> {
        parse(&super::read_text(path)?)
    }
}

/// Reject references KiCad has not numbered yet: every `R?` would collapse
/// into one component.
pub(super) fn check_annotated(refdes: &str) -> Result<(), String> {
    if refdes.is_empty() || refdes.ends_with('?') {
        return Err(format!(
            "symbol reference `{refdes}` is not annotated; give every symbol the designator the design uses"
        ));
    }
    Ok(())
}

// ---- geometry -------------------------------------------------------------

/// A sheet position in KiCad's internal unit, 100 nm, y down.
#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord)]
struct Point {
    x: i64,
    y: i64,
}

impl std::fmt::Display for Point {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        write!(
            f,
            "({}, {})",
            self.x as f64 / 10_000.0,
            self.y as f64 / 10_000.0
        )
    }
}

#[derive(Debug, Clone, Copy)]
struct Segment {
    a: Point,
    b: Point,
}

impl Segment {
    /// Exactly on the segment, ends included.
    fn contains(&self, p: Point) -> bool {
        let (dx, dy) = (self.b.x - self.a.x, self.b.y - self.a.y);
        let (px, py) = (p.x - self.a.x, p.y - self.a.y);
        i128::from(dx) * i128::from(py) == i128::from(dy) * i128::from(px)
            && p.x >= self.a.x.min(self.b.x)
            && p.x <= self.a.x.max(self.b.x)
            && p.y >= self.a.y.min(self.b.y)
            && p.y <= self.a.y.max(self.b.y)
    }

    /// Within KiCad's label hit tolerance: a squared distance of at most 3
    /// square units, enough to absorb a rounded point on a sloped wire.
    fn touches(&self, p: Point) -> bool {
        const LIMIT: i128 = 3;
        let v = |from: Point, to: Point| (i128::from(to.x - from.x), i128::from(to.y - from.y));
        let square = |(x, y): (i128, i128)| x * x + y * y;
        let (d, r) = (v(self.a, self.b), v(self.a, p));
        let length = square(d);
        let along = d.0 * r.0 + d.1 * r.1;
        if along <= 0 {
            square(r) <= LIMIT
        } else if along >= length {
            square(v(self.b, p)) <= LIMIT
        } else {
            let cross = d.0 * r.1 - d.1 * r.0;
            cross * cross <= LIMIT * length
        }
    }

    fn has_end(&self, p: Point) -> bool {
        self.a == p || self.b == p
    }
}

/// A millimetre coordinate in internal units, rounded the way KiCad rounds.
fn coordinate(node: &Node, index: usize) -> Result<i64, SchematicError> {
    let text = node.arg(index).unwrap_or("");
    match text.parse::<f64>() {
        // KiCad sheets are at most a few metres; the bound keeps products of
        // coordinates far inside i128.
        Ok(mm) if mm.abs() <= 1.0e6 => Ok((mm * 10_000.0).round() as i64),
        _ => Err(node.error(format!("`{text}` is not a valid coordinate"))),
    }
}

fn position(node: &Node) -> Result<Point, SchematicError> {
    let at = node
        .child("at")
        .ok_or_else(|| node.error(format!("`({} …)` has no `(at …)`", node.head())))?;
    Ok(Point {
        x: coordinate(at, 0)?,
        y: coordinate(at, 1)?,
    })
}

/// A symbol placement: library point (y up) to sheet point (y down).
/// Rotation is counter-clockwise on screen and applies before the mirror.
#[derive(Debug, Clone, Copy)]
struct Placement {
    at: Point,
    quarter_turns: u8,
    mirror_x: bool,
    mirror_y: bool,
}

impl Placement {
    fn apply(&self, p: Point) -> Point {
        let mut q = Point { x: p.x, y: -p.y };
        for _ in 0..self.quarter_turns {
            q = Point { x: q.y, y: -q.x };
        }
        if self.mirror_x {
            q.y = -q.y;
        }
        if self.mirror_y {
            q.x = -q.x;
        }
        Point {
            x: self.at.x + q.x,
            y: self.at.y + q.y,
        }
    }
}

// ---- library symbols ------------------------------------------------------

#[derive(Debug)]
struct LibPin {
    /// 0 means every unit / every body style.
    unit: u32,
    style: u32,
    at: Point,
    number: String,
    name: String,
    kind: String,
    hidden: bool,
    /// Alternate name → (name, electrical type).
    alternates: BTreeMap<String, String>,
}

#[derive(Debug)]
struct LibSymbol {
    power: bool,
    body_styles: bool,
    duplicates_are_jumpers: bool,
    jumper_groups: Vec<BTreeSet<String>>,
    pins: Vec<LibPin>,
}

/// `(flag yes)`, `(flag)` and a bare `flag` all mean true.
fn flag(node: &Node, name: &str) -> bool {
    node.items().iter().skip(1).any(|n| n.atom() == Some(name))
        || node.child(name).is_some_and(|n| n.arg(0) != Some("no"))
}

fn lib_symbol(node: &Node) -> Result<LibSymbol, SchematicError> {
    if node.child("extends").is_some() {
        return Err(node.error(
            "a symbol in `(lib_symbols …)` uses `extends`; KiCad embeds complete symbols in a schematic, so save the file from KiCad or copy the parent's pins",
        ));
    }
    let mut pins = Vec::new();
    for body in node.children("symbol") {
        // Named `<symbol>_<unit>_<body style>`.
        let name = body.arg(0).unwrap_or("");
        let mut parts = name.rsplitn(3, '_');
        let (style, unit) = (parts.next(), parts.next());
        let (Some(Ok(style)), Some(Ok(unit))) =
            (style.map(str::parse::<u32>), unit.map(str::parse::<u32>))
        else {
            return Err(body.error(format!(
                "symbol unit name `{name}` does not end in `_<unit>_<body style>`"
            )));
        };
        for pin in body.children("pin") {
            pins.push(LibPin {
                unit,
                style,
                at: position(pin)?,
                number: pin.need("number")?.to_string(),
                name: pin.text("name").unwrap_or("").to_string(),
                kind: pin.arg(0).unwrap_or("").to_string(),
                hidden: flag(pin, "hide"),
                alternates: pin
                    .children("alternate")
                    .filter_map(|a| Some((a.arg(0)?.to_string(), a.arg(1)?.to_string())))
                    .collect(),
            });
        }
    }
    Ok(LibSymbol {
        power: node.child("power").is_some(),
        body_styles: node.child("body_styles").is_some(),
        duplicates_are_jumpers: node.text("duplicate_pin_numbers_are_jumpers") == Some("yes"),
        jumper_groups: node
            .children("jumper_pin_groups")
            .flat_map(|groups| groups.items().iter().skip(1))
            .map(|group| {
                let numbers = group.items().iter().filter_map(Node::atom);
                numbers.map(str::to_string).collect()
            })
            .collect(),
        pins,
    })
}

/// KiCad 10 stacked pin notation: `[1,3-5]` is pins 1, 3, 4 and 5, and
/// `[A1-A3]` is A1 to A3. Anything else is one literal pin number.
pub(super) fn expand_stacked(number: &str) -> Vec<String> {
    let literal = || vec![number.to_string()];
    let Some(inner) = number.strip_prefix('[').and_then(|n| n.strip_suffix(']')) else {
        return literal();
    };
    let mut out = Vec::new();
    for item in inner.split(',').map(str::trim) {
        if let Some((from, to)) = item.split_once('-') {
            let split = |s: &str| {
                let digits = s.trim_end_matches(|c: char| c.is_ascii_digit()).len();
                let (prefix, n) = s.split_at(digits);
                n.parse::<u32>().ok().map(|n| (prefix.to_string(), n))
            };
            match (split(from.trim()), split(to.trim())) {
                (Some((p1, a)), Some((p2, b))) if p1 == p2 && a <= b && b - a < 10_000 => {
                    out.extend((a..=b).map(|n| format!("{p1}{n}")));
                }
                _ => return literal(),
            }
        } else if item.is_empty() {
            return literal();
        } else {
            out.push(item.to_string());
        }
    }
    out
}

// ---- net names ------------------------------------------------------------

/// Undo KiCad's `{slash}`-style escapes so equal names compare equal.
fn unescape_name(text: &str) -> String {
    const ESCAPES: [(&str, &str); 13] = [
        ("{slash}", "/"),
        ("{backslash}", "\\"),
        ("{space}", " "),
        ("{dblquote}", "\""),
        ("{quote}", "'"),
        ("{lt}", "<"),
        ("{gt}", ">"),
        ("{colon}", ":"),
        ("{bar}", "|"),
        ("{tab}", "\t"),
        ("{return}", "\n"),
        ("{amp}", "&"),
        ("{brace}", "{"),
    ];
    let mut out = String::new();
    let mut rest = text;
    while !rest.is_empty() {
        if let Some((escape, plain)) = ESCAPES.iter().find(|(e, _)| rest.starts_with(e)) {
            out.push_str(plain);
            rest = &rest[escape.len()..];
        } else {
            let c = rest.chars().next().unwrap();
            out.push(c);
            rest = &rest[c.len_utf8()..];
        }
    }
    out
}

/// Accept a net name only if it is plain text: not a bus and not dependent on
/// text variables, neither of which this reader evaluates.
fn net_name(raw: &str, node: &Node) -> Result<String, SchematicError> {
    if raw.contains("${") {
        return Err(node.error(format!(
            "net name `{raw}` uses a text variable; write the resolved name"
        )));
    }
    let name = unescape_name(raw);
    if name.trim().is_empty() {
        return Err(node.error("a label or power symbol has an empty net name"));
    }
    let vector = name.split_once('[').is_some_and(|(_, tail)| {
        tail.split_once(']')
            .is_some_and(|(range, _)| range.contains(".."))
    });
    // `~{…}`, `_{…}` and `^{…}` are text markup; any other brace is a group.
    let group = raw.char_indices().any(|(i, c)| {
        c == '{'
            && raw[i..].contains('}')
            && !raw[..i].ends_with(['~', '_', '^'])
            && unescape_name(&raw[i..]).starts_with('{')
            && !raw[i..].starts_with("{brace}")
    });
    if vector || group {
        return Err(node.error(format!(
            "`{raw}` is a bus label; buses are not supported, so label each member net on its own wire"
        )));
    }
    Ok(name)
}

// ---- connectivity ---------------------------------------------------------

/// Union-find over drawn items.
#[derive(Default)]
struct Groups {
    parent: Vec<usize>,
}

impl Groups {
    fn add(&mut self) -> usize {
        self.parent.push(self.parent.len());
        self.parent.len() - 1
    }

    fn find(&mut self, mut i: usize) -> usize {
        while self.parent[i] != i {
            self.parent[i] = self.parent[self.parent[i]];
            i = self.parent[i];
        }
        i
    }

    fn join(&mut self, a: usize, b: usize) {
        let (a, b) = (self.find(a), self.find(b));
        // The smaller id stays the root, so results never depend on order.
        self.parent[a.max(b)] = a.min(b);
    }
}

/// How strongly an item names its net; only used to pick a name for reports.
#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord)]
enum NameRank {
    Global,
    Power,
    Local,
    Hierarchical,
}

struct PlacedPin {
    /// Empty for power symbols and symbols excluded from the board.
    pins: Vec<PinRef>,
    at: Point,
    item: usize,
    label: String,
}

#[derive(Default)]
struct Sheet {
    groups: Groups,
    wires: Vec<(Segment, usize)>,
    junctions: Vec<(Point, usize)>,
    labels: Vec<(Point, usize, String)>,
    markers: Vec<(Point, usize)>,
    pins: Vec<PlacedPin>,
    names: Vec<(String, NameRank, usize)>,
    components: BTreeMap<RefDes, Component>,
    /// Pins that never connect: electrical type `no_connect`.
    isolated: BTreeMap<Point, BTreeSet<PinRef>>,
    /// Markers with no pin on their own wire; their net's name may lead to one.
    pinless_markers: Vec<usize>,
    /// Wire ends that touch nothing, each with its wire.
    loose_ends: BTreeMap<Point, usize>,
    warnings: Vec<String>,
}

pub fn parse(text: &str) -> Result<SchematicNetlist, SchematicError> {
    let root = sexpr::parse(text)?;
    if root.head() != "kicad_sch" {
        return Err(root.error("not a KiCad schematic: expected `(kicad_sch …)`"));
    }
    let version = root.need("version")?;
    let version: u64 = version
        .parse()
        .map_err(|_| root.error(format!("invalid file version `{version}`")))?;
    if version < MIN_VERSION {
        return Err(root.error(format!(
            "file version {version} predates KiCad 6; open and save it in KiCad 6 or later"
        )));
    }
    if version > MAX_VERSION {
        return Err(root.error(format!(
            "file version {version} is newer than KiCad 10 ({MAX_VERSION}), the latest this reader has been verified against"
        )));
    }

    let mut library = BTreeMap::new();
    for symbol in root
        .children("lib_symbols")
        .flat_map(|l| l.children("symbol"))
    {
        library.insert(symbol.arg(0).unwrap_or(""), lib_symbol(symbol)?);
    }

    let mut sheet = Sheet::default();
    let mut symbols = Symbols {
        root: &root,
        version,
        library,
        placed: BTreeMap::new(),
    };
    let mut skipped: BTreeSet<&str> = BTreeSet::new();
    for node in root.items().iter().skip(1) {
        match node.head() {
            "symbol" => symbols.place(node, &mut sheet)?,
            "wire" => {
                let points: Vec<&Node> = node
                    .children("pts")
                    .flat_map(|pts| pts.children("xy"))
                    .collect();
                let [a, b] = points[..] else {
                    return Err(node.error("a wire must have exactly two points"));
                };
                let point = |n: &Node| -> Result<Point, SchematicError> {
                    Ok(Point {
                        x: coordinate(n, 0)?,
                        y: coordinate(n, 1)?,
                    })
                };
                let segment = Segment {
                    a: point(a)?,
                    b: point(b)?,
                };
                let item = sheet.groups.add();
                sheet.wires.push((segment, item));
            }
            "junction" => {
                let item = sheet.groups.add();
                sheet.junctions.push((position(node)?, item));
            }
            "no_connect" => {
                let item = sheet.groups.add();
                sheet.markers.push((position(node)?, item));
            }
            kind @ ("label" | "global_label" | "hierarchical_label") => {
                let name = net_name(node.arg(0).unwrap_or(""), node)?;
                let rank = match kind {
                    "global_label" => NameRank::Global,
                    "label" => NameRank::Local,
                    _ => NameRank::Hierarchical,
                };
                let item = sheet.groups.add();
                sheet.labels.push((position(node)?, item, name.clone()));
                sheet.names.push((name, rank, item));
            }
            "sheet" => {
                return Err(node.error(
                    "hierarchical sheets are not supported; draw the design on one sheet, or compare the netlist KiCad exports (`kicad-cli sch export netlist`, then `--format kicad-net`)",
                ));
            }
            "bus" | "bus_entry" => {
                return Err(node.error(
                    "buses are not supported; draw each net as its own wire or label, or compare the netlist KiCad exports (`kicad-cli sch export netlist`, then `--format kicad-net`)",
                ));
            }
            // Metadata, graphics and rule markers: no connectivity.
            "version" | "generator" | "generator_version" | "uuid" | "paper" | "page"
            | "title_block" | "lib_symbols" | "text" | "text_box" | "table" | "polyline"
            | "rectangle" | "circle" | "arc" | "bezier" | "image" | "group" | "rule_area"
            | "netclass_flag" | "directive_label" | "bus_alias" | "sheet_instances"
            | "symbol_instances" | "embedded_fonts" | "embedded_files" => {}
            other => {
                skipped.insert(other);
            }
        }
    }
    for kind in skipped {
        sheet
            .warnings
            .push(format!("ignored unknown schematic element `{kind}`"));
    }
    sheet.connect()
}

// ---- placed symbols -------------------------------------------------------

struct Symbols<'a> {
    root: &'a Node,
    version: u64,
    library: BTreeMap<&'a str, LibSymbol>,
    /// Reference → units already placed, with the library symbol they use.
    placed: BTreeMap<String, (String, BTreeSet<u32>)>,
}

impl Symbols<'_> {
    /// The annotated `(reference, unit)` of a placed symbol. The instance data
    /// for this sheet wins over the `Reference` property, as in KiCad.
    fn annotation(&self, node: &Node, property: &str) -> Result<(String, u32), SchematicError> {
        let number = |n: Option<&str>| n.and_then(|u| u.parse::<u32>().ok());
        let unit = number(node.text("unit")).unwrap_or(1);
        let root_path = format!("/{}", self.root.text("uuid").unwrap_or(""));
        let inline: Vec<&Node> = node
            .children("instances")
            .flat_map(|i| i.children("project"))
            .flat_map(|p| p.children("path"))
            .collect();
        // KiCad 6 keeps all instances in one table, keyed by symbol uuid.
        let symbol_path = format!("/{}", node.text("uuid").unwrap_or(""));
        let table: Vec<&Node> = self
            .root
            .children("symbol_instances")
            .flat_map(|i| i.children("path"))
            .filter(|p| p.arg(0) == Some(&symbol_path))
            .collect();
        let here: Vec<&Node> = inline
            .iter()
            .copied()
            .filter(|p| p.arg(0) == Some(&root_path))
            .collect();
        let candidates = [here, table, inline]
            .into_iter()
            .find(|c| !c.is_empty())
            .unwrap_or_default();
        let choices: BTreeSet<(&str, u32)> = candidates
            .iter()
            .filter_map(|p| Some((p.text("reference")?, number(p.text("unit")).unwrap_or(unit))))
            .collect();
        // Pseudo-symbol references (`#PWR01`) are never compared, so it does
        // not matter which one applies.
        let pseudo = choices
            .iter()
            .all(|(r, u)| r.starts_with('#') && *u == unit);
        match choices.len() {
            0 => Ok((property.to_string(), unit)),
            n if n == 1 || pseudo => {
                let (refdes, unit) = choices.first().unwrap();
                Ok((refdes.to_string(), *unit))
            }
            _ => Err(node.error(format!(
                "this symbol has several instance references ({}) and none is certain to belong to this sheet; save the file from its own KiCad project",
                choices.iter().map(|c| c.0).collect::<Vec<_>>().join(", ")
            ))),
        }
    }

    fn place(&mut self, node: &Node, sheet: &mut Sheet) -> Result<(), SchematicError> {
        let property = |name: &str| {
            node.children("property")
                .find(|p| p.arg(0) == Some(name))
                .and_then(|p| p.arg(1))
                .unwrap_or("")
        };
        let (refdes, unit) = self.annotation(node, property("Reference"))?;
        let lib_id = node.need("lib_id")?;
        let lib_name = node.text("lib_name").unwrap_or(lib_id);
        let symbol = self.library.get(lib_name).ok_or_else(|| {
            node.error(format!(
                "symbol `{refdes}` uses `{lib_name}`, which is not in `(lib_symbols …)`"
            ))
        })?;

        let at = node.child("at");
        let quarter_turns = match at.and_then(|a| a.arg(2)).unwrap_or("0") {
            "0" => 0,
            "90" => 1,
            "180" => 2,
            "270" => 3,
            other => {
                return Err(node.error(format!(
                    "symbol `{refdes}` is rotated by `{other}`; KiCad allows 0, 90, 180 and 270"
                )))
            }
        };
        let (mut mirror_x, mut mirror_y) = (false, false);
        for axis in node
            .children("mirror")
            .flat_map(|m| m.items().iter().skip(1))
        {
            match axis.atom() {
                Some("x") => mirror_x = true,
                Some("y") => mirror_y = true,
                _ => return Err(node.error(format!("symbol `{refdes}` has an invalid mirror"))),
            }
        }
        let placement = Placement {
            at: position(node)?,
            quarter_turns,
            mirror_x,
            mirror_y,
        };

        let style = node
            .text("body_style")
            .or_else(|| node.text("convert"))
            .and_then(|s| s.parse::<u32>().ok())
            .unwrap_or(1);
        if style > 1 && !symbol.body_styles && self.version > KICAD_9_VERSION {
            return Err(node.error(format!(
                "symbol `{refdes}` selects body style {style}, but `{lib_name}` declares no `(body_styles …)`"
            )));
        }

        let is_component = !refdes.starts_with('#') && node.text("on_board") != Some("no");
        if is_component {
            check_annotated(&refdes).map_err(|e| node.error(e))?;
            let (first_lib, units) = self
                .placed
                .entry(refdes.clone())
                .or_insert_with(|| (lib_name.to_string(), BTreeSet::new()));
            if first_lib != lib_name || !units.insert(unit) {
                return Err(node.error(format!(
                    "reference `{refdes}` (unit {unit}) is used by more than one symbol; every component needs its own designator"
                )));
            }
        }

        let mut placed: Vec<(usize, &LibPin)> = Vec::new();
        let mut numbers = BTreeSet::new();
        for pin in &symbol.pins {
            if !(pin.unit == 0 || pin.unit == unit) || !(pin.style == 0 || pin.style == style) {
                continue;
            }
            let expanded = expand_stacked(&pin.number);
            numbers.extend(expanded.iter().cloned());
            let pins: Vec<PinRef> = if is_component {
                expanded.iter().map(|n| PinRef::new(&refdes, n)).collect()
            } else {
                Vec::new()
            };
            let alternate = node
                .children("pin")
                .find(|p| p.arg(0) == Some(&pin.number))
                .and_then(|p| p.text("alternate"))
                .and_then(|a| pin.alternates.get_key_value(a));
            let (name, kind) = alternate.unwrap_or((&pin.name, &pin.kind));
            let item = sheet.groups.add();
            if kind == "no_connect" {
                let at = placement.apply(pin.at);
                sheet.isolated.entry(at).or_default().extend(pins);
                continue;
            }
            if kind == "power_in" {
                // A power symbol names its net by Value, and a hidden power
                // pin of an ordinary symbol names its net by pin name.
                let net = if symbol.power {
                    Some(property("Value"))
                } else if pin.hidden {
                    Some(name.as_str())
                } else {
                    None
                };
                if let Some(net) = net {
                    let net = net_name(net, node)?;
                    sheet.names.push((net, NameRank::Power, item));
                }
            }
            sheet.pins.push(PlacedPin {
                pins,
                at: placement.apply(pin.at),
                item,
                label: format!("pin {refdes}.{}", pin.number),
            });
            placed.push((item, pin));
        }
        for (i, (a, pin_a)) in placed.iter().enumerate() {
            for (b, pin_b) in &placed[i + 1..] {
                let same_number = symbol.duplicates_are_jumpers && pin_a.number == pin_b.number;
                let same_group = symbol
                    .jumper_groups
                    .iter()
                    .any(|g| g.contains(&pin_a.number) && g.contains(&pin_b.number));
                if same_number || same_group {
                    sheet.groups.join(*a, *b);
                }
            }
        }

        if is_component {
            let value = property("Value").to_string();
            let attributes = node
                .children("property")
                .filter_map(|p| Some((p.arg(0)?, p.arg(1)?)))
                .filter(|(name, value)| {
                    !matches!(*name, "Reference" | "Value") && !value.is_empty() && *value != "~"
                })
                .map(|(name, value)| (name.to_string(), value.to_string()))
                .collect();
            let key = RefDes(refdes.clone());
            match sheet.components.get_mut(&key) {
                Some(component) => {
                    if component.value != value {
                        sheet.warnings.push(format!(
                            "units of `{refdes}` have different values, `{}` and `{value}`; the first is compared",
                            component.value
                        ));
                    }
                    component.pins.extend(numbers);
                }
                None => {
                    let component = Component {
                        value,
                        mpn_as_value: None,
                        attributes,
                        pins: numbers,
                    };
                    sheet.components.insert(key, component);
                }
            }
        }
        Ok(())
    }
}

impl Sheet {
    fn connect(mut self) -> Result<SchematicNetlist, SchematicError> {
        // Items meeting at exactly the same point connect. Only the two ends
        // of a wire count; its interior is handled below.
        let mut at: BTreeMap<Point, Vec<usize>> = BTreeMap::new();
        for (segment, item) in &self.wires {
            at.entry(segment.a).or_default().push(*item);
            at.entry(segment.b).or_default().push(*item);
        }
        let singles = self
            .junctions
            .iter()
            .chain(&self.markers)
            .copied()
            .chain(self.labels.iter().map(|(p, item, _)| (*p, *item)))
            .chain(self.pins.iter().map(|p| (p.at, p.item)));
        for (point, item) in singles {
            at.entry(point).or_default().push(item);
        }
        for items in at.values() {
            for item in &items[1..] {
                self.groups.join(items[0], *item);
            }
        }

        // A junction connects every wire that passes through it.
        for (point, item) in &self.junctions {
            for (segment, wire) in &self.wires {
                if segment.contains(*point) {
                    self.groups.join(*item, *wire);
                }
            }
        }

        // A label connects to the wires under it. The exception is KiCad's: a
        // lone wire passing under a label that already sits on a pin or a
        // no-connect marker stays separate.
        let occupied: BTreeSet<Point> = self
            .pins
            .iter()
            .map(|p| p.at)
            .chain(self.markers.iter().map(|m| m.0))
            .collect();
        for (point, item, _) in &self.labels {
            let under: Vec<usize> = self
                .wires
                .iter()
                .filter(|(segment, _)| segment.touches(*point))
                .map(|(_, wire)| *wire)
                .collect();
            if under.len() >= 2 || !occupied.contains(point) {
                for wire in under {
                    self.groups.join(*item, wire);
                }
            }
        }

        self.find_loose_ends(&at);
        self.warn_unconnected_touches();
        // Before names join: a marker is about what is drawn at its position.
        let no_connects = self.marked_pins();

        // Equal names are one net, whatever kind of item carries them.
        let mut first: BTreeMap<&str, usize> = BTreeMap::new();
        for (name, _, item) in &self.names {
            let other = *first.entry(name).or_insert(*item);
            self.groups.join(other, *item);
        }
        self.finish(no_connects)
    }

    /// The pins that carry a no-connect marker: those exactly under it, else
    /// the one pin at the other end of the wire it closes off. A marker on a
    /// wire between several pins belongs to none of them.
    fn marked_pins(&mut self) -> BTreeSet<PinRef> {
        let mut marked = BTreeSet::new();
        for (point, item) in self.markers.clone() {
            if let Some(pins) = self.isolated.get(&point) {
                marked.extend(pins.iter().cloned());
            }
            let under: BTreeSet<&PinRef> = self
                .pins
                .iter()
                .filter(|p| p.at == point)
                .flat_map(|p| &p.pins)
                .collect();
            if !under.is_empty() {
                marked.extend(under.into_iter().cloned());
                continue;
            }
            let group = self.groups.find(item);
            let mut wired: Vec<&PlacedPin> = Vec::new();
            for pin in self.pins.iter().filter(|p| !p.pins.is_empty()) {
                if self.groups.find(pin.item) == group {
                    wired.push(pin);
                }
            }
            match wired[..] {
                [] => self.pinless_markers.push(item),
                [only] => marked.extend(only.pins.iter().cloned()),
                _ => self.warnings.push(format!(
                    "the no-connect marker at {point} is on a wire that connects pins"
                )),
            }
        }
        marked
    }

    /// Wire ends with no pin, label, marker, junction or other wire. A stub
    /// that has both its pin and its name is left alone: its end is only
    /// drawing style, and nothing came loose.
    fn find_loose_ends(&mut self, at: &BTreeMap<Point, Vec<usize>>) {
        let mut groups_of = |items: Vec<usize>| -> BTreeSet<usize> {
            items.into_iter().map(|i| self.groups.find(i)).collect()
        };
        let pins = self.pins.iter().filter(|p| !p.pins.is_empty());
        let with_pin = groups_of(pins.map(|p| p.item).collect());
        let with_name = groups_of(self.names.iter().map(|n| n.2).collect());
        for (segment, wire) in &self.wires {
            let group = self.groups.find(*wire);
            if with_pin.contains(&group) && with_name.contains(&group) {
                continue;
            }
            for end in [segment.a, segment.b] {
                let touched = at[&end].iter().any(|item| item != wire)
                    || self.isolated.contains_key(&end)
                    || self.wires.iter().any(|(s, w)| w != wire && s.contains(end))
                    || self
                        .labels
                        .iter()
                        .any(|(p, _, _)| Segment { a: end, b: end }.touches(*p));
                if !touched {
                    self.loose_ends.insert(end, *wire);
                }
            }
        }
    }

    /// Point out drawings that look connected but are not in KiCad.
    fn warn_unconnected_touches(&mut self) {
        let mut found: BTreeSet<(Point, String)> = BTreeSet::new();
        let ends = self
            .wires
            .iter()
            .flat_map(|(s, item)| [(s.a, *item), (s.b, *item)])
            .map(|(p, item)| (p, item, "a wire end".to_string()));
        let pins = self.pins.iter().map(|p| (p.at, p.item, p.label.clone()));
        for (point, item, what) in ends.chain(pins).collect::<Vec<_>>() {
            for (segment, wire) in &self.wires {
                if segment.contains(point)
                    && !segment.has_end(point)
                    && self.groups.find(item) != self.groups.find(*wire)
                {
                    found.insert((point, what.clone()));
                }
            }
        }
        for (point, what) in found {
            self.warnings.push(format!(
                "{what} at {point} lies on the middle of a wire but KiCad does not connect them; end the wire there or add a junction"
            ));
        }
        let touched: BTreeSet<usize> = self
            .wires
            .iter()
            .map(|w| w.1)
            .chain(self.pins.iter().map(|p| p.item))
            .collect::<Vec<_>>()
            .into_iter()
            .map(|item| self.groups.find(item))
            .collect();
        for (point, item, name) in &self.labels {
            if !touched.contains(&self.groups.find(*item)) {
                self.warnings
                    .push(format!("label `{name}` at {point} touches no wire or pin"));
            }
        }
    }

    fn finish(
        mut self,
        mut no_connects: BTreeSet<PinRef>,
    ) -> Result<SchematicNetlist, SchematicError> {
        let mut pins: BTreeMap<usize, BTreeSet<PinRef>> = BTreeMap::new();
        for placed in &self.pins {
            let group = self.groups.find(placed.item);
            pins.entry(group)
                .or_default()
                .extend(placed.pins.iter().cloned());
        }
        let mut names: BTreeMap<usize, (NameRank, &str)> = BTreeMap::new();
        for (name, rank, item) in &self.names {
            let group = self.groups.find(*item);
            let candidate = (*rank, name.as_str());
            let best = names.entry(group).or_insert(candidate);
            *best = (*best).min(candidate);
        }
        let net_name = |group: usize| match (names.get(&group), pins.get(&group)) {
            (Some((_, name)), _) => Some(name.to_string()),
            (None, Some(pins)) => pins.first().map(|smallest| format!("Net-({smallest})")),
            (None, None) => None,
        };
        for item in &self.pinless_markers {
            match pins.get(&self.groups.find(*item)) {
                Some(net) if net.len() == 1 => no_connects.extend(net.iter().cloned()),
                _ => {}
            }
        }
        for (point, wire) in &self.loose_ends {
            let net = net_name(self.groups.find(*wire))
                .map_or(String::new(), |net| format!("; its wire is on net `{net}`"));
            self.warnings
                .push(format!("a wire end at {point} touches nothing{net}"));
        }
        let mut nets: Vec<Net> = Vec::new();
        for (group, pins) in &pins {
            if pins.is_empty() {
                continue; // only power symbols
            }
            let name = net_name(*group).unwrap_or_default();
            nets.push(Net {
                name,
                pins: pins.clone(),
            });
        }
        let unconnectable: BTreeSet<PinRef> = self.isolated.into_values().flatten().collect();
        nets.extend(unconnectable.iter().map(|pin| Net {
            name: format!("Net-({pin})"),
            pins: BTreeSet::from([pin.clone()]),
        }));
        let mut netlist =
            SchematicNetlist::assemble(self.components, nets, no_connects, self.warnings)?;
        netlist.unconnectable = unconnectable;
        Ok(netlist)
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    const LIBRARY: &str = r##"
(symbol "T" (symbol "T_1_1" (pin passive line (at 0 0 0) (name "t") (number "1"))))
(symbol "R" (symbol "R_1_1"
    (pin passive line (at 0 2 270) (name "~") (number "1"))
    (pin passive line (at 1 -2 90) (name "~") (number "2"))))
(symbol "PWR" (power) (symbol "PWR_1_1" (pin power_in line (at 0 0 0) (name "x") (number "1"))))
(symbol "IC" (symbol "IC_0_0" (pin power_in line (at 0 5 0) (name "VDD") (number "9")))
    (symbol "IC_1_1" (pin input line (at 0 0 0) (name "a") (number "1")))
    (symbol "IC_2_1" (pin input line (at 0 0 0) (name "b") (number "2"))))"##;

    fn sheet(body: &str) -> String {
        format!(
            "(kicad_sch (version 20260306) (uuid \"root\") (paper \"A4\") (lib_symbols {LIBRARY})\n{body})"
        )
    }

    fn symbol(lib: &str, refdes: &str, at: &str, more: &str) -> String {
        format!(
            "(symbol (lib_id \"{lib}\") (at {at}) {more} (property \"Reference\" \"{refdes}\") (property \"Value\" \"{lib}\"))\n"
        )
    }

    /// `T` symbols (one pin each) named in order A1, A2, … at the points.
    fn points(at: &[&str]) -> String {
        at.iter()
            .enumerate()
            .map(|(i, p)| symbol("T", &format!("A{}", i + 1), &format!("{p} 0"), ""))
            .collect()
    }

    /// The connections, as `A1.1, A2.1 | …`.
    fn nets(body: &str) -> String {
        let m = parse(&sheet(body)).unwrap();
        m.nets
            .iter()
            .filter(|n| n.is_connection())
            .map(|n| super::super::join_pins(&n.pins))
            .collect::<Vec<_>>()
            .join(" | ")
    }

    fn error(body: &str) -> String {
        parse(&sheet(body)).unwrap_err().to_string()
    }

    const ACROSS: &str = "(wire (pts (xy 0 0) (xy 10 0)))";
    const DOWN: &str = "(wire (pts (xy 5 -5) (xy 5 5)))";

    #[test]
    fn wires_connect_at_their_ends_and_at_junctions() {
        let cross = points(&["0 0", "10 0", "5 -5", "5 5"]);
        assert_eq!(
            nets(&format!("{cross}{ACROSS}{DOWN}")),
            "A1.1, A2.1 | A3.1, A4.1"
        );
        assert_eq!(
            nets(&format!("{cross}{ACROSS}{DOWN}(junction (at 5 0))")),
            "A1.1, A2.1, A3.1, A4.1"
        );
        let split = "(wire (pts (xy 0 0) (xy 5 0)))(wire (pts (xy 5 0) (xy 10 0)))";
        let three = points(&["0 0", "10 0", "5 0"]);
        assert_eq!(nets(&format!("{three}{split}")), "A1.1, A2.1, A3.1");
    }

    /// KiCad leaves this pin open, so we do too, but say so.
    #[test]
    fn a_pin_on_the_middle_of_a_wire_is_open_and_warned_about() {
        let body = format!("{}{ACROSS}", points(&["0 0", "10 0", "5 0"]));
        assert_eq!(nets(&body), "A1.1, A2.1");
        let warnings = parse(&sheet(&body)).unwrap().warnings;
        assert_eq!(warnings.len(), 1, "{warnings:?}");
        assert!(warnings[0].starts_with("pin A3.1 at (5, 0) lies on the middle of a wire"));
        assert_eq!(
            nets(&format!("{body}(junction (at 5 0))")),
            "A1.1, A2.1, A3.1"
        );
    }

    #[test]
    fn labels_and_power_symbols_join_by_name() {
        let two = points(&["0 0", "20 0"]);
        for a in ["label", "global_label", "hierarchical_label"] {
            let body = format!("{two}({a} \"N\" (at 0 0 0))(label \"N\" (at 20 0 0))");
            assert_eq!(nets(&body), "A1.1, A2.1", "{a}");
        }
        let other = format!("{two}(label \"N\" (at 0 0 0))(label \"n\" (at 20 0 0))");
        assert_eq!(nets(&other), "");
        let power = symbol("PWR", "#PWR1", "0 0 0", "") + &symbol("PWR", "#PWR2", "20 0 0", "");
        let m = parse(&sheet(&format!("{two}{power}"))).unwrap();
        assert_eq!(m.components.len(), 2, "power symbols are not components");
        assert_eq!(m.nets[0].name, "PWR");
        assert_eq!(m.nets[0].pins.len(), 2);
        // On the middle of a wire a label does connect.
        let mid = format!(
            "{}{ACROSS}(label \"M\" (at 5 0 0))(label \"M\" (at 20 0 0))",
            points(&["0 0", "20 0"])
        );
        assert_eq!(nets(&mid), "A1.1, A2.1");
    }

    #[test]
    fn rotation_and_mirror_place_pins() {
        // Library pin 2 is at (1, -2), y up.
        for (turn, mirror, at) in [
            (0, "", "1 2"),
            (90, "", "2 -1"),
            (180, "", "-1 -2"),
            (270, "", "-2 1"),
            (0, "(mirror x)", "1 -2"),
            (0, "(mirror y)", "-1 2"),
            (90, "(mirror x)", "2 1"),
            (90, "(mirror y)", "-2 -1"),
        ] {
            let body = symbol("R", "R1", &format!("0 0 {turn}"), mirror) + &points(&[at]);
            assert_eq!(nets(&body), "A1.1, R1.2", "{turn} {mirror}");
        }
    }

    #[test]
    fn units_share_a_reference() {
        let unit = |refdes: &str, n: u32, x: u32| {
            symbol("IC", refdes, &format!("{x} 0 0"), &format!("(unit {n})"))
        };
        let both = unit("U1", 1, 0) + &unit("U1", 2, 20);
        let m = parse(&sheet(&both)).unwrap();
        assert_eq!(m.components.len(), 1);
        let pins: Vec<&String> = m.components[&RefDes("U1".into())].pins.iter().collect();
        assert_eq!(pins, ["1", "2", "9"]);
        // The shared pin 9, drawn on both units, may not join two nets.
        let split = points(&["0 -5", "20 -5"]);
        assert!(error(&format!("{both}{split}")).contains("U1.9 is drawn more than once"));
        assert!(error(&(unit("U1", 1, 0) + &unit("U1", 1, 20))).contains("`U1` (unit 1)"));
    }

    #[test]
    fn no_connect_marks_the_pins_it_touches() {
        let m = parse(&sheet(&format!(
            "{}(no_connect (at 0 0))",
            points(&["0 0", "9 9"])
        )))
        .unwrap();
        assert_eq!(super::super::join_pins(&m.no_connects), "A1.1");
    }

    /// The pin's electrical type is not a marker, but such a pin can carry one.
    #[test]
    fn a_no_connect_pin_type_is_not_a_marker() {
        let pin = "(pin no_connect line (at 0 0 0) (name \"n\") (number \"1\"))";
        let library = format!("(lib_symbols (symbol \"N\" (symbol \"N_1_1\" {pin}))");
        let two = symbol("N", "U1", "0 0 0", "") + &symbol("N", "U2", "9 9 0", "");
        let text = sheet(&format!("{two}(no_connect (at 9 9))"));
        let m = parse(&text.replace("(lib_symbols", &library)).unwrap();
        assert_eq!(super::super::join_pins(&m.unconnectable), "U1.1, U2.1");
        assert_eq!(super::super::join_pins(&m.no_connects), "U2.1");
    }

    /// Marked pins and warnings of a drawing.
    fn marks(body: &str) -> (String, Vec<String>) {
        let m = parse(&sheet(body)).unwrap();
        (super::super::join_pins(&m.no_connects), m.warnings)
    }

    /// A marker is about its own position, never about the rest of the net.
    #[test]
    fn a_marker_on_a_connected_pin_marks_only_that_pin() {
        let three = points(&["0 0", "10 0", "20 0"]);
        let named: String = ["0 0", "10 0", "20 0"]
            .iter()
            .map(|at| format!("(label \"GND\" (at {at} 0))"))
            .collect();
        let (marked, warnings) = marks(&format!("{three}{named}(no_connect (at 0 0))"));
        assert_eq!((marked.as_str(), warnings.len()), ("A1.1", 0));
        // The same when the net is joined by a wire.
        let (marked, _) = marks(&format!("{three}{ACROSS}(no_connect (at 10 0))"));
        assert_eq!(marked, "A2.1");
    }

    #[test]
    fn a_marker_on_a_wire_marks_its_only_pin_or_none() {
        // A stub closed off by a marker, also when its label joins other pins.
        let stub = format!("{ACROSS}(no_connect (at 10 0))(label \"N\" (at 0 0 0))");
        let far = "(label \"N\" (at 20 0 0))";
        let body = format!("{}{stub}{far}", points(&["0 0", "20 0"]));
        assert_eq!(marks(&body), ("A1.1".to_string(), vec![]));
        // A wire without a pin marks the lone pin its name leads to, as in
        // KiCad, but no pin of a net that connects several.
        let remote = |pins: &[&str]| {
            let labels: String = pins
                .iter()
                .map(|p| format!("(label \"N\" (at {p} 0))"))
                .collect();
            marks(&format!("{}{labels}{stub}", points(pins))).0
        };
        assert_eq!(remote(&["20 0"]), "A1.1");
        assert_eq!(remote(&["20 0", "30 0"]), "");
        let split = "(wire (pts (xy 0 0) (xy 5 0)))(wire (pts (xy 5 0) (xy 10 0)))";
        let body = format!("{}{split}(no_connect (at 5 0))", points(&["0 0", "10 0"]));
        let (marked, warnings) = marks(&body);
        assert_eq!(marked, "");
        assert_eq!(warnings.len(), 1, "{warnings:?}");
        assert!(warnings[0].contains("marker at (5, 0)"));
    }

    #[test]
    fn a_wire_end_that_touches_nothing_is_located() {
        let loose = |body: &str| marks(body).1;
        let one = points(&["0 0"]);
        assert_eq!(
            loose(&format!("{one}{ACROSS}")),
            ["a wire end at (10, 0) touches nothing; its wire is on net `Net-(A1.1)`"]
        );
        assert_eq!(
            loose(&format!("{ACROSS}(label \"V\" (at 0 0 0))")),
            ["a wire end at (10, 0) touches nothing; its wire is on net `V`"]
        );
        let named_stub = format!("{one}{ACROSS}(label \"V\" (at 5 0 0))");
        assert_eq!(loose(&named_stub), [""; 0]);
        for end in [
            "(label \"V\" (at 10 0 0))",
            "(no_connect (at 10 0))",
            "(junction (at 10 0))",
            "(wire (pts (xy 10 0) (xy 0 0)))",
        ] {
            assert_eq!(loose(&format!("{one}{ACROSS}{end}")), [""; 0], "{end}");
        }
    }

    #[test]
    fn stacked_pin_numbers_expand() {
        assert_eq!(expand_stacked("[1,3-5]"), ["1", "3", "4", "5"]);
        assert_eq!(expand_stacked("[A1-A3]"), ["A1", "A2", "A3"]);
        for literal in ["7", "[", "[]", "[5-3]", "[A1-B3]", "[1,]"] {
            assert_eq!(expand_stacked(literal), [literal]);
        }
    }

    #[test]
    fn unsupported_and_malformed_input_is_refused() {
        let labelled = |name: &str| format!("(label \"{name}\" (at 0 0 0))");
        for (body, what) in [
            ("(sheet (at 0 0))".to_string(), "hierarchical sheets"),
            ("(bus (pts (xy 0 0) (xy 1 0)))".into(), "buses"),
            ("(bus_entry (at 0 0))".into(), "buses"),
            (labelled("D[0..7]"), "bus label"),
            (labelled("USB{DP DM}"), "bus label"),
            (labelled("${NET}"), "text variable"),
            (labelled(""), "empty net name"),
            ("(wire (pts (xy 0 0)))".into(), "two points"),
            ("(junction (at 0 abc))".into(), "`abc`"),
            ("(junction)".into(), "no `(at"),
            (symbol("T", "R?", "0 0 0", ""), "not annotated"),
            (symbol("T", "R1", "0 0 45", ""), "rotated by `45`"),
            (symbol("Nope", "R1", "0 0 0", ""), "`Nope`"),
            (symbol("T", "R1", "0 0 0", "(body_style 2)"), "body style 2"),
        ] {
            let e = error(&body);
            assert!(e.contains(what) && e.starts_with("line "), "{body}: {e}");
        }
        for name in ["~{RST}", "A{slash}B", "V_{IN}", "D[0]", "A.B"] {
            parse(&sheet(&labelled(name))).unwrap();
        }
        for (version, what) in [("20200310", "predates"), ("20990101", "newer")] {
            let e = parse(&format!("(kicad_sch (version {version}))")).unwrap_err();
            assert!(e.to_string().contains(what), "{e}");
        }
        assert!(parse("(kicad_pcb)").is_err());
        let m = parse(&sheet("(sparkles (at 0 0))")).unwrap();
        assert!(m.warnings[0].contains("`sparkles`"));
    }

    #[test]
    fn references_come_from_this_sheets_instance() {
        let at = |instances: &str| {
            let more = format!("(instances (project \"p\" {instances}))");
            parse(&sheet(&symbol("T", "A1", "0 0 0", &more)))
        };
        let refs = |m: SchematicNetlist| m.components.keys().next().unwrap().0.clone();
        let path = |p: &str, r: &str| format!("(path \"/{p}\" (reference \"{r}\") (unit 1))");
        assert_eq!(refs(at("").unwrap()), "A1");
        assert_eq!(refs(at(&path("other", "A2")).unwrap()), "A2");
        let here = path("other", "A2") + &path("root", "A3");
        assert_eq!(refs(at(&here).unwrap()), "A3");
        let unclear = path("x", "A2") + &path("y", "A3");
        assert!(at(&unclear).unwrap_err().to_string().contains("A2, A3"));
    }
}
