//! Native KiCad schematics (`.kicad_sch`, KiCad 6 to 10), without KiCad.
//!
//! A design is a tree of sheet instances, each one use of a file. Every
//! instance is connected as a drawing of its own; sheet pins and global names
//! then join the instances.
//!
//! The connection rules below were established against `kicad-cli sch export
//! netlist` 10.0.9 and are held to it by tests/schematic_kicad.rs. Several are
//! narrower than a drawing suggests; docs/schematic_equiv.md lists them.

use super::sexpr::{self, Node};
use super::{Component, Net, PinRef, RefDes, SchematicError, SchematicFormat, SchematicNetlist};
use std::collections::{BTreeMap, BTreeSet, VecDeque};
use std::path::{Path, PathBuf};
use std::rc::Rc;

/// The last KiCad 6 and KiCad 10 schematic file versions.
const MIN_VERSION: u64 = 20211123;
const MAX_VERSION: u64 = 20260306;
/// The last KiCad 9 version. Later files mark alternate body styles explicitly.
const KICAD_9_VERSION: u64 = 20250114;
/// Far more sheets than any real design. Files that each use the next one
/// twice double the count per level, so a few small files could ask for more.
const MAX_SHEETS: usize = 1000;

pub struct KicadSch;

impl SchematicFormat for KicadSch {
    fn id(&self) -> &'static str {
        "kicad"
    }

    fn description(&self) -> &'static str {
        "KiCad schematic, KiCad 6 to 10, with its child sheets"
    }

    fn extensions(&self) -> &'static [&'static str] {
        &["kicad_sch"]
    }

    fn read(&self, path: &Path) -> Result<SchematicNetlist, SchematicError> {
        read_design(path, &super::read_text(path)?, &|child| {
            // Opening a pipe or a device could block for ever.
            if std::fs::metadata(child).is_ok_and(|m| !m.is_file()) {
                return Err(SchematicError::new(format!(
                    "cannot read `{}`: not a regular file",
                    child.display()
                )));
            }
            super::read_text(child)
        })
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
    local_power: bool,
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
        local_power: node.text("power") == Some("local"),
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

/// A label, power symbol or hidden power pin: something that names its net.
struct Name {
    text: String,
    rank: NameRank,
    item: usize,
    /// Reaches every sheet, not only its own.
    global: bool,
}

/// A pin of a sheet symbol, or the hierarchical label inside that it matches.
struct Port {
    name: String,
    at: Point,
    item: usize,
}

/// What is drawn on one sheet instance.
#[derive(Default)]
struct Sheet {
    wires: Vec<(Segment, usize)>,
    junctions: Vec<(Point, usize)>,
    labels: Vec<(Point, usize, String)>,
    markers: Vec<(Point, usize)>,
    pins: Vec<PlacedPin>,
    sheet_pins: Vec<Port>,
    names: Vec<Name>,
    /// Pins that never connect: electrical type `no_connect`.
    isolated: BTreeMap<Point, BTreeSet<PinRef>>,
    /// Markers with no pin on their own wire; their net's name may lead to one.
    pinless_markers: Vec<usize>,
    /// Wire ends that touch nothing, each with its wire.
    loose_ends: BTreeMap<Point, usize>,
    warnings: Vec<String>,
}

// ---- files and hierarchy --------------------------------------------------

struct File {
    /// The path without symbolic links and `..`, to recognise a file again.
    identity: PathBuf,
    root: Node,
    version: u64,
    library: BTreeMap<String, LibSymbol>,
}

impl File {
    fn identify(path: &Path) -> PathBuf {
        std::fs::canonicalize(path).unwrap_or_else(|_| path.to_path_buf())
    }

    fn parse(identity: PathBuf, text: &str) -> Result<File, SchematicError> {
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
            library.insert(symbol.arg(0).unwrap_or("").to_string(), lib_symbol(symbol)?);
        }
        Ok(File {
            identity,
            root,
            version,
            library,
        })
    }
}

/// One use of a file. A file used by several sheet symbols has as many.
struct Instance {
    file: Rc<File>,
    /// Where the file was found. Its own child sheets are relative to this.
    location: PathBuf,
    /// `/<root uuid>/<sheet uuid>/…`, the key of KiCad's instance data.
    path: String,
    /// The same path in sheet names, for people: `/`, `/power/`.
    name: String,
    /// The files that lead here, this one included.
    chain: Rc<Chain>,
    depth: usize,
    /// False when this sheet or one above it is excluded from the board.
    on_board: bool,
    /// Position of the sheet above in [`Design::sheets`]; unused for the top.
    parent: usize,
    /// The pins of the sheet symbol. The top sheet has none.
    ports: Vec<Port>,
}

struct Chain {
    file: Rc<File>,
    parent: Option<Rc<Chain>>,
}

/// A sheet symbol, before its file is opened.
struct SheetSymbol<'a> {
    node: &'a Node,
    uuid: &'a str,
    name: String,
    file: &'a str,
    on_board: bool,
    ports: Vec<Port>,
}

/// Read a schematic held in one text. A child sheet is a separate file, so a
/// text that has one is refused.
pub fn parse(text: &str) -> Result<SchematicNetlist, SchematicError> {
    read_design(Path::new(""), text, &|child| {
        Err(SchematicError::new(format!(
            "cannot read `{}`: child sheets need the schematic's own location",
            child.display()
        )))
    })
}

