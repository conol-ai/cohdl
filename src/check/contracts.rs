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
}

/// One instance-like binding in a subdesign/design body.
#[derive(Debug, Clone)]
enum Local {
    /// `inst NAME: T` → the device key (via a part when T is a part).
    Inst { device: String, array: bool },
    /// `subdesign NAME: T`.
    Use { subdesign: String, array: bool },
}

/// The names visible to a declaration's clauses.
pub struct Scope<'w> {
    world: &'w World,
    pub kind: DeclKind,
    /// fq key (bare name for designs).
    pub path: String,
    /// Own clauses by name.
    clauses: BTreeMap<String, (ClauseKind, Option<UnitType>)>,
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
fn clause_table(clauses: &[Clause]) -> BTreeMap<String, (ClauseKind, Option<UnitType>)> {
    let mut out = BTreeMap::new();
    for c in clauses {
        out.entry(c.name.name.clone())
            .or_insert((c.kind, c.ty.as_ref().map(|t| t.unit)));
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
            device: Some(dev),
            ports: BTreeSet::new(),
            locals: BTreeMap::new(),
            nets: BTreeSet::new(),
        }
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
            if let Some((kind, ty)) = self.clauses.get(&head.name) {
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
                Local::Inst { device, .. } => self.through_inst(head, device, next, &segs[2..]),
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
        next: &Ident,
        rest: &[Ident],
    ) -> Result<(Target, CTy), (Span, String, Option<String>)> {
        let dev = &self.world.devices[device];
        if let Some(c) = dev.clauses.iter().find(|c| c.name.name == next.name) {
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
pub fn type_of(scope: &Scope, e: &PExpr, diags: &mut Diagnostics) -> Option<CTy> {
    match e {
        PExpr::Unit(v, _) => Some(CTy::unit(v.unit)),
        PExpr::Number(_, _) => Some(CTy::NUMBER),
        PExpr::Bool(_, _) => Some(CTy::Bool),
        PExpr::Paren(inner, _) => type_of(scope, inner, diags),
        PExpr::Path(segs, _) => match scope.resolve_path(segs) {
            Ok((_, t)) => Some(t),
            Err((span, msg, help)) => {
                let mut d = Diagnostic::error("E1503", span, msg);
                if let Some(h) = help {
                    d = d.with_help(h);
                }
                diags.push(d);
                None
            }
        },
        PExpr::Unary { op, rhs, .. } => {
            let t = type_of(scope, rhs, diags)?;
            match op {
                PUnOp::Not => expect_bool(rhs, t, "the operand of `!`", diags).then_some(CTy::Bool),
                PUnOp::Neg => expect_value(rhs, t, "the operand of `-`", diags).then_some(t),
            }
        }
        PExpr::Binary { op, lhs, rhs, span } => {
            let a = type_of(scope, lhs, diags);
            let b = type_of(scope, rhs, diags);
            let (a, b) = (a?, b?);
            match op {
                PBinOp::And | PBinOp::Or => {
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
                    let mut out = [0i8; 6];
                    for i in 0..6 {
                        let v = if *op == PBinOp::Mul {
                            x[i].checked_add(y[i])
                        } else {
                            x[i].checked_sub(y[i])
                        };
                        out[i] = v?;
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
                    if a == CTy::Bool && b == CTy::Bool {
                        return Some(CTy::Bool);
                    }
                    if a == CTy::Bool || b == CTy::Bool {
                        let (bad, t) = if a == CTy::Bool { (rhs, b) } else { (lhs, a) };
                        diags.push(Diagnostic::error(
                            "E1504",
                            bad.span(),
                            format!(
                                "`{}` compares a proposition with a `{}` value",
                                op.symbol(),
                                cty_name(t)
                            ),
                        ));
                        let _ = span;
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
            let v = type_of(scope, value, diags);
            let l = type_of(scope, lo, diags);
            let h = type_of(scope, hi, diags);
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
    if t != CTy::Bool {
        return true;
    }
    diags.push(Diagnostic::error(
        "E1504",
        e.span(),
        format!(
            "{what} must be a value, found the proposition `{}`",
            pexpr_text(e)
        ),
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

/// Check one clause in its scope: kind placement, source rules, and the
/// expression's kind.
fn check_clause(scope: &Scope, c: &Clause, diags: &mut Diagnostics) {
    // Placement (E1501).
    let allowed = match (scope.kind, c.kind) {
        (DeclKind::Device, ClauseKind::Theorem) => false,
        (_, ClauseKind::Quantity) => scope.kind == DeclKind::Device,
        (DeclKind::Device, _) => true,
        (DeclKind::Subdesign, ClauseKind::Theorem) => false,
        _ => true,
    };
    if !allowed {
        let help = match c.kind {
            ClauseKind::Theorem => "`theorem` states a top-level requirement and is admitted only in a `design`; a device or subdesign guarantee is an `ensures`",
            _ => "`quantity` names a device behaviour quantity and is admitted only in a `device` body",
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
    // must say where it comes from; nowhere else does a source mean anything.
    let wants_source = scope.kind == DeclKind::Device && c.kind == ClauseKind::Ensures;
    match (&c.source, wants_source) {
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
        (Some((_, span)), false) => diags.push(Diagnostic::error(
            "E1505",
            *span,
            format!(
                "`#[source]` is only meaningful on a device `ensures`, not on a {} `{}`",
                scope.kind.name(),
                c.kind.keyword()
            ),
        )),
        _ => {}
    }
    let Some(t) = type_of(scope, &c.expr, diags) else {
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
                .with_help("clauses live directly in a `device`, `subdesign` or `design` body (v0 reserves the `fn` slot)"),
            ),
            Stmt::For(f) => reject_nested(&f.body, "a `for` body", diags),
            _ => {}
        }
    }
}

/// The declaration-level pass: every device, subdesign and design, used or
/// not (a clause in an unused declaration is still checked — the RFC-033 §8
/// uniform-validation precedent).
pub fn check_contracts(world: &World, diags: &mut Diagnostics) {
    for (path, dev) in &world.devices {
        if dev.clauses.is_empty() {
            continue;
        }
        let scope = Scope::device(world, path, dev);
        let mut reserved: BTreeMap<String, &'static str> = BTreeMap::new();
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
        let clauses: Vec<&Clause> = dev.clauses.iter().collect();
        check_clause_set(&scope, &clauses, &reserved, diags);
        for c in &clauses {
            check_clause(&scope, c, diags);
        }
    }
    for (path, sd) in &world.subdesigns {
        for s in &sd.body {
            if let Stmt::For(f) = s {
                reject_nested(&f.body, "a `for` body", diags);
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
        let clauses = body_clauses(&d.body);
        if clauses.is_empty() {
            continue;
        }
        let scope = Scope::design(world, path, d);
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
