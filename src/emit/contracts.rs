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
    let design = world.designs.get(&ir.name)?;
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
        .filter(|i| with_clauses(&i.device))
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

    let doc = J::Obj(vec![
        ("schema_version", J::Raw(SCHEMA_VERSION.to_string())),
        ("design", s(&ir.name)),
        ("declarations", J::Arr(decls)),
        ("instances", J::Arr(instances)),
        ("subdesign_nodes", J::Arr(nodes)),
        ("bindings", J::Arr(bindings(world, ir))),
        ("sequences", J::Arr(sequences)),
    ]);
    let mut out = String::new();
    render(&doc, 0, &mut out);
    out.push('\n');
    Some(out)
}

/// The IR net a scope-local net became: the net holding the first plain
/// `inst.PIN` member of the local net statement.
fn ir_net_of(ir: &DesignIr, node: &str, members: &[PinRef]) -> Option<String> {
    for m in members {
        let (Some(pin), None) = (&m.pin, &m.index) else {
            continue;
        };
        let path = format!("{node}::{}", m.base.name);
        if let Some(n) = ir
            .nets
            .iter()
            .find(|n| n.members.contains(&(path.clone(), pin.name.clone())))
        {
            return Some(n.name.clone());
        }
    }
    None
}

fn inst_json(i: &crate::ir::IrInstance, ir: &DesignIr) -> J {
    let mut pins: BTreeMap<&str, &str> = BTreeMap::new();
    for n in &ir.nets {
        for (p, pin) in &n.members {
            if *p == i.path {
                pins.insert(pin, &n.name);
            }
        }
    }
    J::Obj(vec![
        ("path", s(&i.path)),
        ("device", s(&i.device)),
        ("part", opt(&i.part)),
        ("designator", opt(&i.designator)),
        (
            "pins",
            J::Obj(Vec::new()).with_map(pins.into_iter().map(|(k, v)| (k.to_string(), s(v)))),
        ),
    ])
}

impl J {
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
fn bindings(world: &World, ir: &DesignIr) -> Vec<J> {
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
    for (node, kind, body, sdn) in nodes {
        let mut insts: Vec<(String, J)> = Vec::new();
        let mut nets: Vec<(String, J)> = Vec::new();
        for st in body {
            match st {
                Stmt::Inst(i) => {
                    let path = format!("{node}::{}", i.name.name);
                    if let Some(ii) = ir.instances.get(&path) {
                        insts.push((i.name.name.clone(), inst_json(ii, ir)));
                    }
                }
                Stmt::Net(n) => {
                    if let Some(name) = &n.name {
                        if let Some(net) = ir_net_of(ir, &node, &n.members) {
                            nets.push((name.name.clone(), s(&net)));
                        }
                    }
                }
                _ => {}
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
