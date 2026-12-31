//! Schematic equivalence: `cohdl check-schematic` (docs/schematic_equiv.md).
//!
//! Both sides reduce to one neutral connectivity model, [`SchematicNetlist`]:
//! the CoHDL design through [`design::project`], an EDA file through a
//! [`SchematicFormat`] backend. [`compare::compare`] then diffs two models and
//! knows nothing about either source.
//!
//! **Adding an EDA** takes one module implementing [`SchematicFormat`], one
//! entry in [`FORMATS`], and a section in docs/schematic_equiv.md. A backend
//! must return the connectivity its own EDA would netlist, or an error naming
//! the construct it does not support. It must never guess.

pub mod compare;
pub mod design;
pub mod inventory;
pub mod kicad_net;
pub mod kicad_sch;
pub mod sexpr;
pub mod value;

use std::cmp::Ordering;
use std::collections::{BTreeMap, BTreeSet};
use std::path::Path;

/// A reference designator, ordered naturally (`C2` before `C10`).
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct RefDes(pub String);

impl Ord for RefDes {
    fn cmp(&self, other: &Self) -> Ordering {
        let key = |r: &RefDes| crate::emit::designator_sort_key(&r.0);
        // The raw text breaks ties: foreign references such as `U1A` and
        // `U1B` share a natural key but are different components.
        key(self)
            .cmp(&key(other))
            .then_with(|| self.0.cmp(&other.0))
    }
}

impl PartialOrd for RefDes {
    fn partial_cmp(&self, other: &Self) -> Option<Ordering> {
        Some(self.cmp(other))
    }
}

/// One physical pin: `(reference designator, pin number)`, naturally ordered.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct PinRef {
    pub refdes: RefDes,
    pub pin: String,
}

impl PinRef {
    pub fn new(refdes: &str, pin: &str) -> Self {
        PinRef {
            refdes: RefDes(refdes.to_string()),
            pin: pin.to_string(),
        }
    }
}

impl Ord for PinRef {
    fn cmp(&self, other: &Self) -> Ordering {
        let key = |p: &PinRef| crate::emit::kicad::pin_sort_key(&p.pin);
        self.refdes
            .cmp(&other.refdes)
            .then_with(|| key(self).cmp(&key(other)))
            .then_with(|| self.pin.cmp(&other.pin))
    }
}

impl PartialOrd for PinRef {
    fn partial_cmp(&self, other: &Self) -> Option<Ordering> {
        Some(self.cmp(other))
    }
}

impl std::fmt::Display for PinRef {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        write!(f, "{}.{}", self.refdes.0, self.pin)
    }
}

