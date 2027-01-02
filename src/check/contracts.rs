//! Contract clauses (RFC-036 draft — prototype, no Accepted RFC).
//!
//! `requires` / `ensures` / `theorem` / `quantity` clauses in `device`,
//! `subdesign` and `design` bodies. This pass RESOLVES and TYPE-CHECKS them;
//! it proves nothing. Clauses are metadata: nothing here feeds expansion,
//! designators, the netlist or the BOM — the only consumer is the separate
//! `<name>-contracts.json` artifact (`emit::contracts`), which re-uses
//! `resolve_path`/`type_of` so the checker and the emitter cannot disagree.
//!
//! Unit discipline: every value carries a dimension over the base set
//! (V, A, s, mm, C, %); the eleven RFC-001 unit types are named points in
//! that space (Resistance = V/A, Capacitance = A·s/V, …). Products and
//! quotients form new dimensions; `+ - == < in` demand equal dimensions —
//! a mismatch is the existing unit-mismatch code E110, naming expected vs.
//! found, exactly as everywhere else in the language.

use crate::ast::*;
use crate::diag::{Diagnostic, Diagnostics};
use crate::resolve::World;
use crate::span::Span;
use crate::units::{UnitType, ALL_UNIT_TYPES};
use std::collections::{BTreeMap, BTreeSet};

/// Exponents over (V, A, s, mm, C, %).
pub type Dims = [i8; 6];

const BASE: [&str; 6] = ["V", "A", "s", "mm", "C", "%"];

pub fn unit_dims(u: UnitType) -> Dims {
    match u {
        UnitType::Voltage => [1, 0, 0, 0, 0, 0],
        UnitType::Current => [0, 1, 0, 0, 0, 0],
        UnitType::Resistance => [1, -1, 0, 0, 0, 0],
        UnitType::Capacitance => [-1, 1, 1, 0, 0, 0],
        UnitType::Inductance => [1, -1, 1, 0, 0, 0],
        UnitType::Frequency => [0, 0, -1, 0, 0, 0],
        UnitType::Time => [0, 0, 1, 0, 0, 0],
        UnitType::Power => [1, 1, 0, 0, 0, 0],
        UnitType::Length => [0, 0, 0, 1, 0, 0],
        UnitType::Temperature => [0, 0, 0, 0, 1, 0],
        UnitType::Tolerance => [0, 0, 0, 0, 0, 1],
    }
}

/// The value kind of a clause sub-expression.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum CTy {
    Bool,
    Dim(Dims),
    /// A net level / drive value in a `sequence` (`low`, `high`, `float`).
    Level,
}

impl CTy {
    pub fn unit(u: UnitType) -> CTy {
        CTy::Dim(unit_dims(u))
    }
    pub const NUMBER: CTy = CTy::Dim([0; 6]);
}

/// How a kind reads in diagnostics and in contracts.json: a named unit type
/// when the dimension is one, `Number` when dimensionless, `Bool`, else the
/// base-unit product (`V*A^-1*s`).
pub fn cty_name(t: CTy) -> String {
    match t {
        CTy::Bool => "Bool".to_string(),
        CTy::Level => "Level".to_string(),
        CTy::Dim(d) if d == [0; 6] => "Number".to_string(),
        CTy::Dim(d) => {
            if let Some(u) = ALL_UNIT_TYPES.iter().find(|u| unit_dims(**u) == d) {
                return u.type_name().to_string();
            }
            let mut parts = Vec::new();
            for (i, e) in d.iter().enumerate() {
                match e {
                    0 => {}
                    1 => parts.push(BASE[i].to_string()),
                    e => parts.push(format!("{}^{}", BASE[i], e)),
                }
            }
            parts.join("*")
        }
    }
}

/// Which declaration a clause belongs to.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum DeclKind {
    Device,
    Subdesign,
    Design,
}

impl DeclKind {
    pub fn name(self) -> &'static str {
        match self {
            DeclKind::Device => "device",
            DeclKind::Subdesign => "subdesign",
            DeclKind::Design => "design",
        }
    }
}

/// The physical quantities a pin / port / net exposes.
const PIN_PROPS: [(&str, UnitType); 3] = [
    ("voltage", UnitType::Voltage),
    ("current", UnitType::Current),
    ("resistance", UnitType::Resistance),
];

fn pin_prop(name: &str) -> Option<UnitType> {
    PIN_PROPS.iter().find(|(n, _)| *n == name).map(|(_, u)| *u)
}

fn pin_props_list() -> String {
    PIN_PROPS
        .iter()
        .map(|(n, _)| format!("`{n}`"))
        .collect::<Vec<_>>()
        .join(", ")
}

/// What a dotted reference resolved to. Paths are fq declaration keys.
#[derive(Debug, Clone, PartialEq, Eq)]
pub enum Target {
    /// `PIN.prop` on the device itself, or `INST.PIN.prop` through an
    /// instance (`via` = instance name, `decl` = its device).
    Pin {
        via: Option<String>,
        decl: String,
        pin: String,
        prop: String,
    },
    /// `PORT.prop` of the enclosing subdesign, or `USE.PORT.prop`.
    Port {
        via: Option<String>,
        decl: String,
        port: String,
        prop: String,
    },
    /// `NET.prop` — a named net in the enclosing body.
    Net { net: String, prop: String },
    /// A device spec field (`resistance`, or `r37.resistance`).
    Spec {
        via: Option<String>,
        decl: String,
        field: String,
    },
    /// A device generic unit parameter used by name inside the device.
    Generic { decl: String, name: String },
    /// A device-declared `quantity`.
    Quantity {
        via: Option<String>,
        decl: String,
        name: String,
    },
    /// A clause cited by name (a proposition).
    Clause {
        via: Option<String>,
        decl_kind: DeclKind,
        decl: String,
        kind: ClauseKind,
        name: String,
    },
    /// A quantifier variable or quantity parameter.
    Bound { name: String },
    /// A `low` / `high` / `float` literal (sequence scope).
    Level { value: LevelLit },
    /// A sequence item by name: `input`/`rail`/`soft`/`controller`.
    SeqItem { kind: &'static str, name: String },
    /// `NET.level` / `NET.drive` of a net a controller drives.
    SeqNet { net: String, prop: String },
}

/// Quantifier variables and quantity parameters in scope, innermost last.
pub type Env = Vec<(String, CTy)>;

/// What a sequence's guards and invariants may name.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
enum SeqKind {
    Input,
    Rail,
    Soft,
    Controller,
}

impl SeqKind {
    fn name(self) -> &'static str {
        match self {
            SeqKind::Input => "input",
            SeqKind::Rail => "rail",
            SeqKind::Soft => "soft",
            SeqKind::Controller => "controller",
        }
    }
}

#[derive(Debug, Clone, Default)]
pub struct SeqInfo {
    /// item name → (kind, item index)
    names: BTreeMap<String, (SeqKind, usize)>,
    /// driven net → index of the controller item that drives it
    driven: BTreeMap<String, usize>,
    /// Only items with index < limit are visible (guards see the items
    /// above them); `usize::MAX` for assumptions and invariants.
    limit: usize,
}

impl SeqInfo {
    /// The model's names, as declared (item order). Duplicates and other
    /// model mistakes are reported by `check_sequence`.
    pub fn of(seq: &SequenceBlock) -> SeqInfo {
        let mut info = SeqInfo {
            limit: usize::MAX,
            ..Default::default()
        };
        for (i, it) in seq.items.iter().enumerate() {
            let (name, kind) = match it {
                SeqItem::Input { net, .. } => (net, SeqKind::Input),
                SeqItem::Rail { net, .. } => (net, SeqKind::Rail),
                SeqItem::Soft { net, .. } => (net, SeqKind::Soft),
                SeqItem::Controller { inst, drives, .. } => {
                    for d in drives {
                        info.driven.entry(d.name.clone()).or_insert(i);
                    }
                    (inst, SeqKind::Controller)
                }
                _ => continue,
            };
            info.names.entry(name.name.clone()).or_insert((kind, i));
        }
        info
    }

    pub fn with_limit(&self, limit: usize) -> SeqInfo {
        SeqInfo {
            limit,
            ..self.clone()
        }
    }
}

