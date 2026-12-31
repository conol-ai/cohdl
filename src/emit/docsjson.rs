//! Package API documentation JSON (`cohdl docs` — docs/apidocs.md).
//!
//! A deterministic, versioned re-projection of the resolved `World` for the
//! registry's API explorer: every named top-level declaration of ONE package,
//! its impls, and the dependency-owned pads/footprints/devices its previews
//! need, inlined under `foreign`. Hand-rolled (zero external dependencies)
//! and byte-stable: inputs are BTreeMap iterations or explicitly sorted, all
//! geometry renders through the shared `geom::mm` canonical formatter, and
//! silkscreen markers are expanded through the SAME `emit::silk::graphics`
//! the `.kicad_mod`/IPC-2581 emitters consume — the preview cannot drift
//! from the shipped artifacts.
//!
//! This is a NEW artifact: emitting it never changes a verdict, diagnostic,
//! designator, or any existing artifact's bytes (pinned in tests/apidocs.rs).

use crate::ast::{
    self, FnParamTy, GenericBound, GenericDefault, MountHoleGeom, PadDrill, PadPaste, SilkFill,
    SilkGraphic, SilkItem, SpecValue, Stmt,
};
use crate::emit::geom;
use crate::emit::json::json_str;
use crate::pipeline::Checked;
use crate::resolve::{short, World};
use crate::span::SourceMap;
use std::collections::BTreeSet;

/// Bumped only on a breaking change to this schema's *shape*.
pub const SCHEMA_VERSION: u32 = 1;

/// The `[package]` metadata recorded in the document header.
pub struct PackageMeta<'a> {
    /// The manifest name, UNSANITIZED (`@st/stm32`), as the registry knows it.
    pub name: &'a str,
    pub version: &'a str,
    pub description: Option<&'a str>,
    pub license: Option<&'a str>,
    pub repository: Option<&'a str>,
}

/// One resolved dependency, in pipeline order (std first, then name order).
pub struct DepMeta {
    /// Unsanitized registry name.
    pub name: String,
    pub version: String,
    /// Whether the dependency's `.cohdl` files live under `src/` (the
    /// published layout) — a bare directory of files (the `--std` override
    /// escape hatch) has no `src/` segment in its tar paths.
    pub src_layout: bool,
}

/// The rendered document plus the item count (for CLI reporting).
pub struct Rendered {
    pub json: String,
    pub items: usize,
}

// ---------------------------------------------------------------------------
// A minimal JSON value tree. The existing emitters build strings directly;
// this document nests deeply enough (items → footprint → silk → points) that
// explicit comma/indent bookkeeping would be the main bug surface. Field
// order is the insertion order of each `Vec` — fixed by construction — so
// output stays byte-stable.

