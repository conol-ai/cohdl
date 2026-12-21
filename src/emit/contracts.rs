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
use crate::check::contracts::{cty_name, CTy, Scope, Target};
use crate::diag::Diagnostics;
use crate::emit::json::json_str;
use crate::ir::DesignIr;
use crate::resolve::World;
use crate::span::{SourceMap, Span};
use std::collections::BTreeSet;

/// Bumped only on a breaking change to this artifact's shape.
pub const SCHEMA_VERSION: u32 = 1;

enum J {
    Raw(String),
    Arr(Vec<J>),
    Obj(Vec<(&'static str, J)>),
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
    }
}

/// One expression node. `scope` is the clause's declaration scope.
fn expr_json(scope: &Scope, e: &PExpr) -> J {
    let ty = |e: &PExpr| -> J {
        let mut sink = Diagnostics::new();
        let t = crate::check::contracts::type_of(scope, e, &mut sink);
        s(&t.map(cty_name).unwrap_or_else(|| "?".to_string()))
    };
    match e {
        PExpr::Paren(inner, _) => expr_json(scope, inner),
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
            if let Ok((t, _)) = scope.resolve_path(segs) {
                fields.push(("target", target_json(&t)));
            }
            J::Obj(fields)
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
            ("arg", expr_json(scope, rhs)),
        ]),
        PExpr::Binary { op, lhs, rhs, .. } => J::Obj(vec![
            ("op", s(op.name())),
            ("unit", ty(e)),
            ("lhs", expr_json(scope, lhs)),
            ("rhs", expr_json(scope, rhs)),
        ]),
        PExpr::In { value, lo, hi, .. } => J::Obj(vec![
            ("op", s("in")),
            ("unit", s("Bool")),
            ("value", expr_json(scope, value)),
            ("lo", expr_json(scope, lo)),
            ("hi", expr_json(scope, hi)),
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
    fields.push(("source", opt(&c.source.as_ref().map(|(v, _)| v.clone()))));
    fields.push(("text", s(&clause_text(c))));
    fields.push(("expr", expr_json(scope, &c.expr)));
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
    if decls.is_empty() {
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
    ]);
    let mut out = String::new();
    render(&doc, 0, &mut out);
    out.push('\n');
    Some(out)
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