/// One instance-like binding in a subdesign/design body.
#[derive(Debug, Clone)]
enum Local {
    /// `inst NAME: T` → the device key (via a part when T is a part).
    Inst {
        device: String,
        part: Option<String>,
        array: bool,
    },
    /// `subdesign NAME: T`.
    Use { subdesign: String, array: bool },
}

/// One own clause: kind, declared unit (quantities), parameter units.
type ClauseInfo = (ClauseKind, Option<UnitType>, Vec<UnitType>);

/// The names visible to a declaration's clauses.
pub struct Scope<'w> {
    world: &'w World,
    pub kind: DeclKind,
    /// fq key (bare name for designs).
    pub path: String,
    /// Own clauses by name.
    clauses: BTreeMap<String, ClauseInfo>,
    /// `Some` inside a `sequence` block: only the model's names resolve.
    seq: Option<SeqInfo>,
    // device
    device: Option<&'w DeviceDef>,
    // subdesign/design
    ports: BTreeSet<String>,
    locals: BTreeMap<String, Local>,
    nets: BTreeSet<String>,
}

/// The device behind an instance type: a device key directly, or a part's.
fn device_of(world: &World, ty: &str) -> Option<String> {
    if world.devices.contains_key(ty) {
        return Some(ty.to_string());
    }
    world
        .parts
        .get(ty)
        .map(|p| p.device.name.name.clone())
        .filter(|d| world.devices.contains_key(d))
}

/// A device's clause table.
fn clause_table<'a>(clauses: impl IntoIterator<Item = &'a Clause>) -> BTreeMap<String, ClauseInfo> {
    let mut out = BTreeMap::new();
    for c in clauses {
        out.entry(c.name.name.clone()).or_insert((
            c.kind,
            c.ty.as_ref().map(|t| t.unit),
            c.params.iter().map(|p| p.ty.unit).collect(),
        ));
    }
    out
}

fn body_clauses(body: &[Stmt]) -> Vec<&Clause> {
    body.iter()
        .filter_map(|s| match s {
            Stmt::Clause(c) => Some(c),
            _ => None,
        })
        .collect()
}

/// A device spec field's unit type (base + variant blocks; the first
/// declaration wins — validation elsewhere rejects real conflicts).
fn spec_type(dev: &DeviceDef, field: &str) -> Option<UnitType> {
    for block in &dev.spec_blocks {
        for f in &block.fields {
            if f.name.name == field {
                return match &f.value {
                    SpecValue::Lit(v, _) => Some(v.unit),
                    SpecValue::GenericRef(g) => generic_unit(dev, &g.name),
                };
            }
        }
    }
    None
}

fn generic_unit(dev: &DeviceDef, name: &str) -> Option<UnitType> {
    dev.generics
        .iter()
        .find(|g| g.name.name == name)
        .and_then(|g| match &g.bound {
            GenericBound::Unit(u) => Some(u.unit),
            _ => None,
        })
}

fn has_pin(dev: &DeviceDef, pin: &str) -> bool {
    dev.pin_blocks
        .iter()
        .any(|b| b.pins.iter().any(|p| p.name.name == pin))
}

fn pin_names(dev: &DeviceDef) -> Vec<String> {
    let mut v: Vec<String> = dev
        .pin_blocks
        .iter()
        .flat_map(|b| b.pins.iter().map(|p| p.name.name.clone()))
        .collect::<BTreeSet<_>>()
        .into_iter()
        .collect();
    v.truncate(12);
    v
}