enum Val {
    /// Pre-rendered token (numbers, booleans).
    Raw(String),
    Str(String),
    Arr(Vec<Val>),
    Obj(Vec<(&'static str, Val)>),
}

fn raw(s: impl Into<String>) -> Val {
    Val::Raw(s.into())
}

fn s(v: impl Into<String>) -> Val {
    Val::Str(v.into())
}

fn strs<I: IntoIterator<Item = String>>(items: I) -> Val {
    Val::Arr(items.into_iter().map(Val::Str).collect())
}

fn write_val(out: &mut String, v: &Val, indent: usize) {
    match v {
        Val::Raw(t) => out.push_str(t),
        Val::Str(t) => out.push_str(&json_str(t)),
        Val::Arr(items) => {
            if items.is_empty() {
                out.push_str("[]");
                return;
            }
            out.push_str("[\n");
            let pad = " ".repeat(indent + 2);
            for (i, item) in items.iter().enumerate() {
                out.push_str(&pad);
                write_val(out, item, indent + 2);
                out.push_str(if i + 1 < items.len() { ",\n" } else { "\n" });
            }
            out.push_str(&" ".repeat(indent));
            out.push(']');
        }
        Val::Obj(fields) => {
            if fields.is_empty() {
                out.push_str("{}");
                return;
            }
            out.push_str("{\n");
            let pad = " ".repeat(indent + 2);
            for (i, (key, val)) in fields.iter().enumerate() {
                out.push_str(&pad);
                out.push_str(&json_str(key));
                out.push_str(": ");
                write_val(out, val, indent + 2);
                out.push_str(if i + 1 < fields.len() { ",\n" } else { "\n" });
            }
            out.push_str(&" ".repeat(indent));
            out.push('}');
        }
    }
}

// ---------------------------------------------------------------------------
// Small shared projections

fn root_of(fq: &str) -> &str {
    fq.split("::").next().unwrap_or(fq)
}

/// A file display name with `/` separators regardless of platform — the
/// same normalization `pipeline::infer_module` applies, and the separator
/// tar paths (and therefore `GET /api/doc?path=`) always use. Emitted
/// bytes must not depend on the build platform.
fn norm_display(d: &str) -> String {
    d.replace('\\', "/")
}

/// `module` = the fq path minus its last segment.
fn module_of(fq: &str) -> &str {
    fq.rsplit_once("::").map(|(m, _)| m).unwrap_or(fq)
}

fn mm(v: &crate::units::UnitValue) -> Val {
    s(geom::mm(v))
}

fn mm_pair(x: &crate::units::UnitValue, y: &crate::units::UnitValue) -> Val {
    Val::Arr(vec![mm(x), mm(y)])
}

fn mm_list(vs: &[crate::units::UnitValue]) -> Val {
    Val::Arr(vs.iter().map(mm).collect())
}

/// RFC-033: whether an item's signature or body uses M2 syntax — any
/// `GenericBound::Int`, `Stmt::Const`/`Stmt::For`, layout consts/loops, or
/// a non-literal `Expr` anywhere in its signature/body. Drives the per-
/// document `schema_version` (2 iff any emitted item uses M2).
pub fn item_uses_m2(item_fq: &str, world: &World) -> bool {
    let stmts_m2 = |body: &[Stmt]| body.iter().any(stmt_uses_m2);
    let generics_m2 = |gs: &[ast::GenericParam]| {
        gs.iter()
            .any(|g| matches!(g.bound, ast::GenericBound::Int(_)))
    };
    if let Some(f) = world.fns.get(item_fq) {
        generics_m2(&f.generics) || stmts_m2(&f.body)
    } else if let Some(sd) = world.subdesigns.get(item_fq) {
        generics_m2(&sd.generics) || stmts_m2(&sd.body)
    } else if let Some(d) = world.designs.get(item_fq) {
        stmts_m2(&d.body)
    } else {
        false
    }
}

fn stmt_uses_m2(stmt: &Stmt) -> bool {
    match stmt {
        Stmt::Const(_) | Stmt::For(_) => true,
        Stmt::Clause(_) | Stmt::Sequence(_) => false,
        Stmt::Layout(b) => {
            !b.consts.is_empty()
                || !b.loops.is_empty()
                || b.placements.iter().any(|p| {
                    expr_uses_m2(&p.at.0)
                        || expr_uses_m2(&p.at.1)
                        || p.rotate.as_ref().is_some_and(expr_uses_m2)
                        || p.path
                            .iter()
                            .any(|seg| seg.index.as_ref().is_some_and(|(e, _)| expr_uses_m2(e)))
                })
        }
        Stmt::Inst(i) => {
            i.array_len.as_ref().is_some_and(|(e, _)| expr_uses_m2(e))
                || i.ty.generic_args.iter().any(generic_arg_uses_m2)
                || i.phys.iter().any(|attr| match attr {
                    ast::PhysAttr::Bypass { index, .. } => {
                        index.as_ref().is_some_and(|(e, _)| expr_uses_m2(e))
                    }
                    _ => false,
                })
        }
        Stmt::SubdesignUse(u) => {
            u.array_len.as_ref().is_some_and(|(e, _)| expr_uses_m2(e))
                || u.ty.generic_args.iter().any(generic_arg_uses_m2)
                || u.conns.iter().any(|c| pin_ref_uses_m2(&c.value))
        }
        Stmt::Net(n) => n.members.iter().any(pin_ref_uses_m2),
        Stmt::Nc(n) => n.members.iter().any(pin_ref_uses_m2),
        Stmt::Call(c) => {
            c.generic_args.iter().any(generic_arg_uses_m2) || c.args.iter().any(pin_ref_uses_m2)
        }
    }
}

fn generic_arg_uses_m2(arg: &ast::GenericArg) -> bool {
    matches!(arg, ast::GenericArg::Expr(e) if expr_uses_m2(e))
}

fn pin_ref_uses_m2(pin: &ast::PinRef) -> bool {
    pin.index.as_ref().is_some_and(|sel| match sel {
        ast::IndexSel::Single(e, _) => expr_uses_m2(e),
        ast::IndexSel::Range {
            start, end, step, ..
        } => expr_uses_m2(start) || expr_uses_m2(end) || step.as_ref().is_some_and(expr_uses_m2),
        ast::IndexSel::List(es, _) => es.iter().any(expr_uses_m2),
    })
}

fn expr_uses_m2(e: &ast::Expr) -> bool {
    // Signed literals are already assembled by the parser. Length literals
    // also occur in legacy placements and generic arguments. Parentheses,
    // unlike literals, are new syntax even when their value is a literal.
    !matches!(e, ast::Expr::Int(..) | ast::Expr::Length(..))
}

/// RFC-033: the fmt-canonical body text of an M2 item — format the item's
/// whole source file with `crate::fmt::format_source`, re-parse the
/// formatted text, locate the same item by fq name, and slice from the
/// body's first statement to its last (byte offsets into the FORMATTED
/// text, so the slice is exact and uses the one formatter).
fn body_source(world: &World, sm: &SourceMap, fq: &str) -> Option<String> {
    let file = if let Some(f) = world.fns.get(fq) {
        f.name.span.file
    } else if let Some(sd) = world.subdesigns.get(fq) {
        sd.name.span.file
    } else if let Some(d) = world.designs.get(fq) {
        d.name.span.file
    } else {
        return None;
    };
    let file_text = sm.text(file);
    let formatted = crate::fmt::format_source("docs.cohdl", file_text).ok()?;
    // Re-parse and locate the same item by bare name (fq's last segment for
    // fns/subdesigns; designs are bare-named).
    let mut fsm = SourceMap::new();
    let fid = fsm.add_file("docs.cohdl", &formatted);
    let mut diags = crate::diag::Diagnostics::new();
    let tokens = crate::lex::lex(fid, fsm.text(fid), &mut diags);
    let ast = crate::parse::parse(tokens, &mut diags);
    let short_name = fq.rsplit("::").next().unwrap_or(fq);
    let mut body_range: Option<(usize, usize)> = None;
    for item in &ast.items {
        let hit = match &item.kind {
            ast::ItemKind::Fn(f) => f.name.name == short_name,
            ast::ItemKind::Subdesign(sd) => sd.name.name == short_name,
            ast::ItemKind::Design(d) => d.name.name == short_name,
            _ => false,
        };
        if hit {
            let body = match &item.kind {
                ast::ItemKind::Fn(f) => &f.body,
                ast::ItemKind::Subdesign(sd) => &sd.body,
                ast::ItemKind::Design(d) => &d.body,
                _ => unreachable!(),
            };
            let Some(first) = body.first() else {
                return Some(String::new());
            };
            let last = body.last().expect("nonempty body");
            body_range = Some((first.span().start as usize, last.span().end as usize));
            break;
        }
    }
    let (start, end) = body_range?;
    let bytes = formatted.as_bytes();
    // Slice from the body's first statement start to the last statement end,
    // then trim to the enclosing braces' content boundaries.
    let start = start.min(bytes.len());
    let end = end.min(bytes.len());
    Some(formatted[start..end].to_string())
}

fn generics_val(generics: &[ast::GenericParam]) -> Val {
    Val::Arr(
        generics
            .iter()
            .map(|g| {
                let mut fields: Vec<(&'static str, Val)> = vec![("name", s(&g.name.name))];
                let bound = match &g.bound {
                    GenericBound::Unit(u) => Val::Obj(vec![("unit", s(u.unit.type_name()))]),
                    GenericBound::Traits(ts) => {
                        Val::Obj(vec![("traits", strs(ts.iter().map(|t| t.name.clone())))])
                    }
                    // RFC-033: `{"const": "Int"}` (schema finalized in Task 14).
                    GenericBound::Int(_) => Val::Obj(vec![("const", s("Int"))]),
                };
                fields.push(("bound", bound));
                match &g.default {
                    Some(GenericDefault::Unit(default, _)) => {
                        fields.push(("default", s(&default.text)))
                    }
                    Some(GenericDefault::Int(n, _)) => fields.push(("default", raw(n.to_string()))),
                    None => {}
                }
                Val::Obj(fields)
            })
            .collect(),
    )
}

fn generic_arg_text(arg: &ast::GenericArg) -> String {
    match arg {
        ast::GenericArg::Unit(v, _) => v.text.clone(),
        ast::GenericArg::Name(id) => id.name.clone(),
        ast::GenericArg::Number(n, _) => n.clone(),
        // RFC-033: preserve the expression, including unbound generics.
        ast::GenericArg::Expr(e) => ast::expr_text(e),
    }
}

/// The shared inst/call/net summary of a fn or design body.
fn body_summary(body: &[Stmt]) -> Vec<(&'static str, Val)> {
    let mut insts = Vec::new();
    let mut calls: BTreeSet<String> = BTreeSet::new();
    let mut nets = 0usize;
    for stmt in body {
        match stmt {
            Stmt::Inst(i) => {
                let mut fields: Vec<(&'static str, Val)> =
                    vec![("name", s(&i.name.name)), ("type", s(&i.ty.name.name))];
                if let Some((ast::Expr::Int(len, _), _)) = &i.array_len {
                    fields.push(("array", raw(len.to_string())));
                }
                if !i.ty.generic_args.is_empty() {
                    fields.push(("args", strs(i.ty.generic_args.iter().map(generic_arg_text))));
                }
                if let Some(v) = &i.ty.variant {
                    fields.push(("variant", s(&v.name)));
                }
                insts.push(Val::Obj(fields));
            }
            Stmt::Call(c) => {
                calls.insert(c.callee.name.clone());
            }
            // RFC-032: a use site rides the inst list with its own kind
            // marker — a retained node, not a physical instance.
            Stmt::SubdesignUse(u) => {
                let mut fields: Vec<(&'static str, Val)> = vec![
                    ("name", s(&u.name.name)),
                    ("type", s(&u.ty.name.name)),
                    ("kind", s("subdesign")),
                ];
                if let Some((ast::Expr::Int(len, _), _)) = &u.array_len {
                    fields.push(("array", raw(len.to_string())));
                }
                if !u.ty.generic_args.is_empty() {
                    fields.push(("args", strs(u.ty.generic_args.iter().map(generic_arg_text))));
                }
                insts.push(Val::Obj(fields));
            }
            Stmt::Net(_) => nets += 1,
            Stmt::Nc(_) | Stmt::Layout(_) => {}
            // RFC-033: const/for bodies ride body_source (Task 14).
            Stmt::Const(_) | Stmt::For(_) => {}
            Stmt::Clause(_) | Stmt::Sequence(_) => {}
        }
    }
    let mut out: Vec<(&'static str, Val)> = Vec::new();
    if !insts.is_empty() {
        out.push(("insts", Val::Arr(insts)));
    }
    if !calls.is_empty() {
        out.push(("calls", strs(calls)));
    }
    out.push(("nets", raw(nets.to_string())));
    out
}

fn avl_entry_val(entry: &ast::AvlEntry) -> Val {
    let mut fields: Vec<(&'static str, Val)> = vec![(
        "fields",
        Val::Arr(
            entry
                .fields
                .iter()
                .map(|f| Val::Obj(vec![("name", s(&f.name.name)), ("value", s(&f.value))]))
                .collect(),
        ),
    )];
    if let Some(fp) = &entry.footprint {
        fields.push(("footprint", s(&fp.name)));
    }
    fields.push((
        "suppliers",
        Val::Arr(
            entry
                .suppliers
                .iter()
                .map(|binding| {
                    let at = binding
                        .at
                        .as_ref()
                        .and_then(|(x, y)| Some((x.value.as_ref()?, y.value.as_ref()?)))
                        .map(|(x, y)| {
                            Val::Arr(vec![
                                s(format!("{}mm", geom::mm(x))),
                                s(format!("{}mm", geom::mm(y))),
                            ])
                        })
                        .unwrap_or_else(|| strs(["0mm".to_string(), "0mm".to_string()]));
                    let rotate = binding
                        .rotate
                        .as_ref()
                        .and_then(|(angle, _)| angle.parse::<i32>().ok())
                        .unwrap_or(0);
                    Val::Obj(vec![
                        ("supplier", s(&binding.supplier.name)),
                        ("pn", s(&binding.part_number)),
                        ("at", at),
                        ("rotate", raw(rotate.to_string())),
                    ])
                })
                .collect(),
        ),
    ));
    Val::Obj(fields)
}

fn pin_rows(pins: &[ast::DevicePin]) -> Val {
    Val::Arr(
        pins.iter()
            .map(|p| {
                Val::Obj(vec![
                    ("name", s(&p.name.name)),
                    ("obligation", s(p.obligation.keyword())),
                    ("numbers", strs(p.numbers.iter().map(|n| n.text.clone()))),
                    ("role", s(p.role_or_default().name())),
                ])
            })
            .collect(),
    )
}

fn spec_rows(fields: &[&ast::DeviceSpecField]) -> Val {
    Val::Arr(
        fields
            .iter()
            .map(|f| {
                let mut row: Vec<(&'static str, Val)> = vec![("name", s(&f.name.name))];
                match &f.value {
                    SpecValue::Lit(v, _) => row.push(("value", s(&v.text))),
                    SpecValue::GenericRef(g) => row.push(("generic", s(&g.name))),
                }
                Val::Obj(row)
            })
            .collect(),
    )
}

fn courtyard_val(c: &ast::Courtyard) -> Val {
    Val::Obj(vec![
        ("shape", s(c.shape.0.name())),
        ("at", mm_pair(&c.at.0, &c.at.1)),
        ("size", mm_list(&c.size)),
    ])
}

// ---------------------------------------------------------------------------
// Kind payloads

fn trait_payload(world: &World, fq: &str, t: &ast::TraitDef) -> Val {
    let _ = (world, fq);
    let mut fields: Vec<(&'static str, Val)> = vec![(
        "super_traits",
        strs(t.super_traits.iter().map(|st| st.name.clone())),
    )];
    if let Some((prefix, _)) = &t.designator_prefix {
        fields.push(("designator_prefix", s(prefix)));
    }
    fields.push((
        "pins",
        Val::Arr(
            t.pins
                .iter()
                .map(|p| {
                    Val::Obj(vec![
                        ("name", s(&p.name.name)),
                        ("obligation", s(p.obligation.keyword())),
                    ])
                })
                .collect(),
        ),
    ));
    fields.push((
        "specs",
        Val::Arr(
            t.specs
                .iter()
                .map(|f| {
                    Val::Obj(vec![
                        ("name", s(&f.name.name)),
                        ("type", s(f.ty.unit.type_name())),
                    ])
                })
                .collect(),
        ),
    ));
    Val::Obj(fields)
}

/// RFC-036 draft contract clauses on a declaration, additive: the field is
/// present only when the declaration carries a clause (or sequence), so every
/// clause-free document keeps its bytes. Expressions travel as canonical text
/// (`clause_text`), the same form `cohdl fmt` prints.
fn clause_fields(clauses: &[&ast::Clause], body: &[Stmt]) -> Vec<(&'static str, Val)> {
    let mut out = Vec::new();
    if !clauses.is_empty() {
        let mut sorted: Vec<&ast::Clause> = clauses.to_vec();
        sorted.sort_by_key(|c| c.kind);
        out.push((
            "clauses",
            Val::Arr(
                sorted
                    .iter()
                    .map(|c| {
                        let mut f: Vec<(&'static str, Val)> =
                            vec![("kind", s(c.kind.keyword())), ("name", s(&c.name.name))];
                        if !c.params.is_empty() {
                            f.push((
                                "params",
                                Val::Arr(
                                    c.params
                                        .iter()
                                        .map(|p| {
                                            Val::Obj(vec![
                                                ("name", s(&p.name.name)),
                                                ("type", s(p.ty.unit.type_name())),
                                            ])
                                        })
                                        .collect(),
                                ),
                            ));
                        }
                        if let Some(t) = &c.ty {
                            f.push(("type", s(t.unit.type_name())));
                        }
                        if let Some((src, _)) = &c.source {
                            f.push(("source", s(src)));
                        }
                        f.push(("text", s(ast::clause_text(c))));
                        Val::Obj(f)
                    })
                    .collect(),
            ),
        ));
    }
    let seqs: Vec<Val> = body
        .iter()
        .filter_map(|st| match st {
            Stmt::Sequence(q) => Some(Val::Obj(vec![
                ("name", s(&q.name.name)),
                ("items", strs(q.items.iter().map(ast::seq_item_text))),
            ])),
            _ => None,
        })
        .collect();
    if !seqs.is_empty() {
        out.push(("sequences", Val::Arr(seqs)));
    }
    out
}

fn body_clause_refs(body: &[Stmt]) -> Vec<&ast::Clause> {
    body.iter()
        .filter_map(|st| match st {
            Stmt::Clause(c) => Some(c),
            _ => None,
        })
        .collect()
}

fn device_payload(world: &World, fq: &str, d: &ast::DeviceDef) -> Val {
    let mut fields: Vec<(&'static str, Val)> = Vec::new();
    if !d.generics.is_empty() {
        fields.push(("generics", generics_val(&d.generics)));
    }
    if !d.variants.is_empty() {
        fields.push(("variants", strs(d.variants.iter().map(|v| v.name.clone()))));
    }
    fields.push(("designator_prefix", s(world.designator_prefix(fq))));

    // Render-ready per-variant views: what an instantiation of that variant
    // sees (merged specs per RFC-008), one unlabeled entry for a variant-less
    // device.
    let variants: Vec<Option<&str>> = if d.variants.is_empty() {
        vec![None]
    } else {
        d.variants.iter().map(|v| Some(v.name.as_str())).collect()
    };
    fields.push((
        "pins",
        Val::Arr(
            variants
                .iter()
                .map(|v| {
                    let mut entry: Vec<(&'static str, Val)> = Vec::new();
                    if let Some(v) = v {
                        entry.push(("variant", s(*v)));
                    }
                    entry.push(("pins", pin_rows(d.pins_for(*v))));
                    Val::Obj(entry)
                })
                .collect(),
        ),
    ));
    fields.push((
        "specs",
        Val::Arr(
            variants
                .iter()
                .map(|v| {
                    let mut entry: Vec<(&'static str, Val)> = Vec::new();
                    if let Some(v) = v {
                        entry.push(("variant", s(*v)));
                    }
                    entry.push(("fields", spec_rows(&d.spec_fields_for(*v))));
                    Val::Obj(entry)
                })
                .collect(),
        ),
    ));
    let clauses: Vec<&ast::Clause> = d.clauses.iter().collect();
    fields.extend(clause_fields(&clauses, &[]));
    Val::Obj(fields)
}

fn fn_payload(f: &ast::FnDef) -> Val {
    let mut fields: Vec<(&'static str, Val)> = Vec::new();
    if !f.generics.is_empty() {
        fields.push(("generics", generics_val(&f.generics)));
    }
    fields.push((
        "params",
        Val::Arr(
            f.params
                .iter()
                .map(|p| {
                    let ty = match &p.ty {
                        FnParamTy::Pin(_) => Val::Obj(vec![("kind", s("pin"))]),
                        FnParamTy::Generic(g) => {
                            Val::Obj(vec![("kind", s("generic")), ("name", s(&g.name))])
                        }
                        FnParamTy::ImplTrait(ts, _) => Val::Obj(vec![
                            ("kind", s("impl")),
                            ("traits", strs(ts.iter().map(|t| t.name.clone()))),
                        ]),
                    };
                    Val::Obj(vec![("name", s(&p.name.name)), ("type", ty)])
                })
                .collect(),
        ),
    ));
    fields.extend(body_summary(&f.body));
    Val::Obj(fields)
}

/// RFC-032: a subdesign's typed surface — generics, ports, body summary.
fn subdesign_payload(sd: &ast::SubdesignDef) -> Val {
    let mut fields: Vec<(&'static str, Val)> = Vec::new();
    if !sd.generics.is_empty() {
        fields.push(("generics", generics_val(&sd.generics)));
    }
    fields.push((
        "ports",
        Val::Arr(
            sd.ports
                .iter()
                .map(|p| {
                    Val::Obj(vec![
                        ("name", s(&p.name.name)),
                        ("obligation", s(p.obligation.keyword())),
                    ])
                })
                .collect(),
        ),
    ));
    fields.extend(body_summary(&sd.body));
    fields.extend(clause_fields(&body_clause_refs(&sd.body), &sd.body));
    Val::Obj(fields)
}

fn part_payload(p: &ast::PartDef) -> Val {
    let mut fields: Vec<(&'static str, Val)> = vec![("device", s(&p.device.name.name))];
    if !p.device.generic_args.is_empty() {
        fields.push((
            "args",
            strs(p.device.generic_args.iter().map(generic_arg_text)),
        ));
    }
    if let Some(v) = &p.device.variant {
        fields.push(("variant", s(&v.name)));
    }
    fields.push(("primary", avl_entry_val(&p.primary)));
    if !p.alts.is_empty() {
        fields.push(("alts", Val::Arr(p.alts.iter().map(avl_entry_val).collect())));
    }
    fields.extend(clause_fields(&p.clauses.iter().collect::<Vec<_>>(), &[]));
    Val::Obj(fields)
}

fn pad_payload(p: &ast::PadDef) -> Val {
    let mut fields: Vec<(&'static str, Val)> = Vec::new();
    if let Some((shape, _)) = &p.shape {
        fields.push(("shape", s(shape.name())));
    }
    if !p.size.is_empty() {
        fields.push(("size", mm_list(&p.size)));
    }
    if let Some((layer, _)) = &p.layer {
        fields.push(("layer", s(layer.name())));
    }
    if let Some((plating, _)) = &p.plating {
        fields.push(("plating", s(plating.name())));
    }
    if let Some((drill, _)) = &p.drill {
        let v = match drill {
            PadDrill::Round(d) => Val::Obj(vec![("round", mm(d))]),
            PadDrill::Slot(w, l) => Val::Obj(vec![("slot", Val::Arr(vec![mm(w), mm(l)]))]),
        };
        fields.push(("drill", v));
    }
    if let Some((corner, cut, _)) = &p.chamfer {
        fields.push((
            "chamfer",
            Val::Obj(vec![("corner", s(corner.name())), ("cut", mm(cut))]),
        ));
    }
    if let Some((r, _)) = &p.corner_radius {
        fields.push(("corner_radius", mm(r)));
    }
    if let Some((m, _)) = &p.mask_expansion {
        fields.push(("mask_expansion", mm(m)));
    }
    if let Some((paste, _)) = &p.paste {
        let v = match paste {
            PadPaste::None => s("none"),
            PadPaste::Rect(w, h) => Val::Obj(vec![("rect", Val::Arr(vec![mm(w), mm(h)]))]),
            PadPaste::Circle(diameter) => Val::Obj(vec![("circle", mm(diameter))]),
            PadPaste::SegmentedAnnulus(vals) => Val::Obj(vec![(
                "segmented_annulus",
                Val::Arr(vals.iter().map(mm).collect()),
            )]),
        };
        fields.push(("paste", v));
    }
    Val::Obj(fields)
}

fn silk_graphic_val(g: &SilkGraphic) -> Val {
    match g {
        SilkGraphic::Line { from, to, width } => Val::Obj(vec![
            ("kind", s("line")),
            ("from", mm_pair(&from.0, &from.1)),
            ("to", mm_pair(&to.0, &to.1)),
            ("width", mm(width)),
        ]),
        SilkGraphic::Circle {
            at,
            radius,
            width,
            fill,
        } => Val::Obj(vec![
            ("kind", s("circle")),
            ("at", mm_pair(&at.0, &at.1)),
            ("radius", mm(radius)),
            ("width", mm(width)),
            (
                "fill",
                raw(if *fill == SilkFill::Solid {
                    "true"
                } else {
                    "false"
                }),
            ),
        ]),
        SilkGraphic::Arc {
            at,
            radius,
            start_angle,
            end_angle,
            width,
        } => Val::Obj(vec![
            ("kind", s("arc")),
            ("at", mm_pair(&at.0, &at.1)),
            ("radius", mm(radius)),
            ("start_angle", raw(start_angle.to_string())),
            ("end_angle", raw(end_angle.to_string())),
            ("width", mm(width)),
        ]),
        SilkGraphic::Polygon { points, fill } => Val::Obj(vec![
            ("kind", s("polygon")),
            (
                "points",
                Val::Arr(points.iter().map(|(x, y)| mm_pair(x, y)).collect()),
            ),
            (
                "fill",
                raw(if *fill == SilkFill::Solid {
                    "true"
                } else {
                    "false"
                }),
            ),
        ]),
    }
}

fn footprint_payload(world: &World, fp: &ast::FootprintDef) -> Val {
    if crate::check::footprints::is_placeholder(fp) {
        return Val::Obj(vec![("placeholder", raw("true"))]);
    }
    let mut fields: Vec<(&'static str, Val)> = vec![("placeholder", raw("false"))];
    fields.push((
        "pads",
        Val::Arr(
            fp.pads
                .iter()
                .map(|place| {
                    let mut row: Vec<(&'static str, Val)> = vec![
                        ("number", s(&place.number.text)),
                        ("pad", s(&place.pad.name)),
                        ("x", mm(&place.x)),
                        ("y", mm(&place.y)),
                    ];
                    if place.rotate != 0 && place.rotate != u16::MAX {
                        row.push(("rotate", raw(place.rotate.to_string())));
                    }
                    Val::Obj(row)
                })
                .collect(),
        ),
    ));
    if !fp.mount_holes.is_empty() {
        fields.push((
            "mount_holes",
            Val::Arr(
                fp.mount_holes
                    .iter()
                    .map(|mh| {
                        let mut row: Vec<(&'static str, Val)> = vec![
                            ("number", s(&mh.number.text)),
                            ("plating", s(mh.plating.name())),
                            ("shape", s(mh.shape_or_default().name())),
                            ("x", mm(&mh.x)),
                            ("y", mm(&mh.y)),
                        ];
                        match &mh.geom {
                            MountHoleGeom::Diameter(d) => row.push(("diameter", mm(d))),
                            MountHoleGeom::Size(vs, _) => row.push(("size", mm_list(vs))),
                        }
                        Val::Obj(row)
                    })
                    .collect(),
            ),
        ));
    }
    if let Some(c) = &fp.courtyard {
        fields.push(("courtyard", courtyard_val(c)));
    }
    if let Some(w) = &fp.window {
        fields.push(("window", courtyard_val(w)));
    }
    if !fp.keepouts.is_empty() {
        fields.push((
            "keepouts",
            Val::Arr(
                fp.keepouts
                    .iter()
                    .map(|k| {
                        Val::Obj(vec![
                            ("region", courtyard_val(k)),
                            ("layers", s("all_copper")),
                            (
                                "prohibits",
                                Val::Arr(
                                    ["tracks", "vias", "pads", "copper_pours", "components"]
                                        .into_iter()
                                        .map(s)
                                        .collect(),
                                ),
                            ),
                        ])
                    })
                    .collect(),
            ),
        ));
    }
    if let Some((x, y, _)) = &fp.silkscreen_ref {
        fields.push(("silkscreen_ref", Val::Obj(vec![("at", mm_pair(x, y))])));
    }
    if let Some(block) = &fp.silkscreen {
        let markers: Vec<Val> = block
            .items
            .iter()
            .filter_map(|item| match item {
                SilkItem::Pin1Marker { pad, shape, .. } => Some(Val::Obj(vec![
                    ("kind", s("pin_1_marker")),
                    ("pad", s(&pad.text)),
                    (
                        "shape",
                        s(match shape {
                            ast::Pin1Shape::Dot => "dot",
                            ast::Pin1Shape::Triangle => "triangle",
                        }),
                    ),
                ])),
                SilkItem::PolarityMarker {
                    cathode_pad, shape, ..
                } => Some(Val::Obj(vec![
                    ("kind", s("polarity_marker")),
                    ("pad", s(&cathode_pad.text)),
                    (
                        "shape",
                        s(match shape {
                            ast::PolarityShape::Band => "band",
                            ast::PolarityShape::Arrow => "arrow",
                        }),
                    ),
                ])),
                SilkItem::Graphic(..) => None,
            })
            .collect();
        if !markers.is_empty() {
            fields.push(("markers", Val::Arr(markers)));
        }
    }
    // The EXPANDED graphics — the identical projection both geometry emitters
    // consume (markers already resolved to primitives with the compiler's own
    // standoff/size math).
    let silk = crate::emit::silk::graphics(world, fp);
    if !silk.is_empty() {
        fields.push((
            "silk",
            Val::Arr(silk.iter().map(silk_graphic_val).collect()),
        ));
    }
    Val::Obj(fields)
}

fn design_payload(d: &ast::DesignDef) -> Val {
    let mut fields = body_summary(&d.body);
    fields.extend(clause_fields(&body_clause_refs(&d.body), &d.body));
    Val::Obj(fields)
}

// ---------------------------------------------------------------------------
// Items

struct ItemRef<'a> {
    /// The symbol-table key: fq path, or the bare name for a design.
    fq: &'a str,
    kind: &'static str,
    is_pub: bool,
    span: crate::span::Span,
    /// The key `World.docs`/`World.intents` use (module::name — differs from
    /// `fq` only for designs, whose symbol key is bare).
    meta_key: String,
    module: String,
}

fn item_val(world: &World, sm: &SourceMap, item: &ItemRef<'_>, file: String) -> Val {
    let line = sm.line_col(item.span.file, item.span.start).line;
    let mut fields: Vec<(&'static str, Val)> = vec![
        ("fq", s(item.fq)),
        ("name", s(short(item.fq))),
        ("kind", s(item.kind)),
        ("pub", raw(if item.is_pub { "true" } else { "false" })),
        ("module", s(&item.module)),
        ("file", s(file)),
        ("line", raw(line.to_string())),
    ];
    if let Some(intent) = world.intents.get(&item.meta_key) {
        fields.push(("intent", s(intent)));
    }
    if let Some(docs) = world.docs.get(&item.meta_key) {
        fields.push(("docs", strs(docs.iter().cloned())));
    }
    let payload: Option<(&'static str, Val)> = match item.kind {
        "trait" => world
            .traits
            .get(item.fq)
            .map(|t| ("trait", trait_payload(world, item.fq, t))),
        "device" => world
            .devices
            .get(item.fq)
            .map(|d| ("device", device_payload(world, item.fq, d))),
        "fn" => world.fns.get(item.fq).map(|f| ("fn", fn_payload(f))),
        "part" => world.parts.get(item.fq).map(|p| ("part", part_payload(p))),
        "pad" => world.pads.get(item.fq).map(|p| ("pad", pad_payload(p))),
        "footprint" => world
            .footprints
            .get(item.fq)
            .map(|f| ("footprint", footprint_payload(world, f))),
        "design" => world
            .designs
            .get(item.fq)
            .map(|d| ("design", design_payload(d))),
        "subdesign" => world
            .subdesigns
            .get(item.fq)
            .map(|sd| ("subdesign", subdesign_payload(sd))),
        _ => None,
    };
    if let Some((key, val)) = payload {
        fields.push((key, val));
    }
    Val::Obj(fields)
}

/// The dependency-owned declarations this package's previews need inlined:
/// pads referenced by local footprints, footprints (plus their pads) and
/// devices referenced by local parts.
fn foreign_fqs(world: &World, root: &str) -> BTreeSet<String> {
    let mut out = BTreeSet::new();
    let add_footprint_pads = |fp: &ast::FootprintDef, out: &mut BTreeSet<String>| {
        for place in &fp.pads {
            let pad_fq = &place.pad.name;
            if root_of(pad_fq) != root && world.pads.contains_key(pad_fq) {
                out.insert(pad_fq.clone());
            }
        }
    };
    for (fq, fp) in &world.footprints {
        if root_of(fq) == root {
            add_footprint_pads(fp, &mut out);
        }
    }
    for (fq, part) in &world.parts {
        if root_of(fq) != root {
            continue;
        }
        let device_fq = &part.device.name.name;
        if root_of(device_fq) != root && world.devices.contains_key(device_fq) {
            out.insert(device_fq.clone());
        }
        for entry in std::iter::once(&part.primary).chain(part.alts.iter()) {
            let Some(fp_ref) = &entry.footprint else {
                continue;
            };
            let fp_fq = &fp_ref.name;
            if root_of(fp_fq) == root {
                continue;
            }
            let Some(fp) = world.footprints.get(fp_fq) else {
                continue;
            };
            out.insert(fp_fq.clone());
            add_footprint_pads(fp, &mut out);
        }
    }
    out
}

/// A dependency file's display name (`<dep>/rel`) as the path inside that
/// package's own published tar (`src/rel` for the ordinary layout; bare
/// `rel` for a src-less directory of files).
fn foreign_file(display: &str, deps: &[DepMeta]) -> String {
    let display = norm_display(display);
    for dep in deps {
        if let Some(rel) = display.strip_prefix(&format!("{}/", dep.name)) {
            return if dep.src_layout {
                format!("src/{rel}")
            } else {
                rel.to_string()
            };
        }
    }
    display
}

// ---------------------------------------------------------------------------

/// Render the API-docs document for the checked package. `checked` must be
/// error-free (the caller refuses to emit on `diags.has_errors()`); `deps`
/// is the resolved dependency set in pipeline order.
pub fn render(checked: &Checked, pkg: &PackageMeta<'_>, deps: &[DepMeta]) -> Rendered {
    let world = &checked.world;
    let sm = &checked.sm;
    let root = crate::pipeline::package_root(pkg.name);
    let dep_names: Vec<String> = deps.iter().map(|d| d.name.clone()).collect();

    // --- package + dependencies -------------------------------------------
    let mut package_fields: Vec<(&'static str, Val)> = vec![
        ("name", s(pkg.name)),
        ("version", s(pkg.version)),
        ("root", s(&root)),
    ];
    if let Some(d) = pkg.description {
        package_fields.push(("description", s(d)));
    }
    if let Some(l) = pkg.license {
        package_fields.push(("license", s(l)));
    }
    if let Some(r) = pkg.repository {
        package_fields.push(("repository", s(r)));
    }
    let deps_val = Val::Arr(
        deps.iter()
            .map(|d| {
                Val::Obj(vec![
                    ("name", s(&d.name)),
                    ("version", s(&d.version)),
                    ("root", s(crate::pipeline::package_root(&d.name))),
                ])
            })
            .collect(),
    );

    // --- local items (symbols are fq-sorted; designs merge by bare name) ---
    let mut refs: Vec<ItemRef<'_>> = Vec::new();
    for (fq, sym) in &world.symbols {
        if root_of(fq) != root {
            continue;
        }
        refs.push(ItemRef {
            fq,
            kind: sym.kind,
            is_pub: sym.is_pub,
            span: sym.span,
            meta_key: fq.clone(),
            module: module_of(fq).to_string(),
        });
    }
    for (name, d) in &world.designs {
        let file = norm_display(sm.name(d.name.span.file));
        if !file.starts_with("src/") {
            continue; // a dependency's design — not this package's
        }
        // Designs are project-global and never importable; the explorer
        // treats them as visible. Their docs/intent keys are moduled even
        // though the design itself is bare-named.
        let module = crate::pipeline::infer_module(&root, &dep_names, &file).module;
        refs.push(ItemRef {
            fq: name,
            kind: "design",
            is_pub: true,
            span: d.name.span,
            meta_key: format!("{}::{}", module, name),
            module,
        });
    }
    refs.sort_by(|a, b| a.fq.cmp(b.fq));
    // RFC-033: schema 2 iff any emitted local or foreign item uses M2.
    let any_m2 = refs.iter().any(|r| item_uses_m2(r.fq, world))
        || foreign_fqs(world, &root)
            .iter()
            .any(|fq| item_uses_m2(fq, world));
    let schema_version = if any_m2 { 2 } else { 1 };
    // RFC-033: body_source needs the fmt-canonical text of each file that
    // declares an M2 item (format → re-parse → slice by fq).
    let items: Vec<Val> = refs
        .iter()
        .map(|r| {
            let file = norm_display(sm.name(r.span.file));
            let mut v = item_val(world, sm, r, file.clone());
            if item_uses_m2(r.fq, world) {
                if let Some(src) = body_source(world, sm, r.fq) {
                    if let Val::Obj(fields) = &mut v {
                        // An M2 item carries body_source and omits the
                        // insts/calls/nets summary — at the item level AND
                        // inside its payload object.
                        fields.retain(|(k, _)| !matches!(*k, "insts" | "calls" | "nets"));
                        for (k, pv) in fields.iter_mut() {
                            if matches!(*k, "fn" | "subdesign" | "design") {
                                if let Val::Obj(inner) = pv {
                                    inner.retain(|(ik, _)| {
                                        !matches!(*ik, "insts" | "calls" | "nets")
                                    });
                                }
                            }
                        }
                        fields.push(("body_source", s(&src)));
                    }
                }
            }
            v
        })
        .collect();
    let item_count = items.len();

    // --- impls declared in this package -----------------------------------
    let mut impl_entries: Vec<&ast::ImplDef> = world
        .impls
        .iter()
        .filter(|im| norm_display(sm.name(im.span.file)).starts_with("src/"))
        .collect();
    impl_entries.sort_by(|a, b| {
        (&a.trait_name.name, &a.device_name.name).cmp(&(&b.trait_name.name, &b.device_name.name))
    });
    let impls_val = Val::Arr(
        impl_entries
            .iter()
            .map(|im| {
                let line = sm.line_col(im.span.file, im.span.start).line;
                let mut fields: Vec<(&'static str, Val)> = vec![
                    ("trait", s(&im.trait_name.name)),
                    ("device", s(&im.device_name.name)),
                    ("file", s(norm_display(sm.name(im.span.file)))),
                    ("line", raw(line.to_string())),
                ];
                if let Some(resolved) = world
                    .resolved_impls
                    .get(&(im.trait_name.name.clone(), im.device_name.name.clone()))
                {
                    if !resolved.pin_map.is_empty() {
                        fields.push((
                            "pin_map",
                            Val::Arr(
                                resolved
                                    .pin_map
                                    .iter()
                                    .map(|(role, pin)| {
                                        Val::Obj(vec![("role", s(role)), ("pin", s(pin))])
                                    })
                                    .collect(),
                            ),
                        ));
                    }
                    if !resolved.spec_map.is_empty() {
                        fields.push((
                            "spec_map",
                            Val::Arr(
                                resolved
                                    .spec_map
                                    .iter()
                                    .map(|(field, spec)| {
                                        Val::Obj(vec![("field", s(field)), ("spec", s(spec))])
                                    })
                                    .collect(),
                            ),
                        ));
                    }
                }
                Val::Obj(fields)
            })
            .collect(),
    );

    // --- foreign items -----------------------------------------------------
    let foreign_val = Val::Arr(
        foreign_fqs(world, &root)
            .iter()
            .filter_map(|fq| {
                let sym = world.symbols.get(fq)?;
                let item = ItemRef {
                    fq,
                    kind: sym.kind,
                    is_pub: sym.is_pub,
                    span: sym.span,
                    meta_key: fq.clone(),
                    module: module_of(fq).to_string(),
                };
                let file = foreign_file(sm.name(sym.span.file), deps);
                Some(item_val(world, sm, &item, file))
            })
            .collect(),
    );

    // --- document ----------------------------------------------------------
    let doc = Val::Obj(vec![
        ("schema_version", raw(schema_version.to_string())),
        (
            "generator",
            s(format!("cohdl {}", env!("CARGO_PKG_VERSION"))),
        ),
        ("package", Val::Obj(package_fields)),
        ("dependencies", deps_val),
        ("items", Val::Arr(items)),
        ("impls", impls_val),
        ("foreign", foreign_val),
    ]);
    let mut json = String::new();
    write_val(&mut json, &doc, 0);
    json.push('\n');
    Rendered {
        json,
        items: item_count,
    }
}