/// Read the top sheet and, through `load`, every file its hierarchy uses.
fn read_design(
    path: &Path,
    text: &str,
    load: &dyn Fn(&Path) -> Result<String, SchematicError>,
) -> Result<SchematicNetlist, SchematicError> {
    let top = Rc::new(File::parse(File::identify(path), text)?);
    let hierarchical = top.root.child("sheet").is_some();
    let mut files = BTreeMap::from([(top.identity.clone(), Rc::clone(&top))]);
    let mut design = Design::new(Rc::clone(&top), hierarchical);
    let mut queue = VecDeque::from([Instance {
        path: format!("/{}", top.root.text("uuid").unwrap_or("")),
        name: "/".to_string(),
        chain: Rc::new(Chain {
            file: Rc::clone(&top),
            parent: None,
        }),
        file: top,
        location: path.to_path_buf(),
        depth: 0,
        on_board: true,
        parent: 0,
        ports: Vec::new(),
    }]);
    let mut found = 1;
    while let Some(here) = queue.pop_front() {
        let within = |e: SchematicError| match here.depth {
            0 => e,
            _ => SchematicError::new(format!("in {}: {e}", here.title())),
        };
        let file = Rc::clone(&here.file);
        let symbols = design.read(&here, &file.root).map_err(within)?;
        let parent = design.sheets.len() - 1;
        for symbol in symbols {
            found += 1;
            if found > MAX_SHEETS {
                return Err(within(
                    symbol
                        .node
                        .error(format!("the hierarchy has more than {MAX_SHEETS} sheets")),
                ));
            }
            let (location, child) = open_child(&here, &symbol, &mut files, load).map_err(within)?;
            queue.push_back(Instance {
                path: format!("{}/{}", here.path, symbol.uuid),
                name: format!("{}{}/", here.name, symbol.name.replace('/', "{slash}")),
                chain: Rc::new(Chain {
                    file: Rc::clone(&child),
                    parent: Some(Rc::clone(&here.chain)),
                }),
                file: child,
                location,
                depth: here.depth + 1,
                on_board: here.on_board && symbol.on_board,
                parent,
                ports: symbol.ports,
            });
        }
    }
    design.finish()
}

/// The file of a sheet symbol, read once however often it is used and however
/// its path is spelled, with that path.
fn open_child(
    here: &Instance,
    symbol: &SheetSymbol,
    files: &mut BTreeMap<PathBuf, Rc<File>>,
    load: &dyn Fn(&Path) -> Result<String, SchematicError>,
) -> Result<(PathBuf, Rc<File>), SchematicError> {
    let (name, node) = (&symbol.name, symbol.node);
    // KiCad looks beside the file that has the sheet symbol, and nowhere else.
    // Windows projects can have `\` in the path; KiCad reads it as `/`.
    let relative = symbol.file.replace('\\', "/");
    let path = match here.location.parent() {
        Some(directory) => directory.join(&relative),
        None => PathBuf::from(&relative),
    };
    let identity = File::identify(&path);
    let file = match files.get(&identity) {
        Some(file) => Rc::clone(file),
        None => {
            let text = load(&path).map_err(|e| node.error(format!("sheet `{name}`: {e}")))?;
            let file = File::parse(identity.clone(), &text)
                .map_err(|e| node.error(format!("sheet `{name}`: {}: {e}", path.display())))?;
            let file = Rc::new(file);
            files.insert(identity, Rc::clone(&file));
            file
        }
    };
    let mut above = Some(&here.chain);
    while let Some(link) = above {
        if link.file.identity == file.identity {
            return Err(node.error(format!(
                "sheet `{name}` uses `{}`, which contains this sheet; a sheet cannot contain itself",
                symbol.file
            )));
        }
        above = link.parent.as_ref();
    }
    Ok((path, file))
}

impl Instance {
    /// ``sheet `/power/` (power.kicad_sch)``. The name tells apart the uses of
    /// one file.
    fn title(&self) -> String {
        let file = self.location.file_name().unwrap_or_default();
        format!("sheet `{}` ({})", self.name, file.to_string_lossy())
    }
}

fn property<'a>(node: &'a Node, names: &[&str]) -> Option<&'a str> {
    node.children("property")
        .find(|p| p.arg(0).is_some_and(|n| names.contains(&n)))
        .and_then(|p| p.arg(1))
}

fn sheet_symbol<'a>(
    node: &'a Node,
    groups: &mut Groups,
) -> Result<SheetSymbol<'a>, SchematicError> {
    // KiCad 6 spells the two properties with a space.
    let name = property(node, &["Sheetname", "Sheet name"]).unwrap_or("");
    let file = property(node, &["Sheetfile", "Sheet file"]).unwrap_or("");
    if file.is_empty() {
        return Err(node.error(format!("sheet `{name}` names no file")));
    }
    if file.contains("${") {
        return Err(node.error(format!(
            "sheet `{name}` has a text variable in its file name `{file}`; write the resolved path"
        )));
    }
    let size = node
        .child("size")
        .ok_or_else(|| node.error(format!("sheet `{name}` has no `(size …)`")))?;
    let near = position(node)?;
    let far = Point {
        x: near.x + coordinate(size, 0)?,
        y: near.y + coordinate(size, 1)?,
    };
    let mut ports = Vec::new();
    for pin in node.children("pin") {
        let text = net_name(pin.arg(0).unwrap_or(""), pin)?;
        let drawn = position(pin)?;
        // The angle names an edge, and KiCad moves the pin onto it when it
        // opens the file. It never writes one elsewhere, so only a rounding
        // error is followed here.
        let angle = pin.child("at").and_then(|a| a.arg(2)).unwrap_or("");
        let (x, y) = (
            drawn.x.clamp(near.x, far.x.max(near.x)),
            drawn.y.clamp(near.y, far.y.max(near.y)),
        );
        let (edge, at) = match angle {
            "0" => ("right", Point { x: far.x, y }),
            "90" => ("top", Point { x, y: near.y }),
            "180" => ("left", Point { x: near.x, y }),
            "270" => ("bottom", Point { x, y: far.y }),
            _ => {
                return Err(pin.error(format!(
                    "pin `{text}` of sheet `{name}` has angle `{angle}`; KiCad allows 0, 90, 180 and 270"
                )))
            }
        };
        if (at.x - drawn.x).abs().max((at.y - drawn.y).abs()) > 3 {
            return Err(pin.error(format!(
                "pin `{text}` of sheet `{name}` is at {drawn}, off the {edge} edge that its angle {angle} names, and KiCad would move it to {at}"
            )));
        }
        ports.push(Port {
            name: text,
            at,
            item: groups.add(),
        });
    }
    Ok(SheetSymbol {
        node,
        uuid: node.need("uuid")?,
        name: name.to_string(),
        file,
        on_board: node.text("on_board") != Some("no"),
        ports,
    })
}

// ---- placed symbols -------------------------------------------------------

/// The symbol a reference was first used for, and its units placed so far.
struct Placed {
    file: Rc<File>,
    lib_name: String,
    lib_id: String,
    units: BTreeSet<u32>,
}

/// What a sheet leaves behind once its drawing is connected.
struct Read {
    /// Starts each of its warnings; empty for a design of one sheet.
    prefix: String,
    /// Starts the names that reach only this sheet.
    scope: String,
    depth: usize,
    names: Vec<Name>,
    pinless_markers: Vec<usize>,
    loose_ends: BTreeMap<Point, usize>,
}