impl<'w> Scope<'w> {
    pub fn device(world: &'w World, path: &str, dev: &'w DeviceDef) -> Scope<'w> {
        Scope {
            world,
            kind: DeclKind::Device,
            path: path.to_string(),
            clauses: clause_table(&dev.clauses),
            seq: None,
            device: Some(dev),
            ports: BTreeSet::new(),
            locals: BTreeMap::new(),
            nets: BTreeSet::new(),
        }
    }

    pub fn part(world: &'w World, path: &str, dev: &'w DeviceDef) -> Scope<'w> {
        let mut scope = Self::device(world, &world.parts[path].device.name.name, dev);
        scope.clauses.extend(clause_table(world.part_clauses(path)));
        scope
    }

    fn body(
        world: &'w World,
        kind: DeclKind,
        path: &str,
        ports: &[SubdesignPort],
        body: &[Stmt],
    ) -> Scope<'w> {
        let mut locals = BTreeMap::new();
        let mut nets = BTreeSet::new();
        for s in body {
            match s {
                Stmt::Inst(i) => {
                    if let Some(device) = device_of(world, &i.ty.name.name) {
                        locals.entry(i.name.name.clone()).or_insert(Local::Inst {
                            device,
                            part: world
                                .parts
                                .contains_key(&i.ty.name.name)
                                .then(|| i.ty.name.name.clone()),
                            array: i.array_len.is_some(),
                        });
                    }
                }
                Stmt::SubdesignUse(u) => {
                    if world.subdesigns.contains_key(&u.ty.name.name) {
                        locals.entry(u.name.name.clone()).or_insert(Local::Use {
                            subdesign: u.ty.name.name.clone(),
                            array: u.array_len.is_some(),
                        });
                    }
                }
                Stmt::Net(n) => {
                    if let Some(name) = &n.name {
                        nets.insert(name.name.clone());
                    }
                }
                _ => {}
            }
        }
        let owned: Vec<Clause> = body_clauses(body).into_iter().cloned().collect();
        Scope {
            world,
            kind,
            path: path.to_string(),
            clauses: clause_table(&owned),
            seq: None,
            device: None,
            ports: ports.iter().map(|p| p.name.name.clone()).collect(),
            locals,
            nets,
        }
    }

    pub fn subdesign(world: &'w World, path: &str, sd: &'w SubdesignDef) -> Scope<'w> {
        Scope::body(world, DeclKind::Subdesign, path, &sd.ports, &sd.body)
    }

    pub fn design(world: &'w World, path: &str, d: &'w DesignDef) -> Scope<'w> {
        Scope::body(world, DeclKind::Design, path, &[], &d.body)
    }

    /// The scope of a `sequence` block's guards/invariants: only the model's
    /// own names (items above `info.limit`), driven-net levels and the level
    /// literals resolve.
    pub fn sequence(world: &'w World, path: &str, info: SeqInfo) -> Scope<'w> {
        Scope {
            world,
            kind: DeclKind::Design,
            path: path.to_string(),
            clauses: BTreeMap::new(),
            seq: Some(info),
            device: None,
            ports: BTreeSet::new(),
            locals: BTreeMap::new(),
            nets: BTreeSet::new(),
        }
    }

    /// Contextual graph queries. Existing user quantities keep precedence.
    pub fn resistance_query(&self, env: &Env, path: &[Ident]) -> Option<(&'static str, UnitType)> {
        let [name] = path else { return None };
        if self.seq.is_some()
            || self.clauses.contains_key(&name.name)
            || env.iter().any(|(n, _)| n == &name.name)
        {
            return None;
        }
        match name.name.as_str() {
            "resistance_between" => Some(("resistance_between", UnitType::Resistance)),
            "series_resistance" => Some(("series_resistance", UnitType::Resistance)),
            "resistor_tolerance_between" => {
                Some(("resistor_tolerance_between", UnitType::Tolerance))
            }
            _ => None,
        }
    }

    /// A terminal shares the lexical resolution of a voltage observation,
    /// but denotes the physical net itself. No observation is introduced.
    pub fn terminal(&self, env: &Env, e: &PExpr) -> Option<Target> {
        let mut arg = e;
        while let PExpr::Paren(inner, _) = arg {
            arg = inner;
        }
        let PExpr::Path(path, span) = arg else {
            return None;
        };
        let head = path.first()?;
        if env.iter().any(|(n, _)| n == &head.name) {
            return None;
        }
        let mut segs = path.clone();
        segs.push(Ident {
            name: "voltage".into(),
            span: *span,
        });
        let (mut target, _) = self.resolve_path(&segs).ok()?;
        match &mut target {
            Target::Pin { prop, .. } | Target::Port { prop, .. } | Target::Net { prop, .. } => {
                *prop = "net".into();
                Some(target)
            }
            _ => None,
        }
    }

    /// Resolve a reference with quantifier variables / parameters in scope.
    pub fn resolve_ref(
        &self,
        env: &Env,
        segs: &[Ident],
    ) -> Result<(Target, CTy), (Span, String, Option<String>)> {
        if segs.len() == 1 {
            if let Some((_, t)) = env.iter().rev().find(|(n, _)| *n == segs[0].name) {
                return Ok((
                    Target::Bound {
                        name: segs[0].name.clone(),
                    },
                    *t,
                ));
            }
        }
        match &self.seq {
            Some(info) => self.resolve_seq(info, segs),
            None => self.resolve_path(segs),
        }
    }

    fn resolve_seq(
        &self,
        info: &SeqInfo,
        segs: &[Ident],
    ) -> Result<(Target, CTy), (Span, String, Option<String>)> {
        let head = &segs[0];
        if segs.len() == 1 {
            if let Some(l) = LevelLit::from_keyword(&head.name) {
                return Ok((Target::Level { value: l }, CTy::Level));
            }
        }
        if let Some(prop) = segs.get(1) {
            if let Some(ctrl) = info.driven.get(&head.name) {
                if prop.name != "level" && prop.name != "drive" || segs.len() > 2 {
                    return Err((
                        prop.span,
                        format!(
                            "a driven net exposes `level` and `drive`, found `{}`",
                            prop.name
                        ),
                        None,
                    ));
                }
                if *ctrl >= info.limit {
                    return Err((
                        head.span,
                        format!(
                            "`{}` is driven by a controller declared below this item — a guard sees only the items above it",
                            head.name
                        ),
                        Some("move the controller above the rail whose guard reads this net".to_string()),
                    ));
                }
                return Ok((
                    Target::SeqNet {
                        net: head.name.clone(),
                        prop: prop.name.clone(),
                    },
                    CTy::Level,
                ));
            }
            return Err((
                head.span,
                format!(
                    "`{}` is not a net any controller of this sequence drives",
                    head.name
                ),
                Some(
                    "only nets listed in a controller's `drives` have a `level` / `drive`"
                        .to_string(),
                ),
            ));
        }
        match info.names.get(&head.name) {
            Some((kind, idx)) if *idx < info.limit => Ok((
                Target::SeqItem {
                    kind: kind.name(),
                    name: head.name.clone(),
                },
                CTy::Bool,
            )),
            Some(_) => Err((
                head.span,
                format!(
                    "`{}` is declared below this item — a guard sees only the items above it",
                    head.name
                ),
                Some("sequence items settle top to bottom; reorder the block".to_string()),
            )),
            None => Err((
                head.span,
                format!("`{}` is not an item of this sequence", head.name),
                Some("a sequence names its own inputs, rails and controllers, driven-net `level`/`drive`, and `low`/`high`/`float`".to_string()),
            )),
        }
    }

    /// Parameter units of a resolved quantity target.
    fn quantity_params(&self, t: &Target) -> Option<Vec<UnitType>> {
        let Target::Quantity { decl, name, .. } = t else {
            return None;
        };
        let dev = self.world.devices.get(decl)?;
        let c = dev.clauses.iter().find(|c| &c.name.name == name)?;
        Some(c.params.iter().map(|p| p.ty.unit).collect())
    }

    // The single board may publish closed, parameterless limits to its
    // components. Local pins, ports, instances and nets always take priority.
    fn board_limit(&self, segs: &[Ident]) -> Option<(Target, CTy)> {
        let [design, limit] = segs else {
            return None;
        };
        if self.kind == DeclKind::Design || self.world.designs.len() != 1 {
            return None;
        }
        let board = self.world.designs.get(&design.name)?;
        let q = body_clauses(&board.body).into_iter().find(|q| {
            q.kind == ClauseKind::Quantity && q.name.name == limit.name && q.params.is_empty()
        })?;
        Some((
            Target::Quantity {
                via: None,
                decl: design.name.clone(),
                name: limit.name.clone(),
            },
            CTy::unit(q.ty.as_ref()?.unit),
        ))
    }

    /// Resolve a dotted reference. `Err((span, message, help))` names the
    /// exact failing segment.
    pub fn resolve_path(
        &self,
        segs: &[Ident],
    ) -> Result<(Target, CTy), (Span, String, Option<String>)> {
        let head = &segs[0];
        let fail = |seg: &Ident, msg: String, help: Option<String>| Err((seg.span, msg, help));
        // Own clause / quantity, by bare name.
        if segs.len() == 1 {
            if let Some((kind, ty, _)) = self.clauses.get(&head.name) {
                return Ok(match kind {
                    ClauseKind::Quantity => (
                        Target::Quantity {
                            via: None,
                            decl: self.path.clone(),
                            name: head.name.clone(),
                        },
                        ty.map(CTy::unit).unwrap_or(CTy::NUMBER),
                    ),
                    k => (
                        Target::Clause {
                            via: None,
                            decl_kind: self.kind,
                            decl: self.path.clone(),
                            kind: *k,
                            name: head.name.clone(),
                        },
                        CTy::Bool,
                    ),
                });
            }
        }
        if let Some(dev) = self.device {
            if segs.len() == 1 {
                if let Some(u) = spec_type(dev, &head.name) {
                    return Ok((
                        Target::Spec {
                            via: None,
                            decl: self.path.clone(),
                            field: head.name.clone(),
                        },
                        CTy::unit(u),
                    ));
                }
                if let Some(u) = generic_unit(dev, &head.name) {
                    return Ok((
                        Target::Generic {
                            decl: self.path.clone(),
                            name: head.name.clone(),
                        },
                        CTy::unit(u),
                    ));
                }
            }
            if has_pin(dev, &head.name) {
                return self.pin_prop(None, &self.path, head, &segs[1..]);
            }
            if let Some(limit) = self.board_limit(segs) {
                return Ok(limit);
            }
            return fail(
                head,
                format!(
                    "`{}` is not a pin, spec field, quantity or clause of device `{}`",
                    head.name,
                    crate::resolve::short(&self.path)
                ),
                Some(format!(
                    "a device clause names its own pins (`PIN.voltage`), spec fields, generic unit parameters, quantities and clauses; pins here: {}",
                    pin_names(dev).join(", ")
                )),
            );
        }
        // subdesign / design scope
        if let Some(local) = self.locals.get(&head.name) {
            let (array, label) = match local {
                Local::Inst { array, .. } => (*array, "instance"),
                Local::Use { array, .. } => (*array, "subdesign use site"),
            };
            if array {
                return fail(
                    head,
                    format!(
                        "array-typed {label} `{}` cannot be referenced from a clause in this prototype",
                        head.name
                    ),
                    Some("v0 clauses name single instances only; element references `NAME[i]` are not supported yet".to_string()),
                );
            }
            let Some(next) = segs.get(1) else {
                return fail(
                    head,
                    format!(
                        "`{}` is an {label}, not a value — name one of its pins, fields, quantities or clauses",
                        head.name
                    ),
                    None,
                );
            };
            return match local {
                Local::Inst { device, part, .. } => {
                    self.through_inst(head, device, part.as_deref(), next, &segs[2..])
                }
                Local::Use { subdesign, .. } => self.through_use(head, subdesign, next, &segs[2..]),
            };
        }
        if self.ports.contains(&head.name) {
            return self.port_prop(None, &self.path, head, &segs[1..]);
        }
        if self.nets.contains(&head.name) {
            let Some(prop) = segs.get(1) else {
                return fail(
                    head,
                    format!("`{}` is a net — write `{}.voltage`", head.name, head.name),
                    None,
                );
            };
            if prop.name != "voltage" || segs.len() > 2 {
                return fail(
                    prop,
                    format!("a net exposes only `voltage`, found `{}`", prop.name),
                    None,
                );
            }
            return Ok((
                Target::Net {
                    net: head.name.clone(),
                    prop: "voltage".to_string(),
                },
                CTy::unit(UnitType::Voltage),
            ));
        }
        if let Some(limit) = self.board_limit(segs) {
            return Ok(limit);
        }
        let what = match self.kind {
            DeclKind::Subdesign => "a port, instance, subdesign use site, named net or clause",
            _ => "an instance, subdesign use site, named net or clause",
        };
        fail(
            head,
            format!(
                "`{}` is not {} of {} `{}`",
                head.name,
                what,
                self.kind.name(),
                crate::resolve::short(&self.path)
            ),
            None,
        )
    }

    fn pin_prop(
        &self,
        via: Option<&Ident>,
        decl: &str,
        pin: &Ident,
        rest: &[Ident],
    ) -> Result<(Target, CTy), (Span, String, Option<String>)> {
        let Some(prop) = rest.first() else {
            return Err((
                pin.span,
                format!("`{}` is a pin, not a value — name a property", pin.name),
                Some(format!("pins expose {}", pin_props_list())),
            ));
        };
        let Some(u) = pin_prop(&prop.name).filter(|_| rest.len() == 1) else {
            return Err((
                prop.span,
                format!("`{}` is not a pin property", prop.name),
                Some(format!("pins expose {}", pin_props_list())),
            ));
        };
        Ok((
            Target::Pin {
                via: via.map(|v| v.name.clone()),
                decl: decl.to_string(),
                pin: pin.name.clone(),
                prop: prop.name.clone(),
            },
            CTy::unit(u),
        ))
    }

    fn port_prop(
        &self,
        via: Option<&Ident>,
        decl: &str,
        port: &Ident,
        rest: &[Ident],
    ) -> Result<(Target, CTy), (Span, String, Option<String>)> {
        let Some(prop) = rest.first() else {
            return Err((
                port.span,
                format!("`{}` is a port, not a value — name a property", port.name),
                Some(format!("ports expose {}", pin_props_list())),
            ));
        };
        let Some(u) = pin_prop(&prop.name).filter(|_| rest.len() == 1) else {
            return Err((
                prop.span,
                format!("`{}` is not a port property", prop.name),
                Some(format!("ports expose {}", pin_props_list())),
            ));
        };
        Ok((
            Target::Port {
                via: via.map(|v| v.name.clone()),
                decl: decl.to_string(),
                port: port.name.clone(),
                prop: prop.name.clone(),
            },
            CTy::unit(u),
        ))
    }

    fn through_inst(
        &self,
        inst: &Ident,
        device: &str,
        part: Option<&str>,
        next: &Ident,
        rest: &[Ident],
    ) -> Result<(Target, CTy), (Span, String, Option<String>)> {
        let dev = &self.world.devices[device];
        let attached = part.into_iter().flat_map(|p| self.world.part_clauses(p));
        if let Some(c) = dev
            .clauses
            .iter()
            .chain(attached)
            .find(|c| c.name.name == next.name)
        {
            if let Some(extra) = rest.first() {
                return Err((
                    extra.span,
                    format!(
                        "`{}.{}` is a {} — it has no members",
                        inst.name,
                        next.name,
                        c.kind.keyword()
                    ),
                    None,
                ));
            }
            return Ok(match c.kind {
                ClauseKind::Quantity => (
                    Target::Quantity {
                        via: Some(inst.name.clone()),
                        decl: device.to_string(),
                        name: next.name.clone(),
                    },
                    c.ty.as_ref()
                        .map(|t| CTy::unit(t.unit))
                        .unwrap_or(CTy::NUMBER),
                ),
                k => (
                    Target::Clause {
                        via: Some(inst.name.clone()),
                        decl_kind: DeclKind::Device,
                        decl: device.to_string(),
                        kind: k,
                        name: next.name.clone(),
                    },
                    CTy::Bool,
                ),
            });
        }
        if has_pin(dev, &next.name) {
            return self.pin_prop(Some(inst), device, next, rest);
        }
        if let Some(u) = spec_type(dev, &next.name) {
            if let Some(extra) = rest.first() {
                return Err((
                    extra.span,
                    format!("spec field `{}.{}` has no members", inst.name, next.name),
                    None,
                ));
            }
            return Ok((
                Target::Spec {
                    via: Some(inst.name.clone()),
                    decl: device.to_string(),
                    field: next.name.clone(),
                },
                CTy::unit(u),
            ));
        }
        Err((
            next.span,
            format!(
                "`{}` is not a pin, spec field, quantity or clause of `{}` (device `{}`)",
                next.name,
                inst.name,
                crate::resolve::short(device)
            ),
            Some(format!(
                "pins of `{}`: {}",
                crate::resolve::short(device),
                pin_names(dev).join(", ")
            )),
        ))
    }

    fn through_use(
        &self,
        node: &Ident,
        subdesign: &str,
        next: &Ident,
        rest: &[Ident],
    ) -> Result<(Target, CTy), (Span, String, Option<String>)> {
        let sd = &self.world.subdesigns[subdesign];
        if let Some(c) = body_clauses(&sd.body)
            .into_iter()
            .find(|c| c.name.name == next.name)
        {
            if let Some(extra) = rest.first() {
                return Err((
                    extra.span,
                    format!(
                        "`{}.{}` is a {} — it has no members",
                        node.name,
                        next.name,
                        c.kind.keyword()
                    ),
                    None,
                ));
            }
            return Ok((
                Target::Clause {
                    via: Some(node.name.clone()),
                    decl_kind: DeclKind::Subdesign,
                    decl: subdesign.to_string(),
                    kind: c.kind,
                    name: next.name.clone(),
                },
                CTy::Bool,
            ));
        }
        if sd.ports.iter().any(|p| p.name.name == next.name) {
            return self.port_prop(Some(node), subdesign, next, rest);
        }
        Err((
            next.span,
            format!(
                "`{}` is not a port or clause of subdesign `{}` — a subdesign's internals stay behind its ports (RFC-032)",
                next.name,
                crate::resolve::short(subdesign)
            ),
            Some(format!(
                "ports: {}",
                sd.ports.iter().map(|p| p.name.name.as_str()).collect::<Vec<_>>().join(", ")
            )),
        ))
    }
}