#[derive(Debug, Clone, Default, PartialEq, Eq)]
pub struct Component {
    pub value: String,
    /// The design side's bound MPN, when `value` is only a device name. A
    /// schematic value with exactly this text is accepted too. Never set for
    /// a quantity, so an MPN cannot excuse a wrong one.
    pub mpn_as_value: Option<String>,
    /// Informational fields (footprint, MPN, …). Never compared: footprint
    /// and library names are not commensurable between tools.
    pub attributes: BTreeMap<String, String>,
    /// Every physical pin number the source declares for this component.
    /// Empty when the source format does not list unconnected pins.
    pub pins: BTreeSet<String>,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Net {
    /// For reports only: equivalence is the pin partition, never the names.
    pub name: String,
    pub pins: BTreeSet<PinRef>,
}

impl Net {
    /// A net connects something only when it holds at least two pins.
    pub fn is_connection(&self) -> bool {
        self.pins.len() >= 2
    }
}

/// The neutral connectivity model. Built only by [`SchematicNetlist::assemble`],
/// so each pin is on at most one net.
#[derive(Debug, Clone, Default, PartialEq, Eq)]
pub struct SchematicNetlist {
    pub components: BTreeMap<RefDes, Component>,
    /// Sorted by smallest pin. A net with one pin is kept for its name.
    pub nets: Vec<Net>,
    /// Pins explicitly marked as not connected.
    pub no_connects: BTreeSet<PinRef>,
    /// Pins the symbol itself declares unconnectable (KiCad's electrical type
    /// `no_connect`). Nobody marked them, so they are not in `no_connects`
    /// unless they also carry a marker the source can show.
    pub unconnectable: BTreeSet<PinRef>,
    /// Reader findings that do not stop the comparison but explain likely
    /// mistakes, e.g. a pin lying on a wire it does not connect to.
    pub warnings: Vec<String>,
}

impl SchematicNetlist {
    /// Build the model from raw nets, in which a source may list one physical
    /// pin more than once (a multi-unit symbol draws its common pins on every
    /// unit). Copies on two different connections are an error, because the
    /// physical pin would short nets the source keeps apart.
    pub fn assemble(
        components: BTreeMap<RefDes, Component>,
        raw_nets: Vec<Net>,
        no_connects: BTreeSet<PinRef>,
        mut warnings: Vec<String>,
    ) -> Result<Self, SchematicError> {
        let mut raw_nets: Vec<Net> = raw_nets
            .into_iter()
            .filter(|n| !n.pins.is_empty())
            .collect();
        // Connections first, so a pin's connected copy wins over a bare one.
        raw_nets.sort_by(|a, b| {
            (!a.is_connection(), &a.pins, &a.name).cmp(&(!b.is_connection(), &b.pins, &b.name))
        });
        let mut owner: BTreeMap<PinRef, usize> = BTreeMap::new();
        let mut nets: Vec<Net> = Vec::new();
        let mut half_wired: BTreeSet<PinRef> = BTreeSet::new();
        for net in raw_nets {
            if let Some((pin, &first)) = net
                .pins
                .iter()
                .find_map(|p| owner.get(p).map(|first| (p, first)))
            {
                if net.is_connection() {
                    return Err(SchematicError::new(format!(
                        "pin {pin} is drawn more than once and its copies are on different nets, `{}` ({}) and `{}` ({}); connect the copies to each other",
                        nets[first].name,
                        join_pins(&nets[first].pins),
                        net.name,
                        join_pins(&net.pins),
                    )));
                }
                if nets[first].is_connection() {
                    half_wired.insert(pin.clone());
                }
                continue;
            }
            for pin in &net.pins {
                owner.insert(pin.clone(), nets.len());
            }
            nets.push(net);
        }
        if !half_wired.is_empty() {
            warnings.push(format!(
                "drawn more than once with only some copies connected (compared as connected): {}",
                join_pins(&half_wired)
            ));
        }
        nets.sort_by(|a, b| a.pins.cmp(&b.pins));
        Ok(SchematicNetlist {
            components,
            nets,
            no_connects,
            unconnectable: BTreeSet::new(),
            warnings,
        })
    }
}

/// `C1.1, C2.1, U1.3`.
pub fn join_pins<'a>(pins: impl IntoIterator<Item = &'a PinRef>) -> String {
    pins.into_iter()
        .map(PinRef::to_string)
        .collect::<Vec<_>>()
        .join(", ")
}

/// A file that cannot be read as a schematic, or uses something the backend
/// refuses to interpret. Always an exit-2 condition, never a difference.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct SchematicError(String);

impl SchematicError {
    pub fn new(message: impl Into<String>) -> Self {
        SchematicError(message.into())
    }
}

impl std::fmt::Display for SchematicError {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        f.write_str(&self.0)
    }
}

impl std::error::Error for SchematicError {}

/// An EDA backend: reads one file format into the neutral model.
pub trait SchematicFormat: Sync {
    /// The `--format` spelling.
    fn id(&self) -> &'static str;
    /// One line for error messages.
    fn description(&self) -> &'static str;
    /// Lower-case extensions, without the dot, that `--format auto` maps here.
    /// No two formats may claim the same one.
    fn extensions(&self) -> &'static [&'static str];
    fn read(&self, path: &Path) -> Result<SchematicNetlist, SchematicError>;
}

/// Every known backend, in listing order.
pub static FORMATS: &[&dyn SchematicFormat] = &[&kicad_sch::KicadSch, &kicad_net::KicadNet];

fn format_list() -> String {
    FORMATS
        .iter()
        .map(|f| {
            let extensions: Vec<String> = f.extensions().iter().map(|e| format!(".{e}")).collect();
            format!(
                "\n    {:<10} {} ({})",
                f.id(),
                f.description(),
                extensions.join(", ")
            )
        })
        .collect()
}