struct Design {
    top: Rc<File>,
    hierarchical: bool,
    groups: Groups,
    sheets: Vec<Read>,
    placed: BTreeMap<String, Placed>,
    components: BTreeMap<RefDes, Component>,
    /// Pins of every sheet, each with its item.
    pins: Vec<(Vec<PinRef>, usize)>,
    /// Hierarchical labels with the sheet pins they join.
    links: Vec<(usize, usize)>,
    /// Every sheet pin, with the sheet it is drawn on.
    sheet_pins: Vec<(usize, Port)>,
    no_connects: BTreeSet<PinRef>,
    unconnectable: BTreeSet<PinRef>,
    warnings: Vec<String>,
}

struct Annotation {
    refdes: String,
    unit: u32,
    value: Option<String>,
}

impl Design {
    fn new(top: Rc<File>, hierarchical: bool) -> Self {
        Design {
            top,
            hierarchical,
            groups: Groups::default(),
            sheets: Vec::new(),
            placed: BTreeMap::new(),
            components: BTreeMap::new(),
            pins: Vec::new(),
            links: Vec::new(),
            sheet_pins: Vec::new(),
            no_connects: BTreeSet::new(),
            unconnectable: BTreeSet::new(),
            warnings: Vec::new(),
        }
    }

    /// Read one sheet instance and connect its own drawing. Returns the sheet
    /// symbols on it, whose files come next.
    fn read<'a>(
        &mut self,
        here: &Instance,
        root: &'a Node,
    ) -> Result<Vec<SheetSymbol<'a>>, SchematicError> {
        let mut sheet = Sheet::default();
        let mut symbols: Vec<SheetSymbol> = Vec::new();
        let mut inner: Vec<Port> = Vec::new();
        let mut skipped: BTreeSet<&str> = BTreeSet::new();
        for node in root.items().iter().skip(1) {
            match node.head() {
                "symbol" => self.place(node, here, &mut sheet)?,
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
                    let item = self.groups.add();
                    sheet.wires.push((segment, item));
                }
                "junction" => {
                    let item = self.groups.add();
                    sheet.junctions.push((position(node)?, item));
                }
                "no_connect" => {
                    let item = self.groups.add();
                    sheet.markers.push((position(node)?, item));
                }
                kind @ ("label" | "global_label" | "hierarchical_label") => {
                    let name = net_name(node.arg(0).unwrap_or(""), node)?;
                    let rank = match kind {
                        "global_label" => NameRank::Global,
                        "label" => NameRank::Local,
                        _ => NameRank::Hierarchical,
                    };
                    let (at, item) = (position(node)?, self.groups.add());
                    sheet.labels.push((at, item, name.clone()));
                    if rank == NameRank::Hierarchical {
                        let name = name.clone();
                        inner.push(Port { name, at, item });
                    }
                    sheet.names.push(Name {
                        text: name,
                        rank,
                        item,
                        global: rank == NameRank::Global,
                    });
                }
                "sheet" => {
                    let symbol = sheet_symbol(node, &mut self.groups)?;
                    if symbols.iter().any(|s| s.name == symbol.name) {
                        return Err(node.error(format!(
                            "two sheets here are named `{}`, so KiCad gives their nets the same names and joins them; rename one",
                            symbol.name
                        )));
                    }
                    let ports = symbol.ports.iter().map(|p| Port {
                        name: p.name.clone(),
                        ..*p
                    });
                    sheet.sheet_pins.extend(ports);
                    symbols.push(symbol);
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
        if here.depth > 0 {
            self.join_ports(here, &inner, &mut sheet.warnings);
        }
        let marked = sheet.connect(&mut self.groups)?;
        self.no_connects.extend(marked);

        let prefix = match self.hierarchical {
            true => format!("{}: ", here.title()),
            false => String::new(),
        };
        let warnings = sheet.warnings.iter().map(|w| format!("{prefix}{w}"));
        self.warnings.extend(warnings);
        self.pins
            .extend(sheet.pins.into_iter().map(|p| (p.pins, p.item)));
        self.unconnectable
            .extend(sheet.isolated.into_values().flatten());
        self.sheets.push(Read {
            prefix,
            scope: match self.hierarchical {
                true => here.name.clone(),
                false => String::new(),
            },
            depth: here.depth,
            names: sheet.names,
            pinless_markers: sheet.pinless_markers,
            loose_ends: sheet.loose_ends,
        });
        Ok(symbols)
    }

    /// Each hierarchical label joins the pins of the same name on the symbol
    /// of its own sheet. This is the only way its name leaves the sheet.
    fn join_ports(&mut self, here: &Instance, inner: &[Port], warnings: &mut Vec<String>) {
        for label in inner {
            let mut found = false;
            for pin in here.ports.iter().filter(|p| p.name == label.name) {
                self.links.push((pin.item, label.item));
                found = true;
            }
            if !found {
                warnings.push(format!(
                    "hierarchical label `{}` at {} has no pin on the sheet symbol, so it does not leave this sheet",
                    label.name, label.at
                ));
            }
        }
        let mut warned = BTreeSet::new();
        for pin in &here.ports {
            let name = pin.name.clone();
            self.sheet_pins.push((here.parent, Port { name, ..*pin }));
            if inner.iter().any(|label| label.name == pin.name) {
                continue;
            }
            if warned.insert(&pin.name) {
                warnings.push(format!(
                    "the sheet symbol has a pin `{}`, but this sheet has no hierarchical label of that name",
                    pin.name
                ));
            }
        }
    }

    /// The annotated reference and unit of a placed symbol. The instance data
    /// for this sheet wins over the `Reference` property, as in KiCad.
    fn annotation(&self, node: &Node, here: &Instance) -> Result<Annotation, SchematicError> {
        let number = |n: Option<&str>| n.and_then(|u| u.parse::<u32>().ok());
        let unit = number(node.text("unit")).unwrap_or(1);
        let own = property(node, &["Reference"]).unwrap_or("");
        let mut inline: Vec<&Node> = node
            .children("instances")
            .flat_map(|i| i.children("project"))
            .flat_map(|p| p.children("path"))
            .collect();
        // KiCad 6 keeps all instances in one table in the top file, keyed by
        // the sheet uuids below the root and then the symbol uuid.
        let root = self.top.root.text("uuid").unwrap_or("");
        let below = here.path.get(1 + root.len()..).unwrap_or("");
        let symbol_path = format!("{below}/{}", node.text("uuid").unwrap_or(""));
        let table: Vec<&Node> = self
            .top
            .root
            .children("symbol_instances")
            .flat_map(|i| i.children("path"))
            .filter(|p| p.arg(0) == Some(&symbol_path))
            .collect();
        let exact: Vec<&Node> = inline
            .iter()
            .copied()
            .filter(|p| p.arg(0) == Some(&here.path))
            .collect();
        if here.depth > 0 {
            // KiCad falls back to another sheet's reference here. That is a
            // guess, and with a reused file it is wrong.
            inline.clear();
        }
        let candidates = [exact, table, inline]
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
        // Early files can also give each instance its own value.
        let value = candidates
            .iter()
            .filter(|_| here.depth > 0)
            .find_map(|p| p.text("value").filter(|v| !v.is_empty()))
            .map(str::to_string);
        match choices.len() {
            0 if here.depth > 0 && !own.starts_with('#') => Err(node.error(format!(
                "symbol `{own}` has no reference for this sheet: its `(instances …)` has no path `{}`; save the design from KiCad, or write that path",
                here.path
            ))),
            0 => Ok(Annotation {
                refdes: own.to_string(),
                unit,
                value,
            }),
            n if n == 1 || pseudo => {
                let (refdes, unit) = choices.first().unwrap();
                Ok(Annotation {
                    refdes: refdes.to_string(),
                    unit: *unit,
                    value,
                })
            }
            _ => Err(node.error(format!(
                "this symbol has several instance references ({}) and none is certain to belong to this sheet; save the file from its own KiCad project",
                choices.iter().map(|c| c.0).collect::<Vec<_>>().join(", ")
            ))),
        }
    }

    fn place(
        &mut self,
        node: &Node,
        here: &Instance,
        sheet: &mut Sheet,
    ) -> Result<(), SchematicError> {
        let Annotation {
            refdes,
            unit,
            value,
        } = self.annotation(node, here)?;
        let value = value
            .as_deref()
            .unwrap_or_else(|| property(node, &["Value"]).unwrap_or(""));
        let lib_id = node.need("lib_id")?;
        let lib_name = node.text("lib_name").unwrap_or(lib_id);
        let symbol = here.file.library.get(lib_name).ok_or_else(|| {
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
        if style > 1 && !symbol.body_styles && here.file.version > KICAD_9_VERSION {
            return Err(node.error(format!(
                "symbol `{refdes}` selects body style {style}, but `{lib_name}` declares no `(body_styles …)`"
            )));
        }

        let is_component =
            here.on_board && !refdes.starts_with('#') && node.text("on_board") != Some("no");
        if is_component {
            check_annotated(&refdes).map_err(|e| node.error(e))?;
            let first = self.placed.entry(refdes.clone()).or_insert_with(|| Placed {
                file: Rc::clone(&here.file),
                lib_name: lib_name.to_string(),
                lib_id: lib_id.to_string(),
                units: BTreeSet::new(),
            });
            // `lib_name` tells variants of one library symbol apart, but each
            // file numbers its own.
            let same_symbol = if Rc::ptr_eq(&first.file, &here.file) {
                first.lib_name == lib_name
            } else {
                first.lib_id == lib_id
            };
            if !same_symbol || !first.units.insert(unit) {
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
            let item = self.groups.add();
            if kind == "no_connect" {
                let at = placement.apply(pin.at);
                sheet.isolated.entry(at).or_default().extend(pins);
                continue;
            }
            if kind == "power_in" {
                // A power symbol names its net by Value, and a hidden power
                // pin of an ordinary symbol names its net by pin name.
                let net = if symbol.power {
                    Some(value)
                } else if pin.hidden {
                    Some(name.as_str())
                } else {
                    None
                };
                if let Some(net) = net {
                    let net = net_name(net, node)?;
                    sheet.names.push(Name {
                        text: net,
                        rank: NameRank::Power,
                        item,
                        // A power symbol can be local to its sheet.
                        global: !(symbol.power && symbol.local_power),
                    });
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
                    self.groups.join(*a, *b);
                }
            }
        }

        if is_component {
            let value = value.to_string();
            let attributes = node
                .children("property")
                .filter_map(|p| Some((p.arg(0)?, p.arg(1)?)))
                .filter(|(name, value)| {
                    !matches!(*name, "Reference" | "Value") && !value.is_empty() && *value != "~"
                })
                .map(|(name, value)| (name.to_string(), value.to_string()))
                .collect();
            let key = RefDes(refdes.clone());
            match self.components.get_mut(&key) {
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
                    self.components.insert(key, component);
                }
            }
        }
        Ok(())
    }
}

impl Sheet {
    /// Join what is drawn together on this sheet. Names come later, when every
    /// sheet has been read.
    fn connect(&mut self, groups: &mut Groups) -> Result<BTreeSet<PinRef>, SchematicError> {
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
            .chain(self.pins.iter().map(|p| (p.at, p.item)))
            .chain(self.sheet_pins.iter().map(|p| (p.at, p.item)));
        for (point, item) in singles {
            at.entry(point).or_default().push(item);
        }
        for items in at.values() {
            for item in &items[1..] {
                groups.join(items[0], *item);
            }
        }

        // A junction connects every wire that passes through it.
        for (point, item) in &self.junctions {
            for (segment, wire) in &self.wires {
                if segment.contains(*point) {
                    groups.join(*item, *wire);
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
            .chain(self.isolated.keys().copied())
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
                    groups.join(*item, wire);
                }
            }
        }

        // So does a sheet pin, but only to the first wire KiCad finds, which
        // depends on its internal order. That is safe to follow only when all
        // wires there are one net already.
        for pin in &self.sheet_pins {
            if occupied.contains(&pin.at) {
                continue;
            }
            let under = self.wires.iter().filter(|(s, _)| s.touches(pin.at));
            let nets: BTreeSet<usize> = under.map(|(_, wire)| groups.find(*wire)).collect();
            if nets.len() > 1 {
                return Err(SchematicError::new(format!(
                    "sheet pin `{}` at {} lies on several wires that do not connect there, and KiCad joins it to only one of them; add a junction there",
                    pin.name, pin.at
                )));
            }
            for wire in nets {
                groups.join(pin.item, wire);
            }
        }

        self.find_loose_ends(&at, groups);
        self.warn_unconnected_touches(groups);
        // Before names join: a marker is about what is drawn at its position.
        Ok(self.marked_pins(groups))
    }

    /// The pins that carry a no-connect marker: those exactly under it, else
    /// the one pin at the other end of the wire it closes off. A marker on a
    /// wire between several pins belongs to none of them.
    fn marked_pins(&mut self, groups: &mut Groups) -> BTreeSet<PinRef> {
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
            let group = groups.find(item);
            let mut wired: Vec<&PlacedPin> = Vec::new();
            for pin in self.pins.iter().filter(|p| !p.pins.is_empty()) {
                if groups.find(pin.item) == group {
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
    fn find_loose_ends(&mut self, at: &BTreeMap<Point, Vec<usize>>, groups: &mut Groups) {
        let mut groups_of = |items: Vec<usize>| -> BTreeSet<usize> {
            items.into_iter().map(|i| groups.find(i)).collect()
        };
        let pins = self.pins.iter().filter(|p| !p.pins.is_empty());
        let sheet_pins = self.sheet_pins.iter().map(|p| p.item);
        let with_pin = groups_of(pins.map(|p| p.item).chain(sheet_pins).collect());
        let with_name = groups_of(self.names.iter().map(|n| n.item).collect());
        for (segment, wire) in &self.wires {
            let group = groups.find(*wire);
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
    fn warn_unconnected_touches(&mut self, groups: &mut Groups) {
        let mut found: BTreeSet<(Point, String)> = BTreeSet::new();
        let ends = self
            .wires
            .iter()
            .flat_map(|(s, item)| [(s.a, *item), (s.b, *item)])
            .map(|(p, item)| (p, item, "a wire end".to_string()));
        let pins = self.pins.iter().map(|p| (p.at, p.item, p.label.clone()));
        let sheet_pins = self
            .sheet_pins
            .iter()
            .map(|p| (p.at, p.item, format!("sheet pin `{}`", p.name)));
        for (point, item, what) in ends.chain(pins).chain(sheet_pins).collect::<Vec<_>>() {
            for (segment, wire) in &self.wires {
                if segment.contains(point)
                    && !segment.has_end(point)
                    && groups.find(item) != groups.find(*wire)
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
            .chain(self.sheet_pins.iter().map(|p| p.item))
            .collect::<Vec<_>>()
            .into_iter()
            .map(|item| groups.find(item))
            .collect();
        for (point, item, name) in &self.labels {
            if !touched.contains(&groups.find(*item)) {
                self.warnings
                    .push(format!("label `{name}` at {point} touches no wire or pin"));
            }
        }
    }
}

impl Design {
    /// The global names on each net, as joined so far.
    fn global_names(&mut self) -> BTreeMap<usize, BTreeSet<String>> {
        let mut names: BTreeMap<usize, BTreeSet<String>> = BTreeMap::new();
        for name in self.sheets.iter().flat_map(|s| &s.names) {
            if name.global {
                let net = names.entry(self.groups.find(name.item)).or_default();
                net.insert(name.text.clone());
            }
        }
        names
    }

    /// Two global names drawn on one net of a sheet are one net everywhere,
    /// also through a third name. But when two names meet only through a sheet
    /// pin, KiCad keeps one of them for that net and leaves the other name's
    /// nets elsewhere apart. Which one depends on its internal order, so that
    /// is refused. `drawn` holds the names from before the sheet pins joined.
    fn check_global_names(
        &mut self,
        drawn: BTreeMap<usize, BTreeSet<String>>,
    ) -> Result<(), SchematicError> {
        // Names tied on some sheet share a group.
        let mut ties = Groups::default();
        let mut tie: BTreeMap<&str, usize> = BTreeMap::new();
        for names in drawn.values() {
            let mut first = None;
            for name in names {
                let item = *tie.entry(name).or_insert_with(|| ties.add());
                ties.join(*first.get_or_insert(item), item);
            }
        }
        let joined = self.global_names();
        let mut nets_with: BTreeMap<&str, usize> = BTreeMap::new();
        for name in joined.values().flatten() {
            *nets_with.entry(name).or_default() += 1;
        }
        for all in joined.values() {
            let tied: BTreeSet<usize> = all.iter().map(|n| ties.find(tie[n.as_str()])).collect();
            if tied.len() > 1 && all.iter().any(|name| nets_with[name.as_str()] > 1) {
                let all: Vec<String> = all.iter().map(|n| format!("`{n}`")).collect();
                return Err(SchematicError::new(format!(
                    "the global names {} meet only through a sheet pin, and KiCad keeps only one of them for that net; use one name on both sides of the pin, or put both on one wire",
                    all.join(" and ")
                )));
            }
        }
        Ok(())
    }

    /// A sheet pin whose net has no name on its own sheet takes the pin's name
    /// in KiCad, and then joins another net there that has the same name beside
    /// a stronger one. Returns each such pin with an item of the other net.
    fn name_clashes(&mut self) -> Vec<(usize, usize)> {
        let mut clashes = Vec::new();
        let mut on_net: Vec<BTreeMap<usize, BTreeSet<&str>>> = Vec::new();
        for sheet in &self.sheets {
            let mut names: BTreeMap<usize, BTreeSet<&str>> = BTreeMap::new();
            for name in &sheet.names {
                let net = names.entry(self.groups.find(name.item)).or_default();
                net.insert(&name.text);
            }
            on_net.push(names);
        }
        for (index, (sheet, pin)) in self.sheet_pins.iter().enumerate() {
            let nets = &on_net[*sheet];
            if nets.contains_key(&self.groups.find(pin.item)) {
                continue;
            }
            let other = nets
                .iter()
                .find(|(_, names)| names.len() > 1 && names.contains(pin.name.as_str()));
            clashes.extend(other.map(|(net, _)| (index, *net)));
        }
        clashes
    }

    fn finish(mut self) -> Result<SchematicNetlist, SchematicError> {
        // On one sheet, equal names are one net, whatever kind of item carries
        // them.
        for sheet in &self.sheets {
            let mut first: BTreeMap<&str, usize> = BTreeMap::new();
            for name in &sheet.names {
                let other = *first.entry(&name.text).or_insert(name.item);
                self.groups.join(other, name.item);
            }
        }
        // Between sheets, sheet pins join, and global labels and power symbols
        // of the same name.
        let drawn = self.global_names();
        let clashes = self.name_clashes();
        for (pin, label) in &self.links {
            self.groups.join(*pin, *label);
        }
        self.check_global_names(drawn)?;
        let mut first: BTreeMap<&str, usize> = BTreeMap::new();
        for name in self.sheets.iter().flat_map(|s| &s.names) {
            if name.global {
                let other = *first.entry(&name.text).or_insert(name.item);
                self.groups.join(other, name.item);
            }
        }
        for (pin, net) in clashes {
            let (sheet, pin) = &self.sheet_pins[pin];
            if self.groups.find(pin.item) != self.groups.find(net) {
                return Err(SchematicError::new(format!(
                    "{}sheet pin `{}` at {} is on a net without a name here, and another net here has the pin's name beside a second one; KiCad may join the two, so label the pin's net or rename one",
                    self.sheets[*sheet].prefix, pin.name, pin.at
                )));
            }
        }

        let mut pins: BTreeMap<usize, BTreeSet<PinRef>> = BTreeMap::new();
        for (placed, item) in &self.pins {
            let group = self.groups.find(*item);
            pins.entry(group)
                .or_default()
                .extend(placed.iter().cloned());
        }
        // The widest-reaching name wins, then the one nearest the top sheet.
        let mut names: BTreeMap<usize, (NameRank, usize, NameRank, String)> = BTreeMap::new();
        for sheet in &self.sheets {
            for name in &sheet.names {
                let group = self.groups.find(name.item);
                let reach = name.rank.min(NameRank::Local);
                let text = match name.global {
                    true => name.text.clone(),
                    false => format!("{}{}", sheet.scope, name.text),
                };
                let candidate = (reach, sheet.depth, name.rank, text);
                match names.get_mut(&group) {
                    Some(best) if *best <= candidate => {}
                    Some(best) => *best = candidate,
                    None => {
                        names.insert(group, candidate);
                    }
                }
            }
        }
        let net_name = |group: usize| match (names.get(&group), pins.get(&group)) {
            (Some((.., name)), _) => Some(name.to_string()),
            (None, Some(pins)) => pins.first().map(|smallest| format!("Net-({smallest})")),
            (None, None) => None,
        };
        for sheet in &self.sheets {
            for item in &sheet.pinless_markers {
                match pins.get(&self.groups.find(*item)) {
                    Some(net) if net.len() == 1 => self.no_connects.extend(net.iter().cloned()),
                    _ => {}
                }
            }
            for (point, wire) in &sheet.loose_ends {
                let net = net_name(self.groups.find(*wire))
                    .map_or(String::new(), |net| format!("; its wire is on net `{net}`"));
                self.warnings.push(format!(
                    "{}a wire end at {point} touches nothing{net}",
                    sheet.prefix
                ));
            }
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
        nets.extend(self.unconnectable.iter().map(|pin| Net {
            name: format!("Net-({pin})"),
            pins: BTreeSet::from([pin.clone()]),
        }));
        let mut netlist =
            SchematicNetlist::assemble(self.components, nets, self.no_connects, self.warnings)?;
        netlist.unconnectable = self.unconnectable;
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
            (
                block("a", "a.kicad_sch", "0 0", ""),
                "child sheets need the schematic's own location",
            ),
            ("(sheet (at 0 0))".into(), "names no file"),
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

    /// A 10 × 10 sheet symbol whose uuid is its name.
    fn block(name: &str, file: &str, at: &str, pins: &str) -> String {
        format!(
            "(sheet (at {at}) (size 10 10) (uuid \"{name}\") (property \"Sheetname\" \"{name}\") (property \"Sheetfile\" \"{file}\") {pins})\n"
        )
    }

    /// A `T` symbol with a reference for each instance path.
    fn placed(at: &str, references: &[(&str, &str)]) -> String {
        let paths: String = references
            .iter()
            .map(|(path, r)| format!("(path \"/root{path}\" (reference \"{r}\") (unit 1))"))
            .collect();
        let more = format!("(instances (project \"p\" {paths}))");
        symbol("T", "X9", &format!("{at} 0"), &more)
    }

    /// Read a top sheet with files that exist only here.
    fn tree(top: &str, files: &[(&str, &str)]) -> Result<SchematicNetlist, String> {
        let load = |path: &Path| {
            let found = files.iter().find(|(name, _)| Path::new(name) == path);
            let missing = || SchematicError::new(format!("cannot read `{}`", path.display()));
            found.map(|(_, body)| sheet(body)).ok_or_else(missing)
        };
        read_design(Path::new("top.kicad_sch"), &sheet(top), &load).map_err(|e| e.to_string())
    }

    fn named(m: &SchematicNetlist) -> String {
        m.nets
            .iter()
            .map(|n| format!("{}: {}", n.name, super::super::join_pins(&n.pins)))
            .collect::<Vec<_>>()
            .join(" | ")
    }

    const IN_LEFT: &str = "(pin \"IN\" input (at 0 5 180))";

    #[test]
    fn a_sheet_used_twice_keeps_its_local_nets_apart() {
        let child = placed("0 0", &[("/a", "A1"), ("/b", "B1")])
            + &placed("9 9", &[("/a", "A2"), ("/b", "B2")])
            + "(hierarchical_label \"IN\" (at 0 0 0))(label \"N\" (at 9 9 0))";
        let top = placed("0 5", &[("", "T1")])
            + &placed("50 5", &[("", "T2")])
            + "(label \"N\" (at 50 5 0))"
            + &block("a", "sub/c.kicad_sch", "0 0", IN_LEFT)
            + &block(
                "b",
                "sub/c.kicad_sch",
                "30 0",
                "(pin \"IN\" input (at 30 5 180))",
            );
        let m = tree(&top, &[("sub/c.kicad_sch", &child)]).unwrap();
        assert_eq!(
            named(&m),
            "/a/IN: A1.1, T1.1 | /a/N: A2.1 | /b/IN: B1.1 | /b/N: B2.1 | /N: T2.1"
        );
        assert_eq!(m.warnings, [""; 0]);
    }

    /// A child's path is relative to the file that uses it.
    #[test]
    fn deeper_sheets_and_unmatched_names() {
        let leaf = placed("0 0", &[("/a/c", "L1")])
            + "(hierarchical_label \"IN\" (at 0 0 0))(global_label \"G\" (at 0 0 0))";
        let mid = block("c", "deep/leaf.kicad_sch", "0 0", IN_LEFT)
            + "(hierarchical_label \"UP\" (at 0 5 0))(hierarchical_label \"LOST\" (at 0 5 0))";
        let pins = "(pin \"UP\" input (at 0 5 180))(pin \"GHOST\" input (at 10 5 0))";
        let top = placed("0 5", &[("", "T1")])
            + &placed("40 40", &[("", "T2")])
            + "(global_label \"G\" (at 40 40 0))"
            + &block("a", "sub/mid.kicad_sch", "0 0", pins);
        let files = [
            ("sub/mid.kicad_sch", &*mid),
            ("sub/deep/leaf.kicad_sch", &leaf),
        ];
        let m = tree(&top, &files).unwrap();
        assert_eq!(named(&m), "G: L1.1, T1.1, T2.1");
        assert_eq!(m.warnings.len(), 2, "{:?}", m.warnings);
        assert!(m.warnings[0].starts_with(
            "sheet `/a/` (mid.kicad_sch): hierarchical label `LOST` at (0, 5) has no pin"
        ));
        assert!(m.warnings[1]
            .starts_with("sheet `/a/` (mid.kicad_sch): the sheet symbol has a pin `GHOST`"));
    }

    /// Each use of a reused sheet has its own warnings.
    #[test]
    fn warnings_name_the_sheet() {
        let child = placed("0 0", &[("/a", "A1"), ("/b", "B1")]) + ACROSS;
        let files = [("c.kicad_sch", &*child)];
        let two = block("a", "c.kicad_sch", "0 0", "") + &block("b", "c.kicad_sch", "30 0", "");
        let top = two + "(wire (pts (xy 50 50) (xy 60 50)))(label \"V\" (at 50 50 0))";
        assert_eq!(
            tree(&top, &files).unwrap().warnings,
            [
                "sheet `/` (top.kicad_sch): a wire end at (60, 50) touches nothing; its wire is on net `/V`",
                "sheet `/a/` (c.kicad_sch): a wire end at (10, 0) touches nothing; its wire is on net `Net-(A1.1)`",
                "sheet `/b/` (c.kicad_sch): a wire end at (10, 0) touches nothing; its wire is on net `Net-(B1.1)`",
            ]
        );
    }

    #[test]
    fn a_sheet_pin_connects_on_the_middle_of_a_wire() {
        let child = placed("0 0", &[("/a", "A1")]) + "(hierarchical_label \"IN\" (at 0 0 0))";
        let files = [("c.kicad_sch", &*child)];
        let wire = "(wire (pts (xy 0 0) (xy 0 9)))";
        let top = block("a", "c.kicad_sch", "0 0", IN_LEFT) + &placed("0 9", &[("", "T1")]) + wire;
        assert_eq!(named(&tree(&top, &files).unwrap()), "/a/IN: A1.1, T1.1");
        // A second wire there needs a junction; KiCad would pick one of them.
        let top = format!("{top}(wire (pts (xy -5 5) (xy 0 5)))");
        let e = tree(&top, &files).unwrap_err();
        assert!(e.contains("`IN` at (0, 5) lies on several wires"), "{e}");
        tree(&format!("{top}(junction (at 0 5))"), &files).unwrap();
    }

    #[test]
    fn an_excluded_sheet_has_no_components() {
        let child = placed("0 0", &[("/a", "A1")]) + "(hierarchical_label \"IN\" (at 0 0 0))";
        let pins = format!("(on_board no) {IN_LEFT}");
        let top = block("a", "c.kicad_sch", "0 0", &pins) + &placed("0 5", &[("", "T1")]);
        let m = tree(&top, &[("c.kicad_sch", &child)]).unwrap();
        assert_eq!(named(&m), "/a/IN: T1.1");
    }

    /// KiCad 6 keeps every reference in the top file, without the root uuid.
    #[test]
    fn kicad_6_references_come_from_the_top_file() {
        let child = symbol("T", "X9", "0 0 0", "(uuid \"s\")");
        let files = [("c.kicad_sch", &*child)];
        let row = |path: &str, r: &str, value: &str| {
            format!("(path \"{path}\" (reference \"{r}\") (unit 1) (value \"{value}\"))")
        };
        let rows = row("/a/s", "A1", "1k") + &row("/b/s", "B1", "2k");
        let top = block("a", "c.kicad_sch", "0 0", "")
            + &block("b", "c.kicad_sch", "30 0", "")
            + &format!("(symbol_instances {rows})");
        let m = tree(&top, &files).unwrap();
        let parts: Vec<String> = m
            .components
            .iter()
            .map(|(r, c)| format!("{} {}", r.0, c.value))
            .collect();
        assert_eq!(parts, ["A1 1k", "B1 2k"]);
    }

    #[test]
    fn broken_hierarchies_are_refused() {
        let a = |pins: &str| block("a", "c.kicad_sch", "0 0", pins);
        let good = placed("0 0", &[("/a", "A1")]);
        let port = format!("{good}(hierarchical_label \"IN\" (at 0 0 0))");
        let to_top = block("t", "top.kicad_sch", "0 0", "");
        let to_self = block("s", "c.kicad_sch", "0 0", "");
        let power = |at: &str, net: &str| {
            symbol("PWR", "#PWR1", at, "")
                .replace("\"Value\" \"PWR\"", &format!("\"Value\" \"{net}\""))
        };
        // The child ties IN to K, the top wires IN to J, and K is used above.
        let two_powers = a(IN_LEFT) + &power("0 5 0", "J") + &power("60 60 0", "K");
        // A net named IN and J beside the unnamed net of pin IN.
        let clash = a(IN_LEFT) + "(label \"IN\" (at 60 60 0))" + &power("60 60 0", "J");
        for (top, child, what) in [
            (block("a", "d.kicad_sch", "0 0", ""), "", "line 10: sheet `a`: cannot read `d.kicad_sch`"),
            (block("a", "${D}/c.kicad_sch", "0 0", ""), "", "text variable in its file name"),
            (a(""), &*to_self, "in sheet `/a/` (c.kicad_sch): line 10: sheet `s` uses `c.kicad_sch`, which contains this sheet"),
            (a(""), &to_top, "sheet `t` uses `top.kicad_sch`, which contains this sheet"),
            (a(""), "(bus (pts (xy 0 0) (xy 1 0)))", "in sheet `/a/` (c.kicad_sch): line 10: buses"),
            (a("(pin \"D[0..7]\" input (at 0 5 180))"), "", "bus label"),
            (a(""), &placed("0 0", &[("/other", "A1")]), "symbol `X9` has no reference for this sheet: its `(instances …)` has no path `/root/a`"),
            (a("") + &placed("50 50", &[("", "A1")]), &good, "`A1` (unit 1) is used by more than one symbol"),
            (a("") + &a(""), "", "two sheets here are named `a`"),
            (a("(pin \"IN\" input (at 3 5 180))"), "", "off the left edge"),
            (a("(pin \"IN\" input (at 0 5))"), "", "has angle ``"),
            (two_powers, &format!("{port}{}", power("0 0 0", "K")), "the global names `J` and `K` meet only through a sheet pin"),
            (clash, &port, "sheet pin `IN` at (0, 5) is on a net without a name"),
        ] {
            let e = tree(&top, &[("c.kicad_sch", child)]).unwrap_err();
            assert!(e.contains(what), "{what}: {e}");
        }
    }

    /// Names drawn on one wire of any sheet are tied everywhere, so a sheet
    /// pin does not bring them together. tests/fixtures/schematic/globals.*
    /// has KiCad's view of the same cases.
    #[test]
    fn global_names_tied_on_a_sheet_may_meet_at_a_sheet_pin() {
        let named_by = |kind: &str, name: &str, at: &str| match kind {
            "power" => symbol("PWR", "#PWR1", &format!("{at} 0"), "")
                .replace("\"Value\" \"PWR\"", &format!("\"Value\" \"{name}\"")),
            _ => format!("(global_label \"{name}\" (at {at} 0))"),
        };
        for (first, second) in [("power", "label"), ("power", "power"), ("label", "label")] {
            for other in ["AAA_VDD", "MCU_VDD", "ZZZ_VDD"] {
                let (x, y) = (
                    |at: &str| named_by(first, "+3V3", at),
                    |at: &str| named_by(second, other, at),
                );
                let mcu = placed("0 0", &[("/a", "M1")])
                    + "(hierarchical_label \"IN\" (at 0 0 0))"
                    + &x("0 0");
                let sens = placed("0 0", &[("/b", "S1")]) + &x("0 0");
                let tie = placed("0 0", &[("/c", "Q1")]) + &x("0 0") + &y("0 0");
                let files = [
                    ("c.kicad_sch", &*mcu),
                    ("sens.kicad_sch", &sens),
                    ("tie.kicad_sch", &tie),
                ];
                let top = block("a", "c.kicad_sch", "0 0", IN_LEFT)
                    + &block("b", "sens.kicad_sch", "30 0", "")
                    + &placed("0 5", &[("", "T1")])
                    + &placed("90 90", &[("", "T2")])
                    + &y("90 90")
                    + &y("0 5");
                let pins = |m: SchematicNetlist| {
                    assert_eq!(m.nets.len(), 1, "{first} {second} {other}: {:?}", m.nets);
                    super::super::join_pins(&m.nets[0].pins)
                };
                let here = tree(&(top.clone() + &x("0 5")), &files).unwrap();
                assert_eq!(pins(here), "M1.1, S1.1, T1.1, T2.1");
                let third = top.clone() + &block("c", "tie.kicad_sch", "60 0", "");
                let third = tree(&third, &files).unwrap();
                assert_eq!(pins(third), "M1.1, Q1.1, S1.1, T1.1, T2.1");
                // Without a tie they meet only at the pin.
                let e = tree(&top, &files).unwrap_err();
                assert!(e.contains("meet only through a sheet pin"), "{e}");
            }
        }
    }

    /// Windows projects store `\\`; two spellings of a path are one file.
    #[test]
    fn a_child_file_is_read_once_however_it_is_spelled() {
        let dir = std::env::temp_dir().join(format!("cohdl-sch-spelling-{}", std::process::id()));
        for sub in ["sub", "other"] {
            std::fs::create_dir_all(dir.join(sub)).unwrap();
        }
        let uses = [("/a", "A1"), ("/b", "B1"), ("/c", "C1")];
        std::fs::write(dir.join("sub/c.kicad_sch"), sheet(&placed("0 0", &uses))).unwrap();
        let top = block("a", "sub/c.kicad_sch", "0 0", "")
            + &block("b", "other/../sub/c.kicad_sch", "30 0", "")
            + &block("c", "sub\\\\c.kicad_sch", "60 0", "");
        let reads = std::cell::Cell::new(0);
        let m = read_design(&dir.join("top.kicad_sch"), &sheet(&top), &|path| {
            reads.set(reads.get() + 1);
            super::super::read_text(path)
        });
        std::fs::remove_dir_all(&dir).unwrap();
        let refs: Vec<String> = m.unwrap().components.into_keys().map(|r| r.0).collect();
        assert_eq!(refs, ["A1", "B1", "C1"]);
        assert_eq!(reads.get(), 1);
    }

    /// Each file uses the next one twice: a thousand million sheets.
    #[test]
    fn an_exploding_hierarchy_stops() {
        let files: Vec<(String, String)> = (1..=30)
            .map(|n| {
                let next = format!("f{}.kicad_sch", n + 1);
                let body = match n {
                    30 => String::new(),
                    _ => block("a", &next, "0 0", "") + &block("b", &next, "30 0", ""),
                };
                (format!("f{n}.kicad_sch"), body)
            })
            .collect();
        let files: Vec<(&str, &str)> = files.iter().map(|(n, b)| (&**n, &**b)).collect();
        let e = tree(&block("a", "f1.kicad_sch", "0 0", ""), &files).unwrap_err();
        assert!(e.contains("more than 1000 sheets"), "{e}");
    }

    /// KiCad leaves the wire open here, as it does with a connectable pin.
    #[test]
    fn a_label_on_an_unconnectable_pin_does_not_reach_the_wire() {
        let pin = "(pin no_connect line (at 0 0 0) (name \"n\") (number \"1\"))";
        let library = format!("(lib_symbols (symbol \"N\" (symbol \"N_1_1\" {pin}))");
        let body = points(&["0 0", "20 0"]) + ACROSS + &symbol("N", "U1", "5 0 0", "");
        let text = sheet(&(body + "(label \"M\" (at 5 0 0))(label \"M\" (at 20 0 0))"));
        let m = parse(&text.replace("(lib_symbols", &library)).unwrap();
        assert!(m.nets.iter().all(|n| !n.is_connection()), "{:?}", m.nets);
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