/// The kind of an expression, reporting every resolution/unit/kind error.
/// `None` = an error was already reported for this subtree.
pub fn type_of(scope: &Scope, env: &Env, e: &PExpr, diags: &mut Diagnostics) -> Option<CTy> {
    match e {
        PExpr::Unit(v, _) => Some(CTy::unit(v.unit)),
        PExpr::Number(_, _) => Some(CTy::NUMBER),
        PExpr::Bool(_, _) => Some(CTy::Bool),
        PExpr::Paren(inner, _) => type_of(scope, env, inner, diags),
        PExpr::Path(segs, span) => match scope.resolve_ref(env, segs) {
            Ok((t, ty)) => {
                if scope.quantity_params(&t).is_some_and(|p| !p.is_empty()) {
                    diags.push(Diagnostic::error(
                        "E1507",
                        *span,
                        format!(
                            "quantity `{}` takes parameters — apply it, e.g. `{}(…)`",
                            pexpr_text(e),
                            pexpr_text(e)
                        ),
                    ));
                    return None;
                }
                Some(ty)
            }
            Err((span, msg, help)) => {
                let mut d = Diagnostic::error("E1503", span, msg);
                if let Some(h) = help {
                    d = d.with_help(h);
                }
                diags.push(d);
                None
            }
        },
        PExpr::Call { path, args, span } => {
            if let Some((query, unit)) = scope.resistance_query(env, path) {
                let direct = query != "series_resistance";
                if (direct && args.len() != 2) || (!direct && args.len() < 3) {
                    let count = if direct {
                        "two"
                    } else {
                        "at least three ordered"
                    };
                    diags.push(Diagnostic::error(
                        "E1507",
                        *span,
                        format!("`{query}` takes {count} terminals, found {}", args.len()),
                    ));
                    return None;
                }
                let mut ok = true;
                for arg in args {
                    if scope.terminal(env, arg).is_none() {
                        diags.push(
                            Diagnostic::error(
                                "E1503",
                                arg.span(),
                                "expected a pin, port or named net in a resistance path",
                            )
                            .with_help("use the terminal itself, for example `resistance_between(io.CS, VDD)`"),
                        );
                        ok = false;
                    }
                }
                return ok.then(|| CTy::unit(unit));
            }
            let arg_tys: Vec<Option<CTy>> =
                args.iter().map(|a| type_of(scope, env, a, diags)).collect();
            let (t, ty) = match scope.resolve_ref(env, path) {
                Ok(x) => x,
                Err((span, msg, help)) => {
                    let mut d = Diagnostic::error("E1503", span, msg);
                    if let Some(h) = help {
                        d = d.with_help(h);
                    }
                    diags.push(d);
                    return None;
                }
            };
            let name = path
                .iter()
                .map(|s| s.name.as_str())
                .collect::<Vec<_>>()
                .join(".");
            let Some(params) = scope.quantity_params(&t).filter(|p| !p.is_empty()) else {
                diags.push(Diagnostic::error(
                    "E1507",
                    *span,
                    format!("`{name}` is not a parameterized quantity — it cannot be applied to arguments"),
                ));
                return None;
            };
            if params.len() != args.len() {
                diags.push(Diagnostic::error(
                    "E1507",
                    *span,
                    format!(
                        "quantity `{name}` takes {} argument(s), found {}",
                        params.len(),
                        args.len()
                    ),
                ));
                return None;
            }
            let mut ok = true;
            for ((a, at), p) in args.iter().zip(&arg_tys).zip(&params) {
                let Some(at) = at else {
                    ok = false;
                    continue;
                };
                ok &= expect_value(a, *at, "a quantity argument", diags)
                    && same_unit(CTy::unit(*p), *at, a.span(), &format!("{name}(…)"), diags);
            }
            ok.then_some(ty)
        }
        PExpr::Quant {
            kind,
            var,
            lo,
            hi,
            body,
            ..
        } => {
            let l = type_of(scope, env, lo, diags);
            let h = type_of(scope, env, hi, diags);
            let (l, h) = (l?, h?);
            let what = format!("a bound of `{}`", kind.keyword());
            if !(expect_value(lo, l, &what, diags) & expect_value(hi, h, &what, diags)) {
                return None;
            }
            if !same_unit(l, h, hi.span(), kind.keyword(), diags) {
                return None;
            }
            // A reversed literal domain would make a universal contract
            // vacuously true. Do not evaluate user expressions in the compiler.
            if reversed_literals(lo, hi) {
                diags.push(
                    Diagnostic::error(
                        "E1504",
                        hi.span(),
                        format!(
                            "empty `{}` domain for `{}`: upper bound is below the lower bound",
                            kind.keyword(),
                            var.name
                        ),
                    )
                    .with_secondary(lo.span(), "lower bound"),
                );
            }
            let mut inner = env.clone();
            inner.push((var.name.clone(), l));
            let b = type_of(scope, &inner, body, diags)?;
            expect_bool(body, b, &format!("the body of `{}`", kind.keyword()), diags)
                .then_some(CTy::Bool)
        }
        PExpr::Unary { op, rhs, .. } => {
            let t = type_of(scope, env, rhs, diags)?;
            match op {
                PUnOp::Not => expect_bool(rhs, t, "the operand of `!`", diags).then_some(CTy::Bool),
                PUnOp::Neg => expect_value(rhs, t, "the operand of `-`", diags).then_some(t),
            }
        }
        PExpr::Binary { op, lhs, rhs, .. } => {
            let a = type_of(scope, env, lhs, diags);
            let b = type_of(scope, env, rhs, diags);
            let (a, b) = (a?, b?);
            match op {
                PBinOp::And | PBinOp::Or | PBinOp::Implies => {
                    let what = format!("an operand of `{}`", op.symbol());
                    let ok = expect_bool(lhs, a, &what, diags) & expect_bool(rhs, b, &what, diags);
                    ok.then_some(CTy::Bool)
                }
                PBinOp::Mul | PBinOp::Div => {
                    let what = format!("an operand of `{}`", op.symbol());
                    if !(expect_value(lhs, a, &what, diags) & expect_value(rhs, b, &what, diags)) {
                        return None;
                    }
                    let (CTy::Dim(x), CTy::Dim(y)) = (a, b) else {
                        unreachable!()
                    };
                    if *op == PBinOp::Div && literal(rhs).is_some_and(Literal::is_zero) {
                        diags.push(Diagnostic::error(
                            "E1504",
                            rhs.span(),
                            "a contract cannot divide by a zero literal",
                        ));
                    }
                    let mut out = [0i8; 6];
                    for i in 0..6 {
                        let v = if *op == PBinOp::Mul {
                            x[i].checked_add(y[i])
                        } else {
                            x[i].checked_sub(y[i])
                        };
                        let Some(exponent) = v else {
                            diags.push(Diagnostic::error(
                                "E1504",
                                e.span(),
                                format!(
                                    "contract dimension exponent for `{}` is out of range",
                                    BASE[i]
                                ),
                            ));
                            return None;
                        };
                        out[i] = exponent;
                    }
                    Some(CTy::Dim(out))
                }
                PBinOp::Add | PBinOp::Sub => {
                    let what = format!("an operand of `{}`", op.symbol());
                    if !(expect_value(lhs, a, &what, diags) & expect_value(rhs, b, &what, diags)) {
                        return None;
                    }
                    same_unit(a, b, rhs.span(), op.symbol(), diags).then_some(a)
                }
                PBinOp::Eq | PBinOp::Ne => {
                    if a == b && (a == CTy::Bool || a == CTy::Level) {
                        return Some(CTy::Bool);
                    }
                    let non_value = |t: CTy| t == CTy::Bool || t == CTy::Level;
                    if non_value(a) || non_value(b) {
                        diags.push(Diagnostic::error(
                            "E1504",
                            rhs.span(),
                            format!(
                                "`{}` compares a `{}` with a `{}`",
                                op.symbol(),
                                cty_name(a),
                                cty_name(b)
                            ),
                        ));
                        return None;
                    }
                    same_unit(a, b, rhs.span(), op.symbol(), diags).then_some(CTy::Bool)
                }
                PBinOp::Lt | PBinOp::Le | PBinOp::Gt | PBinOp::Ge => {
                    let what = format!("an operand of `{}`", op.symbol());
                    if !(expect_value(lhs, a, &what, diags) & expect_value(rhs, b, &what, diags)) {
                        return None;
                    }
                    same_unit(a, b, rhs.span(), op.symbol(), diags).then_some(CTy::Bool)
                }
            }
        }
        PExpr::In { value, lo, hi, .. } => {
            let v = type_of(scope, env, value, diags);
            let l = type_of(scope, env, lo, diags);
            let h = type_of(scope, env, hi, diags);
            let (v, l, h) = (v?, l?, h?);
            let ok = expect_value(value, v, "the tested value of `in`", diags)
                & expect_value(lo, l, "a bound of `in`", diags)
                & expect_value(hi, h, "a bound of `in`", diags);
            if !ok {
                return None;
            }
            let ok =
                same_unit(v, l, lo.span(), "in", diags) & same_unit(v, h, hi.span(), "in", diags);
            ok.then_some(CTy::Bool)
        }
    }
}

