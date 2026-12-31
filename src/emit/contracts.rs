//! `<name>-contracts.json` — the contract-clause artifact (RFC-036 draft,
//! prototype). A versioned, byte-stable projection of every clause reachable
//! from the built design: the design's own clauses, those of every subdesign
//! it instantiates (transitively) and of every device behind its instances.
//! Emitted only when that set is non-empty, so a design with no reachable
//! clause builds byte-identically to a compiler without this feature.
//!
//! Each expression node carries its kind (`unit`) and each reference its
//! resolution, computed by the SAME `check::contracts` resolver the checker
//! ran — the artifact cannot disagree with the verdict. Hand-rolled JSON,
//! BTree order throughout.

use crate::ast::*;
use crate::check::contracts::{cty_name, CTy, Env, Scope, SeqInfo, Target};
use crate::diag::Diagnostics;
use crate::emit::json::json_str;
use crate::ir::DesignIr;
use crate::resolve::World;
use crate::span::{SourceMap, Span};
use crate::supplier::{AvlEntryIndex, SupplierSelections};
use crate::units::UnitType;
use std::collections::{BTreeMap, BTreeSet};

/// Bumped only on a breaking change to this artifact's shape.
pub const SCHEMA_VERSION: u32 = 2;

enum J {
    Raw(String),
    Arr(Vec<J>),
    Obj(Vec<(&'static str, J)>),
    /// Pre-rendered `"key": value` entries (run-time keys, BTree order).
    Map(Vec<J>),
}

fn s(v: &str) -> J {
    J::Raw(json_str(v))
}

fn render(j: &J, indent: usize, out: &mut String) {
    let pad = "  ".repeat(indent + 1);
    let close = "  ".repeat(indent);
    match j {
        J::Raw(r) => out.push_str(r),
        J::Arr(items) if items.is_empty() => out.push_str("[]"),
        J::Arr(items) => {
            out.push_str("[\n");
            for (i, it) in items.iter().enumerate() {
                out.push_str(&pad);
                render(it, indent + 1, out);
                if i + 1 < items.len() {
                    out.push(',');
                }
                out.push('\n');
            }
            out.push_str(&close);
            out.push(']');
        }
        J::Map(items) if items.is_empty() => out.push_str("{}"),
        J::Map(items) => {
            out.push_str("{\n");
            for (i, it) in items.iter().enumerate() {
                out.push_str(&pad);
                // Re-indent the pre-rendered value's continuation lines.
                let J::Raw(r) = it else { unreachable!() };
                out.push_str(&r.replace('\n', &format!("\n{pad}")));
                if i + 1 < items.len() {
                    out.push(',');
                }
                out.push('\n');
            }
            out.push_str(&close);
            out.push('}');
        }
        J::Obj(fields) if fields.is_empty() => out.push_str("{}"),
        J::Obj(fields) => {
            out.push_str("{\n");
            for (i, (k, v)) in fields.iter().enumerate() {
                out.push_str(&pad);
                out.push_str(&json_str(k));
                out.push_str(": ");
                render(v, indent + 1, out);
                if i + 1 < fields.len() {
                    out.push(',');
                }
                out.push('\n');
            }
            out.push_str(&close);
            out.push('}');
        }
    }
}

/// Exact decimal of a femto-unit count (`3300000000000000` → `"3.3"`).
fn femto_decimal(f: i128) -> String {
    let neg = f < 0;
    let a = f.unsigned_abs();
    let int = a / 1_000_000_000_000_000;
    let frac = a % 1_000_000_000_000_000;
    let mut out = String::new();
    if neg {
        out.push('-');
    }
    out.push_str(&int.to_string());
    if frac != 0 {
        let digits = format!("{:015}", frac);
        out.push('.');
        out.push_str(digits.trim_end_matches('0'));
    }
    out
}

fn span_json(sm: &SourceMap, sp: Span) -> J {
    let a = sm.line_col(sp.file, sp.start);
    let b = sm.line_col(sp.file, sp.end);
    J::Obj(vec![
        ("file", s(sm.name(sp.file))),
        ("line", J::Raw(a.line.to_string())),
        ("col", J::Raw(a.col.to_string())),
        ("end_line", J::Raw(b.line.to_string())),
        ("end_col", J::Raw(b.col.to_string())),
    ])
}

fn opt(v: &Option<String>) -> J {
    match v {
        Some(x) => s(x),
        None => J::Raw("null".to_string()),
    }
}

fn target_json(t: &Target) -> J {
    match t {
        Target::Pin {
            via,
            decl,
            pin,
            prop,
        } => J::Obj(vec![
            ("kind", s("pin")),
            ("via", opt(via)),
            ("decl", s(decl)),
            ("pin", s(pin)),
            ("prop", s(prop)),
        ]),
        Target::Port {
            via,
            decl,
            port,
            prop,
        } => J::Obj(vec![
            ("kind", s("port")),
            ("via", opt(via)),
            ("decl", s(decl)),
            ("port", s(port)),
            ("prop", s(prop)),
        ]),
        Target::Net { net, prop } => {
            J::Obj(vec![("kind", s("net")), ("net", s(net)), ("prop", s(prop))])
        }
        Target::Spec { via, decl, field } => J::Obj(vec![
            ("kind", s("spec")),
            ("via", opt(via)),
            ("decl", s(decl)),
            ("field", s(field)),
        ]),
        Target::Generic { decl, name } => J::Obj(vec![
            ("kind", s("generic")),
            ("decl", s(decl)),
            ("name", s(name)),
            ("parameter_source", s("selected_spec")),
        ]),
        Target::Quantity { via, decl, name } => J::Obj(vec![
            ("kind", s("quantity")),
            ("via", opt(via)),
            ("decl", s(decl)),
            ("name", s(name)),
        ]),
        Target::Clause {
            via,
            decl_kind,
            decl,
            kind,
            name,
        } => J::Obj(vec![
            ("kind", s("clause")),
            ("via", opt(via)),
            ("decl_kind", s(decl_kind.name())),
            ("decl", s(decl)),
            ("clause_kind", s(kind.keyword())),
            ("name", s(name)),
        ]),
        Target::Bound { name } => J::Obj(vec![("kind", s("bound")), ("name", s(name))]),
        Target::Level { value } => {
            J::Obj(vec![("kind", s("level")), ("value", s(value.keyword()))])
        }
        Target::SeqItem { kind, name } => J::Obj(vec![
            ("kind", s("seq_item")),
            ("item", s(kind)),
            ("name", s(name)),
        ]),
        Target::SeqNet { net, prop } => J::Obj(vec![
            ("kind", s("seq_net")),
            ("net", s(net)),
            ("prop", s(prop)),
        ]),
    }
}

/// One expression node. `scope` is the clause's declaration scope, `env`
/// the quantifier variables / quantity parameters in scope.
fn expr_json(scope: &Scope, env: &Env, e: &PExpr) -> J {
    let ty = |e: &PExpr| -> J {
        let mut sink = Diagnostics::new();
        let t = crate::check::contracts::type_of(scope, env, e, &mut sink);
        s(&t.map(cty_name).unwrap_or_else(|| "?".to_string()))
    };
    let target = |segs: &[Ident]| {
        scope
            .resolve_ref(env, segs)
            .ok()
            .map(|(t, _)| target_json(&t))
    };
    match e {
        PExpr::Paren(inner, _) => expr_json(scope, env, inner),
        PExpr::Unit(v, _) => J::Obj(vec![
            ("op", s("lit")),
            ("unit", s(v.unit.type_name())),
            ("text", s(&v.text)),
            ("value", s(&femto_decimal(v.femto))),
        ]),
        PExpr::Number(n, _) => J::Obj(vec![
            ("op", s("num")),
            ("unit", s(&cty_name(CTy::NUMBER))),
            ("text", s(n)),
            ("value", s(n)),
        ]),
        PExpr::Bool(b, _) => J::Obj(vec![
            ("op", s("bool")),
            ("unit", s("Bool")),
            ("value", J::Raw(b.to_string())),
        ]),
        PExpr::Path(segs, _) => {
            let mut fields = vec![
                ("op", s("ref")),
                ("unit", ty(e)),
                ("path", J::Arr(segs.iter().map(|x| s(&x.name)).collect())),
            ];
            if let Some(t) = target(segs) {
                fields.push(("target", t));
            }
            J::Obj(fields)
        }
        PExpr::Call { path, args, .. } => {
            if let Some((query, unit)) = scope.resistance_query(env, path) {
                let terminals = args
                    .iter()
                    .map(|arg| {
                        target_json(
                            &scope
                                .terminal(env, arg)
                                .expect("type-checked path terminal"),
                        )
                    })
                    .collect();
                let mut fields = vec![
                    ("op", s(query)),
                    ("unit", s(unit.type_name())),
                    ("terminals", J::Arr(terminals)),
                ];
                if unit == UnitType::Tolerance {
                    fields.push(("path_spec", s("tolerance")));
                }
                return J::Obj(fields);
            }
            let mut fields = vec![
                ("op", s("call")),
                ("unit", ty(e)),
                ("path", J::Arr(path.iter().map(|x| s(&x.name)).collect())),
            ];
            if let Some(t) = target(path) {
                fields.push(("target", t));
            }
            fields.push((
                "args",
                J::Arr(args.iter().map(|a| expr_json(scope, env, a)).collect()),
            ));
            J::Obj(fields)
        }
        PExpr::Quant {
            kind,
            var,
            lo,
            hi,
            body,
            ..
        } => {
            let mut sink = Diagnostics::new();
            let vt =
                crate::check::contracts::type_of(scope, env, lo, &mut sink).unwrap_or(CTy::NUMBER);
            let mut inner = env.clone();
            inner.push((var.name.clone(), vt));
            J::Obj(vec![
                ("op", s(kind.keyword())),
                ("unit", s("Bool")),
                ("var", s(&var.name)),
                ("var_unit", s(&cty_name(vt))),
                ("lo", expr_json(scope, env, lo)),
                ("hi", expr_json(scope, env, hi)),
                ("body", expr_json(scope, &inner, body)),
            ])
        }
        PExpr::Unary { op, rhs, .. } => J::Obj(vec![
            (
                "op",
                s(match op {
                    PUnOp::Neg => "neg",
                    PUnOp::Not => "not",
                }),
            ),
            ("unit", ty(e)),
            ("arg", expr_json(scope, env, rhs)),
        ]),
        PExpr::Binary { op, lhs, rhs, .. } => J::Obj(vec![
            ("op", s(op.name())),
            ("unit", ty(e)),
            ("lhs", expr_json(scope, env, lhs)),
            ("rhs", expr_json(scope, env, rhs)),
        ]),
        PExpr::In { value, lo, hi, .. } => J::Obj(vec![
            ("op", s("in")),
            ("unit", s("Bool")),
            ("value", expr_json(scope, env, value)),
            ("lo", expr_json(scope, env, lo)),
            ("hi", expr_json(scope, env, hi)),
        ]),
    }
}

fn clause_json(sm: &SourceMap, scope: &Scope, c: &Clause) -> J {
    let mut fields = vec![
        ("name", s(&c.name.name)),
        ("kind", s(c.kind.keyword())),
        ("decl_kind", s(scope.kind.name())),
        ("decl", s(&scope.path)),
    ];
    if let Some(ty) = &c.ty {
        fields.push(("type", s(ty.unit.type_name())));
    }
    let env: Env = c
        .params
        .iter()
        .map(|p| (p.name.name.clone(), CTy::unit(p.ty.unit)))
        .collect();
    if !c.params.is_empty() {
        fields.push((
            "params",
            J::Arr(
                c.params
                    .iter()
                    .map(|p| {
                        J::Obj(vec![
                            ("name", s(&p.name.name)),
                            ("unit", s(p.ty.unit.type_name())),
                        ])
                    })
                    .collect(),
            ),
        ));
    }
    fields.push(("source", opt(&c.source.as_ref().map(|(v, _)| v.clone()))));
    fields.push(("text", s(&clause_text(c))));
    fields.push(("expr", expr_json(scope, &env, &c.expr)));
    fields.push(("span", span_json(sm, c.span)));
    J::Obj(fields)
}

fn decl_json(sm: &SourceMap, scope: &Scope, clauses: &[&Clause]) -> J {
    J::Obj(vec![
        ("kind", s(scope.kind.name())),
        ("path", s(&scope.path)),
        (
            "clauses",
            J::Arr(clauses.iter().map(|c| clause_json(sm, scope, c)).collect()),
        ),
    ])
}

fn stmt_clauses(body: &[Stmt]) -> Vec<&Clause> {
    body.iter()
        .filter_map(|s| match s {
            Stmt::Clause(c) => Some(c),
            _ => None,
        })
        .collect()
}

/// The contracts document, or `None` when no reachable declaration carries
/// a clause.
pub fn emit_contracts_json(world: &World, sm: &SourceMap, ir: &DesignIr) -> Option<String> {
    emit_with_suppliers(world, sm, ir, &SupplierSelections::default())
}

/// Preserve the primary netlist identity alongside each requested supplier's
/// actual selections. A backend must check the assembly before reusing proofs.
pub fn emit_with_suppliers(
    world: &World,
    sm: &SourceMap,
    ir: &DesignIr,
    suppliers: &SupplierSelections,
) -> Option<String> {
    let design = world.designs.get(&ir.name)?;
    let mut features = BTreeSet::from(["selected_pads", "selected_specs"]);
    let devices: BTreeSet<&str> = ir.instances.values().map(|i| i.device.as_str()).collect();
    let subdesigns: BTreeSet<&str> = ir
        .subdesigns
        .values()
        .map(|n| n.definition.as_str())
        .collect();

    let mut decls: Vec<J> = Vec::new();
    for path in &devices {
        let Some(dev) = world.devices.get(*path) else {
            continue;
        };
        if dev.clauses.is_empty() {
            continue;
        }
        let scope = Scope::device(world, path, dev);
        let mut clauses: Vec<&Clause> = dev.clauses.iter().collect();
        clauses.sort_by_key(|c| c.kind);
        decls.push(decl_json(sm, &scope, &clauses));
    }
    // A part can refine a shared registry device without changing the
    // contract of a sibling ordering code. Use the post-selection IR key.
    let parts: BTreeSet<_> = ir
        .instances
        .values()
        .filter_map(|i| i.part.as_deref())
        .collect();
    for path in parts {
        let mut clauses: Vec<_> = world.part_clauses(path).collect();
        if clauses.is_empty() {
            continue;
        }
        let part = &world.parts[path];
        features.insert("part_contracts");
        let dev = &world.devices[&part.device.name.name];
        let scope = Scope::part(world, path, dev);
        clauses.sort_by_key(|c| c.kind);
        let mut fields = vec![
            ("kind", s("part")),
            ("path", s(path)),
            ("device", s(&part.device.name.name)),
            ("mpn", s(part.primary.field("mpn").map_or("", |f| &f.value))),
            (
                "clauses",
                J::Arr(clauses.iter().map(|c| clause_json(sm, &scope, c)).collect()),
            ),
        ];
        if let Some(contract) = world.part_contracts.get(path) {
            features.insert("external_part_contracts");
            fields.push((
                "contract_for",
                J::Obj(vec![
                    ("mpn", s(&contract.mpn)),
                    ("span", span_json(sm, contract.part.span)),
                    (
                        "clauses",
                        J::Arr(contract.clauses.iter().map(|c| s(&c.name.name)).collect()),
                    ),
                ]),
            ));
        }
        decls.push(J::Obj(fields));
    }
    for path in &subdesigns {
        let Some(sd) = world.subdesigns.get(*path) else {
            continue;
        };
        let mut clauses = stmt_clauses(&sd.body);
        if clauses.is_empty() {
            continue;
        }
        clauses.sort_by_key(|c| c.kind);
        let scope = Scope::subdesign(world, path, sd);
        decls.push(decl_json(sm, &scope, &clauses));
    }
    let mut own = stmt_clauses(&design.body);
    if !own.is_empty() {
        own.sort_by_key(|c| c.kind);
        let scope = Scope::design(world, &ir.name, design);
        decls.push(decl_json(sm, &scope, &own));
    }
    let sequences: Vec<J> = design
        .body
        .iter()
        .filter_map(|st| match st {
            Stmt::Sequence(q) => Some(sequence_json(world, sm, ir, q)),
            _ => None,
        })
        .collect();
    if decls.is_empty() && sequences.is_empty() {
        return None;
    }

    // Where each clause-carrying declaration lives in THIS build: instance
    // paths (with designators, so a backend can name the physical part) and
    // subdesign node paths. Path order (BTreeMap) — deterministic.
    let with_clauses = |dev: &str| {
        world
            .devices
            .get(dev)
            .is_some_and(|d| !d.clauses.is_empty())
    };
    let instances: Vec<J> = ir
        .instances
        .values()
        .filter(|i| {
            with_clauses(&i.device)
                || i.part
                    .as_ref()
                    .is_some_and(|p| world.part_clauses(p).next().is_some())
        })
        .map(|i| {
            J::Obj(vec![
                ("path", s(&i.path)),
                ("device", s(&i.device)),
                ("part", opt(&i.part)),
                ("designator", opt(&i.designator)),
            ])
        })
        .collect();
    let nodes: Vec<J> = ir
        .subdesigns
        .iter()
        .filter(|(_, n)| {
            world
                .subdesigns
                .get(&n.definition)
                .is_some_and(|sd| !stmt_clauses(&sd.body).is_empty())
        })
        .map(|(path, n)| {
            J::Obj(vec![
                ("path", s(path)),
                ("definition", s(&n.definition)),
                ("parent", opt(&n.parent)),
            ])
        })
        .collect();

    if decls.iter().any(|d| d.has_field("terminals")) {
        features.insert("resistance_paths");
    }
    if decls.iter().any(|d| d.has_field("path_spec")) {
        features.insert("resistance_path_specs");
    }
    let generic_specs = decls.iter().any(|d| d.has_field("parameter_source"));
    if generic_specs {
        features.insert("generic_specs");
    }
    let mut doc = vec![
        ("schema_version", J::Raw(SCHEMA_VERSION.to_string())),
        ("design", s(&ir.name)),
    ];
    if !suppliers.selections.is_empty() {
        features.insert("supplier_selections");
        let choices = suppliers
            .selections
            .iter()
            .map(|selection| {
                let rows = selection
                    .instances
                    .values()
                    .map(|row| {
                        let mut fields = vec![
                            ("path", s(&row.instance)),
                            ("part", s(&row.part)),
                            ("designator", s(&row.designator)),
                        ];
                        if let Some(entry) = &row.selected {
                            fields.push((
                                "entry",
                                s(match entry.entry {
                                    AvlEntryIndex::Primary => "primary",
                                    AvlEntryIndex::Alt(_) => "alt",
                                }),
                            ));
                            fields.push(("mfr", s(&entry.mfr)));
                            fields.push(("mpn", s(&entry.mpn)));
                        } else {
                            fields.push(("entry", s("unselected")));
                        }
                        J::Obj(fields)
                    })
                    .collect();
                J::Obj(vec![
                    ("supplier", s(&selection.supplier)),
                    ("instances", J::Arr(rows)),
                ])
            })
            .collect();
        doc.push(("supplier_selections", J::Arr(choices)));
    }
    doc.extend([
        (
            "required_features",
            J::Arr(features.into_iter().map(s).collect()),
        ),
        ("declarations", J::Arr(decls)),
        ("instances", J::Arr(instances)),
        ("subdesign_nodes", J::Arr(nodes)),
        ("bindings", J::Arr(bindings(world, ir, generic_specs))),
        ("sequences", J::Arr(sequences)),
    ]);
    let mut out = String::new();
    render(&J::Obj(doc), 0, &mut out);
    out.push('\n');
    Some(out)
}

fn inst_json(
    i: &crate::ir::IrInstance,
    pins: Option<&BTreeMap<&str, &str>>,
    world: &World,
    generic_specs: bool,
) -> J {
    let part = i.part.as_ref().and_then(|p| world.parts.get(p));
    let field = |key| {
        part.and_then(|p| p.primary.field(key))
            .map(|f| f.value.clone())
    };
    // An inferred part matches on its variant and effective specs. A
    // type argument absent from that set cannot identify a fitted value.
    let mut parameters = BTreeMap::new();
    if generic_specs {
        for spec in world.devices[&i.device].spec_fields_for(i.variant.as_deref()) {
            if let SpecValue::GenericRef(arg) = &spec.value {
                parameters.insert(&spec.name.name, &arg.name);
            }
        }
    }
    J::Obj(vec![
        ("path", s(&i.path)),
        ("device", s(&i.device)),
        ("part", opt(&i.part)),
        ("designator", opt(&i.designator)),
        ("mpn", opt(&field("mpn"))),
        ("mfr", opt(&field("mfr"))),
        ("variant", opt(&i.variant)),
        (
            "pin_pads",
            J::Obj(Vec::new()).with_map(
                world.devices[&i.device]
                    .pins_for(i.variant.as_deref())
                    .iter()
                    .map(|pin| {
                        (
                            pin.name.name.clone(),
                            J::Arr(pin.numbers.iter().map(|n| s(&n.text)).collect()),
                        )
                    }),
            ),
        ),
        (
            "specs",
            J::Obj(Vec::new()).with_map(i.specs.iter().map(|(key, v)| {
                let mut fields = vec![
                    ("unit", s(v.unit.type_name())),
                    ("value", s(&femto_decimal(v.femto))),
                ];
                if let Some(name) = parameters.get(key) {
                    fields.push(("parameter", s(name)));
                }
                (key.clone(), J::Obj(fields))
            })),
        ),
        (
            "pins",
            J::Obj(Vec::new()).with_map(
                pins.into_iter()
                    .flatten()
                    .map(|(k, v)| (k.to_string(), s(v))),
            ),
        ),
    ])
}

impl J {
    fn has_field(&self, name: &str) -> bool {
        match self {
            J::Obj(fields) => fields.iter().any(|(k, v)| *k == name || v.has_field(name)),
            J::Arr(items) => items.iter().any(|v| v.has_field(name)),
            J::Raw(_) | J::Map(_) => false,
        }
    }

    /// An object with run-time keys (the static-key `Obj` covers the rest).
    fn with_map(self, kv: impl Iterator<Item = (String, J)>) -> J {
        let items: Vec<J> = kv
            .map(|(k, v)| J::Raw(format!("{}: {}", json_str(&k), render_inline(&v))))
            .collect();
        J::Map(items)
    }
}

fn render_inline(j: &J) -> String {
    let mut out = String::new();
    render(j, 0, &mut out);
    out
}

/// Per scope node (the design, then each subdesign node): what its local
/// names became in this build — instances (path, designator, pin → net),
/// ports and named nets → IR nets. The bridge a backend needs to evaluate a
/// clause against the netlist.
fn bindings(world: &World, ir: &DesignIr, generic_specs: bool) -> Vec<J> {
    let mut out = Vec::new();
    let mut nodes: Vec<(String, &str, &[Stmt], Option<&crate::ir::IrSubdesign>)> = Vec::new();
    if let Some(d) = world.designs.get(&ir.name) {
        nodes.push((ir.name.clone(), "design", &d.body, None));
    }
    for (path, n) in &ir.subdesigns {
        if let Some(sd) = world.subdesigns.get(&n.definition) {
            nodes.push((path.clone(), "subdesign", &sd.body, Some(n)));
        }
    }
    // Resolve through the same merged classes as the manufacturing emitters.
    // Looking for an ordinary inst.PIN member loses array-only nets and
    // subdesign ports, which have already been erased from the physical graph.
    let mut merged = BTreeMap::new();
    let mut pins: BTreeMap<&str, BTreeMap<&str, &str>> = BTreeMap::new();
    for net in &ir.nets {
        merged.insert(net.name.as_str(), net.name.as_str());
        for alias in &net.aliases {
            merged.insert(alias.as_str(), net.name.as_str());
        }
        for (path, pin) in &net.members {
            pins.entry(path).or_default().insert(pin, &net.name);
        }
    }
    let root = format!("{}::", ir.name);
    // Contract-bearing instances also arise from arrays and nested calls.
    // Group every expanded instance under its nearest lexical board scope.
    let mut by_node: BTreeMap<&str, Vec<(String, J)>> = BTreeMap::new();
    for (path, instance) in &ir.instances {
        let mut prefix = path.as_str();
        while let Some((parent, _)) = prefix.rsplit_once("::") {
            if parent == ir.name || ir.subdesigns.contains_key(parent) {
                by_node.entry(parent).or_default().push((
                    path[parent.len() + 2..].to_string(),
                    inst_json(instance, pins.get(path.as_str()), world, generic_specs),
                ));
                break;
            }
            prefix = parent;
        }
    }
    for (node, kind, body, sdn) in nodes {
        let insts = by_node.remove(node.as_str()).unwrap_or_default();
        let mut nets = BTreeMap::new();
        for st in body {
            if let Stmt::Net(n) = st {
                if let Some(name) = &n.name {
                    let scoped = format!("{node}::{}", name.name);
                    let display = scoped.strip_prefix(&root).unwrap_or(&scoped);
                    if let Some(net) = merged.get(display) {
                        nets.insert(name.name.clone(), s(net));
                    }
                }
            }
        }
        let ports: Vec<(String, J)> = sdn
            .map(|n| {
                n.ports
                    .iter()
                    .filter_map(|(p, port)| port.net.as_ref().map(|net| (p.clone(), s(net))))
                    .collect()
            })
            .unwrap_or_default();
        let definition = sdn
            .map(|n| n.definition.clone())
            .unwrap_or_else(|| ir.name.clone());
        out.push(J::Obj(vec![
            ("node", s(&node)),
            ("kind", s(kind)),
            ("definition", s(&definition)),
            ("instances", J::Obj(Vec::new()).with_map(insts.into_iter())),
            ("ports", J::Obj(Vec::new()).with_map(ports.into_iter())),
            ("nets", J::Obj(Vec::new()).with_map(nets.into_iter())),
        ]));
    }
    out
}

fn sequence_json(world: &World, sm: &SourceMap, ir: &DesignIr, q: &SequenceBlock) -> J {
    let info = SeqInfo::of(q);
    let env: Env = Vec::new();
    let mut items = Vec::new();
    for (i, it) in q.items.iter().enumerate() {
        let guard = Scope::sequence(world, &ir.name, info.with_limit(i));
        let all = Scope::sequence(world, &ir.name, info.clone());
        let mut f: Vec<(&'static str, J)> = Vec::new();
        match it {
            SeqItem::Input { net, .. } => {
                f.push(("item", s("input")));
                f.push(("net", s(&net.name)));
            }
            SeqItem::Rail { net, expr, .. } => {
                f.push(("item", s("rail")));
                f.push(("net", s(&net.name)));
                f.push(("when", expr_json(&guard, &env, expr)));
            }
            SeqItem::Soft {
                net,
                supply,
                enable,
                ..
            } => {
                f.push(("item", s("soft")));
                f.push(("net", s(&net.name)));
                f.push(("supply", expr_json(&guard, &env, supply)));
                f.push(("enable", expr_json(&guard, &env, enable)));
            }
            SeqItem::Controller {
                inst,
                supply,
                drives,
                ..
            } => {
                f.push(("item", s("controller")));
                f.push(("inst", s(&inst.name)));
                let path = format!("{}::{}", ir.name, inst.name);
                f.push(("path", s(&path)));
                f.push((
                    "designator",
                    opt(&ir.instances.get(&path).and_then(|i| i.designator.clone())),
                ));
                f.push(("supply", expr_json(&guard, &env, supply)));
                f.push((
                    "drives",
                    J::Arr(drives.iter().map(|d| s(&d.name)).collect()),
                ));
            }
            SeqItem::Assume {
                name,
                net,
                values,
                cond,
                ..
            } => {
                f.push(("item", s("assume")));
                f.push(("name", s(&name.name)));
                f.push(("net", s(&net.name)));
                f.push((
                    "values",
                    J::Arr(values.iter().map(|(v, _)| s(v.keyword())).collect()),
                ));
                f.push(("when", expr_json(&all, &env, cond)));
            }
            SeqItem::Invariant {
                name, under, expr, ..
            } => {
                f.push(("item", s("invariant")));
                f.push(("name", s(&name.name)));
                f.push(("under", J::Arr(under.iter().map(|u| s(&u.name)).collect())));
                f.push(("expr", expr_json(&all, &env, expr)));
            }
        }
        f.push(("text", s(&seq_item_text(it))));
        f.push(("span", span_json(sm, it.span())));
        items.push(J::Obj(f));
    }
    J::Obj(vec![
        ("name", s(&q.name.name)),
        ("design", s(&ir.name)),
        ("items", J::Arr(items)),
        ("span", span_json(sm, q.span)),
    ])
}

#[cfg(test)]
mod tests {
    use super::femto_decimal;

    #[test]
    fn femto_decimals_are_exact() {
        assert_eq!(femto_decimal(3_300_000_000_000_000), "3.3");
        assert_eq!(femto_decimal(890_000_000_000_000), "0.89");
        assert_eq!(femto_decimal(1), "0.000000000000001");
        assert_eq!(femto_decimal(-40_000_000_000_000_000), "-40");
        assert_eq!(femto_decimal(0), "0");
    }
}