/// Look up a `--format` value. `auto` is `Ok(None)`.
pub fn format_by_id(id: &str) -> Result<Option<&'static dyn SchematicFormat>, SchematicError> {
    if id == "auto" {
        return Ok(None);
    }
    match FORMATS.iter().find(|f| f.id() == id) {
        Some(format) => Ok(Some(*format)),
        None => Err(SchematicError::new(format!(
            "unknown schematic format `{id}`; available formats:\n    auto       choose by file extension{}",
            format_list()
        ))),
    }
}

/// Choose a backend by file extension.
pub fn detect_format(path: &Path) -> Result<&'static dyn SchematicFormat, SchematicError> {
    let extension = path
        .extension()
        .and_then(|e| e.to_str())
        .unwrap_or("")
        .to_ascii_lowercase();
    FORMATS
        .iter()
        .find(|f| f.extensions().contains(&extension.as_str()))
        .copied()
        .ok_or_else(|| {
            SchematicError::new(format!(
                "cannot tell the schematic format of `{}` from its extension; pass --format with one of:{}",
                path.display(),
                format_list()
            ))
        })
}

/// Read a UTF-8 text file; the shared first step of the text backends.
pub(crate) fn read_text(path: &Path) -> Result<String, SchematicError> {
    std::fs::read_to_string(path)
        .map_err(|e| SchematicError::new(format!("cannot read `{}`: {}", path.display(), e)))
}

#[cfg(test)]
mod tests {
    use super::*;

    fn net(name: &str, pins: &[&str]) -> Net {
        Net {
            name: name.to_string(),
            pins: pins
                .iter()
                .map(|p| {
                    let (r, n) = p.split_once('.').unwrap();
                    PinRef::new(r, n)
                })
                .collect(),
        }
    }

    #[test]
    fn natural_order_never_conflates_foreign_references() {
        let mut refs: Vec<RefDes> = ["U1B", "C10", "C2", "U1A", "U1"]
            .iter()
            .map(|r| RefDes(r.to_string()))
            .collect();
        refs.sort();
        refs.dedup();
        let names: Vec<&str> = refs.iter().map(|r| r.0.as_str()).collect();
        assert_eq!(names, ["C2", "C10", "U1A", "U1B", "U1"]);
        assert_ne!(PinRef::new("U1", "01"), PinRef::new("U1", "1"));
    }

    #[test]
    fn a_repeated_pin_takes_its_connected_copy() {
        let m = SchematicNetlist::assemble(
            BTreeMap::new(),
            vec![net("a", &["U1.9"]), net("b", &["U1.9", "C1.1"])],
            BTreeSet::new(),
            Vec::new(),
        )
        .unwrap();
        assert_eq!(m.nets, vec![net("b", &["U1.9", "C1.1"])]);
        assert!(m.warnings[0].contains("U1.9"));
    }

    #[test]
    fn a_repeated_pin_on_two_connections_is_an_error() {
        let e = SchematicNetlist::assemble(
            BTreeMap::new(),
            vec![net("a", &["U1.9", "C2.1"]), net("b", &["U1.9", "C1.1"])],
            BTreeSet::new(),
            Vec::new(),
        )
        .unwrap_err()
        .to_string();
        assert!(
            e.contains("U1.9") && e.contains("`a`") && e.contains("`b`"),
            "{e}"
        );
    }

    #[test]
    fn registry_is_consistent() {
        let mut ids = BTreeSet::new();
        let mut extensions = BTreeSet::new();
        for f in FORMATS {
            assert!(f.id() != "auto" && ids.insert(f.id()));
            for e in f.extensions() {
                assert!(extensions.insert(*e), "{e} claimed twice");
                let path = format!("x.{}", e.to_ascii_uppercase());
                assert_eq!(detect_format(Path::new(&path)).unwrap().id(), f.id());
            }
        }
        assert!(format_by_id("auto").unwrap().is_none());
        let e = format_by_id("altium").err().unwrap().to_string();
        assert!(FORMATS.iter().all(|f| e.contains(f.id())), "{e}");
        assert!(detect_format(Path::new("x.txt")).is_err());
    }
}