/// Physical literals use femto-units. Bare decimals can have more than
/// fifteen fractional digits, so compare their normalized digits directly.
#[derive(Clone, Copy)]
enum Literal<'a> {
    Physical(i128),
    /// Sign, integer digits without leading zeros, fractional digits without trailing zeros.
    Decimal(bool, &'a str, &'a str),
}

impl Literal<'_> {
    fn is_zero(self) -> bool {
        matches!(self, Self::Physical(0) | Self::Decimal(_, "", ""))
    }
}

fn literal(mut e: &PExpr) -> Option<Literal<'_>> {
    let mut negative = false;
    loop {
        match e {
            PExpr::Paren(inner, _) => e = inner,
            PExpr::Unary {
                op: PUnOp::Neg,
                rhs,
                ..
            } => {
                negative = !negative;
                e = rhs;
            }
            PExpr::Unit(v, _) => {
                return Some(Literal::Physical(if negative {
                    v.femto.checked_neg()?
                } else {
                    v.femto
                }));
            }
            PExpr::Number(n, _) => {
                let (whole, fraction) = n.split_once('.').unwrap_or((n, ""));
                let whole = whole.trim_start_matches('0');
                let fraction = fraction.trim_end_matches('0');
                let nonzero = !whole.is_empty() || !fraction.is_empty();
                return Some(Literal::Decimal(negative && nonzero, whole, fraction));
            }
            _ => return None,
        }
    }
}

fn reversed_literals(lo: &PExpr, hi: &PExpr) -> bool {
    use Literal::{Decimal, Physical};
    match (literal(lo), literal(hi)) {
        (Some(Physical(a)), Some(Physical(b))) => a > b,
        (Some(Decimal(na, a, fa)), Some(Decimal(nb, b, fb))) => {
            if na != nb {
                return nb;
            }
            // Equal integer digit counts make lexicographic order exact.
            let order = (a.len(), a, fa).cmp(&(b.len(), b, fb));
            if na {
                order.is_lt()
            } else {
                order.is_gt()
            }
        }
        _ => false,
    }
}

fn expect_bool(e: &PExpr, t: CTy, what: &str, diags: &mut Diagnostics) -> bool {
    if t == CTy::Bool {
        return true;
    }
    diags.push(Diagnostic::error(
        "E1504",
        e.span(),
        format!(
            "{what} must be a proposition, found a `{}` value `{}`",
            cty_name(t),
            pexpr_text(e)
        ),
    ));
    false
}

fn expect_value(e: &PExpr, t: CTy, what: &str, diags: &mut Diagnostics) -> bool {
    if matches!(t, CTy::Dim(_)) {
        return true;
    }
    let found = if t == CTy::Bool {
        format!("the proposition `{}`", pexpr_text(e))
    } else {
        format!("the level `{}`", pexpr_text(e))
    };
    diags.push(Diagnostic::error(
        "E1504",
        e.span(),
        format!("{what} must be a unit-typed value, found {found}"),
    ));
    false
}

/// E110 — the language's one unit-mismatch code, expected vs. found.
fn same_unit(expected: CTy, found: CTy, at: Span, op: &str, diags: &mut Diagnostics) -> bool {
    if expected == found {
        return true;
    }
    diags.push(Diagnostic::error(
        "E110",
        at,
        format!(
            "unit mismatch in `{op}`: expected `{}`, found `{}`",
            cty_name(expected),
            cty_name(found)
        ),
    ));
    false
}

// Restrict board limits to arithmetic over constants and other board limits.
// The existing own-reference cycle check therefore covers every new edge.
fn closed_limit(scope: &Scope, expr: &PExpr) -> bool {
    match expr {
        PExpr::Unit(..) | PExpr::Number(..) => true,
        PExpr::Path(path, _) => {
            path.len() == 1
                && matches!(
                    scope.clauses.get(&path[0].name),
                    Some((ClauseKind::Quantity, ..))
                )
        }
        PExpr::Paren(e, _) | PExpr::Unary { rhs: e, .. } => closed_limit(scope, e),
        PExpr::Binary { lhs, rhs, .. } => closed_limit(scope, lhs) && closed_limit(scope, rhs),
        _ => false,
    }
}

/// Check one clause in its scope: kind placement, source rules, and the
/// expression's kind.
fn check_clause(scope: &Scope, c: &Clause, diags: &mut Diagnostics) {
    // Placement (E1501).
    let allowed = match (scope.kind, c.kind) {
        (DeclKind::Device, ClauseKind::Theorem) => false,
        (_, ClauseKind::Quantity) => {
            scope.kind == DeclKind::Device
                || (scope.kind == DeclKind::Design
                    && c.params.is_empty()
                    && closed_limit(scope, &c.expr))
        }
        (DeclKind::Device, _) => true,
        (DeclKind::Subdesign, ClauseKind::Theorem) => false,
        _ => true,
    };
    if !allowed {
        let help = match c.kind {
            ClauseKind::Theorem => "`theorem` states a top-level requirement and is admitted only in a `design`; a device or subdesign guarantee is an `ensures`",
            _ => "`quantity` needs a device body or a parameterless design limit using only constants and other design limits",
        };
        diags.push(
            Diagnostic::error(
                "E1501",
                c.decl_span,
                format!(
                    "`{}` is not admitted in a {} body",
                    c.kind.keyword(),
                    scope.kind.name()
                ),
            )
            .with_help(help),
        );
    }
    // Source rules (E1505): a device `ensures` is a trusted datasheet fact and
    // must say where it comes from; device requirements may also cite their ratings.
    let wants_source = scope.kind == DeclKind::Device && c.kind == ClauseKind::Ensures;
    match (&c.source, wants_source) {
        (Some((source, span)), _) if source.trim().is_empty() => diags.push(
            Diagnostic::error("E1505", *span, "a contract source citation cannot be blank"),
        ),
        (None, true) => diags.push(
            Diagnostic::error(
                "E1505",
                c.decl_span,
                format!(
                    "device `ensures {}` has no `#[source(\"…\")]` — a device guarantee is a trusted datasheet fact and must cite where it comes from",
                    c.name.name
                ),
            )
            .with_help("add e.g. `#[source(\"TI SLUS810N §8.3.4, eq. 2\")]` on the line above"),
        ),
        (Some(_), false) if scope.kind == DeclKind::Device && c.kind == ClauseKind::Requires => {},
        (Some((_, span)), false) => diags.push(Diagnostic::error(
            "E1505",
            *span,
            format!(
                "`#[source]` is only meaningful on a device `ensures` or `requires`, not on a {} `{}`",
                scope.kind.name(),
                c.kind.keyword()
            ),
        )),
        _ => {}
    }
    let mut env: Env = Vec::new();
    let mut seen_params: BTreeSet<&str> = BTreeSet::new();
    for p in &c.params {
        if !seen_params.insert(&p.name.name) {
            diags.push(Diagnostic::error(
                "E1507",
                p.name.span,
                format!(
                    "quantity `{}` declares parameter `{}` twice",
                    c.name.name, p.name.name
                ),
            ));
        }
        env.push((p.name.name.clone(), CTy::unit(p.ty.unit)));
    }
    if !c.params.is_empty() && c.kind != ClauseKind::Quantity {
        diags.push(Diagnostic::error(
            "E1507",
            c.name.span,
            format!(
                "only a `quantity` takes parameters, not `{} {}`",
                c.kind.keyword(),
                c.name.name
            ),
        ));
    }
    let Some(t) = type_of(scope, &env, &c.expr, diags) else {
        return;
    };
    match (c.kind, &c.ty) {
        (ClauseKind::Quantity, Some(ty)) => {
            same_unit(
                CTy::unit(ty.unit),
                t,
                c.expr.span(),
                &format!("quantity {}", c.name.name),
                diags,
            );
        }
        _ => {
            if t != CTy::Bool {
                diags.push(
                    Diagnostic::error(
                        "E1504",
                        c.expr.span(),
                        format!(
                            "`{} {}` must state a proposition, found a `{}` value",
                            c.kind.keyword(),
                            c.name.name,
                            cty_name(t)
                        ),
                    )
                    .with_help("compare it: `… <= 250mA`, `… in lo .. hi`"),
                );
            }
        }
    }
}

/// Duplicate names (E1502) and cyclic own-scope references (E1506) across
/// one declaration's clause set.
fn check_clause_set(
    scope: &Scope,
    clauses: &[&Clause],
    reserved: &BTreeMap<String, &'static str>,
    diags: &mut Diagnostics,
) {
    let mut seen: BTreeMap<&str, &Clause> = BTreeMap::new();
    for c in clauses {
        if let Some(prev) = seen.get(c.name.name.as_str()) {
            diags.push(
                Diagnostic::error(
                    "E1502",
                    c.name.span,
                    format!(
                        "clause name `{}` is already used in {} `{}`",
                        c.name.name,
                        scope.kind.name(),
                        crate::resolve::short(&scope.path)
                    ),
                )
                .with_secondary(prev.name.span, "first declared here"),
            );
            continue;
        }
        if let Some(what) = reserved.get(&c.name.name) {
            diags.push(Diagnostic::error(
                "E1502",
                c.name.span,
                format!(
                    "clause name `{}` collides with the {what} of the same name in {} `{}`",
                    c.name.name,
                    scope.kind.name(),
                    crate::resolve::short(&scope.path)
                ),
            ));
        }
        seen.insert(&c.name.name, c);
    }
    // Own-scope citation graph: clause → own clauses its expression names.
    let mut edges: BTreeMap<&str, Vec<(String, Span)>> = BTreeMap::new();
    for c in clauses {
        let mut refs = Vec::new();
        own_refs(&c.expr, &seen, &mut refs);
        edges.entry(&c.name.name).or_insert(refs);
    }
    let mut reported: BTreeSet<String> = BTreeSet::new();
    for start in edges.keys() {
        let mut path: Vec<String> = vec![start.to_string()];
        let mut on: BTreeSet<String> = path.iter().cloned().collect();
        if let Some(cycle) = find_cycle(&edges, start, &mut path, &mut on) {
            let key = {
                let mut k = cycle.clone();
                k.sort();
                k.join(",")
            };
            if reported.insert(key) {
                let c = seen[cycle[0].as_str()];
                let mut chain = cycle.clone();
                chain.push(cycle[0].clone());
                diags.push(Diagnostic::error(
                    "E1506",
                    c.name.span,
                    format!("cyclic clause reference: {}", chain.join(" → ")),
                ));
            }
        }
    }
}

fn find_cycle(
    edges: &BTreeMap<&str, Vec<(String, Span)>>,
    at: &str,
    path: &mut Vec<String>,
    on: &mut BTreeSet<String>,
) -> Option<Vec<String>> {
    for (next, _) in edges.get(at).map(|v| v.as_slice()).unwrap_or(&[]) {
        if next == &path[0] {
            return Some(path.clone());
        }
        if on.contains(next) || path.len() > 64 {
            continue;
        }
        path.push(next.clone());
        on.insert(next.clone());
        if let Some(c) = find_cycle(edges, next, path, on) {
            return Some(c);
        }
        on.remove(next);
        path.pop();
    }
    None
}

fn own_refs(e: &PExpr, own: &BTreeMap<&str, &Clause>, out: &mut Vec<(String, Span)>) {
    match e {
        PExpr::Path(segs, span) if segs.len() == 1 && own.contains_key(segs[0].name.as_str()) => {
            out.push((segs[0].name.clone(), *span))
        }
        PExpr::Call { path, args, span } => {
            if path.len() == 1 && own.contains_key(path[0].name.as_str()) {
                out.push((path[0].name.clone(), *span));
            }
            for a in args {
                own_refs(a, own, out);
            }
        }
        PExpr::Quant {
            var, lo, hi, body, ..
        } => {
            own_refs(lo, own, out);
            own_refs(hi, own, out);
            // The bound variable shadows a clause of the same name.
            let mut inner = Vec::new();
            own_refs(body, own, &mut inner);
            out.extend(inner.into_iter().filter(|(n, _)| *n != var.name));
        }
        PExpr::Unary { rhs, .. } => own_refs(rhs, own, out),
        PExpr::Paren(inner, _) => own_refs(inner, own, out),
        PExpr::Binary { lhs, rhs, .. } => {
            own_refs(lhs, own, out);
            own_refs(rhs, own, out);
        }
        PExpr::In { value, lo, hi, .. } => {
            own_refs(value, own, out);
            own_refs(lo, own, out);
            own_refs(hi, own, out);
        }
        _ => {}
    }
}

/// Clauses nested anywhere a clause has no slot: `fn` bodies and `for` bodies.
fn reject_nested(stmts: &[Stmt], context: &str, diags: &mut Diagnostics) {
    for s in stmts {
        match s {
            Stmt::Clause(c) => diags.push(
                Diagnostic::error(
                    "E1501",
                    c.decl_span,
                    format!("a `{}` clause is not admitted in {context}", c.kind.keyword()),
                )
                .with_help("clauses live directly in a `device`, `part`, `subdesign` or `design` body"),
            ),
            Stmt::Sequence(q) => diags.push(Diagnostic::error(
                "E1501",
                q.name.span,
                format!("a `sequence` block is not admitted in {context}"),
            ).with_help("a `sequence` models a whole board's power-up and lives directly in a `design` body")),
            Stmt::For(f) => reject_nested(&f.body, "a `for` body", diags),
            _ => {}
        }
    }
}

/// The declaration-level pass: every device, part, subdesign and design, used or
/// not (a clause in an unused declaration is still checked — the RFC-033 §8
/// uniform-validation precedent).
pub fn check_contracts(world: &World, diags: &mut Diagnostics) {
    for (path, contract) in &world.part_contracts {
        let Some(part) = world.parts.get(path) else {
            diags.push(Diagnostic::error(
                "E1503",
                contract.part.span,
                format!("expected a part for this contract, found `{path}`"),
            ));
            continue;
        };
        if contract.mpn.trim().is_empty()
            || part
                .primary
                .field("mpn")
                .is_none_or(|f| f.value != contract.mpn)
        {
            diags.push(
                Diagnostic::error(
                    "E1501",
                    contract.mpn_span,
                    format!("the contract MPN must match the primary MPN of `{path}` exactly"),
                )
                .with_secondary(
                    part.primary.span,
                    "primary ordering code declared here".to_string(),
                ),
            );
        }
    }
    for part in world.parts.values().filter(|p| !p.clauses.is_empty()) {
        if part
            .primary
            .field("mpn")
            .is_none_or(|f| f.value.trim().is_empty())
        {
            diags.push(Diagnostic::error(
                "E1501",
                part.name.span,
                "a part contract requires a nonblank primary MPN",
            ));
        }
    }
    let devices = world
        .devices
        .iter()
        .filter(|(_, dev)| !dev.clauses.is_empty())
        .map(|(path, dev)| {
            (
                dev,
                Scope::device(world, path, dev),
                dev.clauses.iter().collect::<Vec<_>>(),
                false,
            )
        });
    let parts = world
        .parts
        .iter()
        .filter(|(path, p)| !p.clauses.is_empty() || world.part_contracts.contains_key(*path))
        .filter_map(|(path, p)| {
            let dev = world.devices.get(&p.device.name.name)?;
            Some((
                dev,
                Scope::part(world, path, dev),
                world.part_clauses(path).collect(),
                true,
            ))
        });
    for (dev, scope, clauses, attached) in devices.chain(parts) {
        let mut reserved: BTreeMap<String, &'static str> = BTreeMap::new();
        if attached {
            for c in &dev.clauses {
                reserved.insert(c.name.name.clone(), "inherited device clause");
            }
        }
        for b in &dev.pin_blocks {
            for p in &b.pins {
                reserved.insert(p.name.name.clone(), "pin");
            }
        }
        for b in &dev.spec_blocks {
            for f in &b.fields {
                reserved.insert(f.name.name.clone(), "spec field");
            }
        }
        for g in &dev.generics {
            reserved.insert(g.name.name.clone(), "generic parameter");
        }
        check_clause_set(&scope, &clauses, &reserved, diags);
        for c in &clauses {
            if attached && c.kind == ClauseKind::Quantity {
                diags.push(Diagnostic::error(
                    "E1501",
                    c.decl_span,
                    "part contracts admit only `requires` and `ensures`",
                ));
                continue;
            }
            check_clause(&scope, c, diags);
        }
    }
    for (path, sd) in &world.subdesigns {
        for s in &sd.body {
            match s {
                Stmt::For(f) => reject_nested(&f.body, "a `for` body", diags),
                Stmt::Sequence(q) => diags.push(Diagnostic::error(
                    "E1501",
                    q.name.span,
                    "a `sequence` block is not admitted in a subdesign body",
                ).with_help("a `sequence` models a whole board's power-up and lives directly in a `design` body")),
                _ => {}
            }
        }
        let clauses = body_clauses(&sd.body);
        if clauses.is_empty() {
            continue;
        }
        let scope = Scope::subdesign(world, path, sd);
        let mut reserved: BTreeMap<String, &'static str> = BTreeMap::new();
        for p in &sd.ports {
            reserved.insert(p.name.name.clone(), "port");
        }
        body_reserved(&sd.body, &mut reserved);
        check_clause_set(&scope, &clauses, &reserved, diags);
        for c in &clauses {
            check_clause(&scope, c, diags);
        }
    }
    for (path, d) in &world.designs {
        for s in &d.body {
            if let Stmt::For(f) = s {
                reject_nested(&f.body, "a `for` body", diags);
            }
        }
        let scope = Scope::design(world, path, d);
        let mut seq_names: BTreeMap<&str, Span> = BTreeMap::new();
        for s in &d.body {
            if let Stmt::Sequence(q) = s {
                if let Some(prev) = seq_names.insert(&q.name.name, q.name.span) {
                    diags.push(
                        Diagnostic::error(
                            "E1508",
                            q.name.span,
                            format!("sequence `{}` is declared twice", q.name.name),
                        )
                        .with_secondary(prev, "first declared here"),
                    );
                }
                check_sequence(world, &scope, path, q, diags);
            }
        }
        let clauses = body_clauses(&d.body);
        if clauses.is_empty() {
            continue;
        }
        let mut reserved: BTreeMap<String, &'static str> = BTreeMap::new();
        body_reserved(&d.body, &mut reserved);
        check_clause_set(&scope, &clauses, &reserved, diags);
        for c in &clauses {
            check_clause(&scope, c, diags);
        }
    }
    for f in world.fns.values() {
        reject_nested(&f.body, "a `fn` body", diags);
    }
}

fn body_reserved(body: &[Stmt], reserved: &mut BTreeMap<String, &'static str>) {
    for s in body {
        match s {
            Stmt::Inst(i) => {
                reserved.insert(i.name.name.clone(), "instance");
            }
            Stmt::SubdesignUse(u) => {
                reserved.insert(u.name.name.clone(), "subdesign use site");
            }
            Stmt::Net(n) => {
                if let Some(name) = &n.name {
                    reserved.insert(name.name.clone(), "net");
                }
            }
            _ => {}
        }
    }
}

fn seq_err(diags: &mut Diagnostics, span: Span, msg: String) {
    diags.push(Diagnostic::error("E1508", span, msg));
}

/// A sequence expression is propositional: item names, driven-net levels
/// and level literals combined by `!`/`&&`/`||`/`=>`/`==`/`!=`. Values,
/// quantities and quantifiers have no meaning in the transition model.
fn seq_shape(e: &PExpr, diags: &mut Diagnostics) -> bool {
    match e {
        PExpr::Path(..) | PExpr::Bool(..) => true,
        PExpr::Paren(inner, _) => seq_shape(inner, diags),
        PExpr::Unary {
            op: PUnOp::Not,
            rhs,
            ..
        } => seq_shape(rhs, diags),
        PExpr::Binary {
            op: PBinOp::And | PBinOp::Or | PBinOp::Implies | PBinOp::Eq | PBinOp::Ne,
            lhs,
            rhs,
            ..
        } => seq_shape(lhs, diags) & seq_shape(rhs, diags),
        other => {
            seq_err(
                diags,
                other.span(),
                format!(
                    "`{}` has no meaning in a `sequence` — its expressions are propositions over the model's items and levels",
                    pexpr_text(other)
                ),
            );
            false
        }
    }
}

fn expect_guard(scope: &Scope, e: &PExpr, what: &str, diags: &mut Diagnostics) {
    if !seq_shape(e, diags) {
        return;
    }
    if let Some(t) = type_of(scope, &Vec::new(), e, diags) {
        if t != CTy::Bool {
            diags.push(Diagnostic::error(
                "E1504",
                e.span(),
                format!(
                    "{what} must be a proposition, found a `{}` value",
                    cty_name(t)
                ),
            ));
        }
    }
}

/// A `sequence` block: the items name design nets / instances, each net is
/// modelled once, guards see only the items above them, and assumptions /
/// invariants are well-formed (E1508; kinds E1503/E1504).
fn check_sequence(
    world: &World,
    design: &Scope,
    path: &str,
    q: &SequenceBlock,
    diags: &mut Diagnostics,
) {
    let info = SeqInfo::of(q);
    let what = |n: &str| format!("sequence `{}`: {n}", q.name.name);
    // Every name the model owns: items, driven nets, assumes, invariants.
    let mut owned: BTreeMap<String, Span> = BTreeMap::new();
    let mut claim = |name: &Ident, diags: &mut Diagnostics| {
        if let Some(prev) = owned.insert(name.name.clone(), name.span) {
            diags.push(
                Diagnostic::error(
                    "E1508",
                    name.span,
                    what(&format!(
                        "`{}` is modelled twice — each net, controller, assumption and invariant appears once",
                        name.name
                    )),
                )
                .with_secondary(prev, "first here"),
            );
        }
    };
    // Invariants and firmware assumptions see the entire settled state.
    // Only supply and enable guards are scoped to earlier items.
    let assumes: BTreeSet<_> = q
        .items
        .iter()
        .filter_map(|item| match item {
            SeqItem::Assume { name, .. } => Some(name.name.as_str()),
            _ => None,
        })
        .collect();
    for (i, it) in q.items.iter().enumerate() {
        let guard = Scope::sequence(world, path, info.with_limit(i));
        let net_ok = |n: &Ident, diags: &mut Diagnostics| {
            if !design.nets.contains(&n.name) {
                seq_err(
                    diags,
                    n.span,
                    what(&format!("`{}` is not a named net of this design", n.name)),
                );
            }
        };
        match it {
            SeqItem::Input { net, .. } => {
                net_ok(net, diags);
                claim(net, diags);
            }
            SeqItem::Rail { net, expr, .. } => {
                net_ok(net, diags);
                claim(net, diags);
                expect_guard(
                    &guard,
                    expr,
                    &format!("the condition of rail `{}`", net.name),
                    diags,
                );
            }
            SeqItem::Soft {
                net,
                supply,
                enable,
                ..
            } => {
                net_ok(net, diags);
                claim(net, diags);
                expect_guard(
                    &guard,
                    supply,
                    &format!("the supply of rail `{}`", net.name),
                    diags,
                );
                expect_guard(
                    &guard,
                    enable,
                    &format!("the enable of rail `{}`", net.name),
                    diags,
                );
            }
            SeqItem::Controller {
                inst,
                supply,
                drives,
                ..
            } => {
                match design.locals.get(&inst.name) {
                    Some(Local::Inst { array: false, .. }) => {}
                    _ => seq_err(
                        diags,
                        inst.span,
                        what(&format!(
                            "controller `{}` is not a (non-array) instance of this design",
                            inst.name
                        )),
                    ),
                }
                claim(inst, diags);
                expect_guard(
                    &guard,
                    supply,
                    &format!("the supply of controller `{}`", inst.name),
                    diags,
                );
                for d in drives {
                    net_ok(d, diags);
                    claim(d, diags);
                }
            }
            SeqItem::Assume {
                name,
                net,
                values,
                cond,
                ..
            } => {
                claim(name, diags);
                if !info.driven.contains_key(&net.name) {
                    seq_err(
                        diags,
                        net.span,
                        what(&format!(
                            "assumption `{}` constrains `{}`, which no controller of this sequence drives",
                            name.name, net.name
                        )),
                    );
                }
                let mut vs = BTreeSet::new();
                for (v, sp) in values {
                    if !vs.insert(*v) {
                        seq_err(
                            diags,
                            *sp,
                            what(&format!("drive value `{}` listed twice", v.keyword())),
                        );
                    }
                }
                let all = Scope::sequence(world, path, info.clone());
                expect_guard(
                    &all,
                    cond,
                    &format!("the condition of assumption `{}`", name.name),
                    diags,
                );
            }
            SeqItem::Invariant {
                name, under, expr, ..
            } => {
                claim(name, diags);
                for u in under {
                    if !assumes.contains(u.name.as_str()) {
                        seq_err(
                            diags,
                            u.span,
                            what(&format!(
                                "`under {}` names no `assume` of this sequence",
                                u.name
                            )),
                        );
                    }
                }
                let all = Scope::sequence(world, path, info.clone());
                expect_guard(&all, expr, &format!("invariant `{}`", name.name), diags);
            }
        }
    }
}
