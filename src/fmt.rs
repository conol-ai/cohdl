//! RFC-009: `cohdl fmt` canonical form.
//!
//! A pure AST-to-text serializer: parse the source with the same lexer/parser
//! `check`/`build` use, then re-serialize deterministically. This is what makes
//! `fmt` idempotent (`fmt(fmt(x)) == fmt(x)`) and semantically inert (same
//! parse tree → same type-check verdict → same netlist bytes) *by
//! construction*, not by testing — two spellings of one construct parse to the
//! same AST node, and one AST node always serializes one way.
//!
//! Comments and author-placed blank lines are not in the AST, so they are
//! re-interleaved from their source line numbers: as the serializer walks the
//! AST it advances a line cursor, flushing full-line comments and preserved
//! blanks that precede each construct and re-attaching trailing comments to the
//! line of the construct they followed.
//!
//! `fmt` requires already-parsing source — it is a serializer, not a repair
//! tool. A pin missing its `[role]` bracket stays a parse error (RFC-008/E901);
//! `fmt` never papers over missing required syntax.
//!
//! Canonical form (the choices this file commits to, per RFC-009):
//! - 4-space indent; no tabs; no trailing whitespace; one trailing newline.
//! - `pins {}` / `spec {}` blocks: one declaration per line (the RFC's stated
//!   general rule). Pin obligation is always explicit (`required`/`optional`).
//! - `variants {}` and AVL `primary {}`/`alt {}`: inline, comma-space-separated.
//! - Empty `impl … {}`: one line.
//! - `net`/`nc` member lists wrap onto continuation lines aligned under the
//!   first member when the single line would exceed 100 columns.

use crate::ast::*;
use crate::diag::Diagnostics;
use crate::span::{FileId, SourceMap, Span};
use crate::units::UnitValue;
use std::collections::{BTreeMap, BTreeSet};

const INDENT: &str = "    ";
const WIDTH: usize = 100;

/// Canonical source text for a pad's drill: a bare diameter, or `(w, l)` for
/// a slot. One renderer shared by `fmt` and the LSP hover, so the two can
/// never drift apart.
pub fn pad_drill_text(d: &crate::ast::PadDrill) -> String {
    match d {
        crate::ast::PadDrill::Round(v) => v.text.clone(),
        crate::ast::PadDrill::Slot(w, l) => format!("({}, {})", w.text, l.text),
    }
}

/// Canonical text for one RFC-031 silkscreen primitive.
fn silk_graphic_text(g: &crate::ast::SilkGraphic) -> String {
    use crate::ast::{SilkFill, SilkGraphic};
    let fill = |f: &SilkFill, default: SilkFill| {
        if *f == default {
            String::new()
        } else {
            format!(" fill {}", f.name())
        }
    };
    match g {
        SilkGraphic::Line { from, to, width } => format!(
            "line from ({}, {}) to ({}, {}) width {}",
            from.0.text, from.1.text, to.0.text, to.1.text, width.text
        ),
        SilkGraphic::Circle {
            at,
            radius,
            width,
            fill: f,
        } => format!(
            "circle at ({}, {}) radius {} width {}{}",
            at.0.text,
            at.1.text,
            radius.text,
            width.text,
            fill(f, SilkFill::None)
        ),
        SilkGraphic::Arc {
            at,
            radius,
            start_angle,
            end_angle,
            width,
        } => format!(
            "arc at ({}, {}) radius {} start_angle {} end_angle {} width {}",
            at.0.text, at.1.text, radius.text, start_angle, end_angle, width.text
        ),
        SilkGraphic::Polygon { points, fill: f } => format!(
            "polygon [{}]{}",
            points
                .iter()
                .map(|(x, y)| format!("({}, {})", x.text, y.text))
                .collect::<Vec<_>>()
                .join(", "),
            fill(f, SilkFill::Solid)
        ),
    }
}

/// Format one source file into canonical form. Returns `Err` (the rendered
/// parse diagnostics) when the input does not parse — `fmt` never operates on
/// broken source.
pub fn format_source(name: &str, text: &str) -> Result<String, String> {
    let mut sm = SourceMap::new();
    let file = sm.add_file(name, text);
    let mut diags = Diagnostics::new();
    let tokens = crate::lex::lex(file, sm.text(file), &mut diags);
    let ast = crate::parse::parse(tokens, &mut diags);
    if diags.has_errors() {
        diags.sort(&sm);
        return Err(diags.render(&sm));
    }
    let comments = scan_comments(text);
    let mut f = Formatter {
        sm: &sm,
        file,
        c: comments,
        out: Vec::new(),
        cursor: 1,
    };
    f.file(&ast);
    Ok(f.finish())
}

// ---------------------------------------------------------------------------
// Comment / blank-line scan (the only text-level pass — it recovers what the
// AST discards, keyed by source line).

struct Comments {
    /// line → a comment that is the only content on its line.
    full_line: BTreeMap<u32, String>,
    /// line → a comment that trails code on its line.
    trailing: BTreeMap<u32, String>,
    /// lines that are entirely whitespace.
    blank: BTreeSet<u32>,
    max_line: u32,
}

fn scan_comments(text: &str) -> Comments {
    let mut full_line = BTreeMap::new();
    let mut trailing = BTreeMap::new();
    let mut blank = BTreeSet::new();
    let mut line_no = 0u32;
    for raw in text.split('\n') {
        line_no += 1;
        // Find `//` that is not inside a string literal. CoHDL strings cannot
        // contain a newline or an escaped quote (see the lexer), so a bare `"`
        // toggle is a faithful scanner.
        let bytes = raw.as_bytes();
        let mut in_str = false;
        let mut comment_at = None;
        let mut i = 0;
        while i < bytes.len() {
            match bytes[i] {
                b'"' => in_str = !in_str,
                b'/' if !in_str && bytes.get(i + 1) == Some(&b'/') => {
                    comment_at = Some(i);
                    break;
                }
                _ => {}
            }
            i += 1;
        }
        match comment_at {
            Some(idx) => {
                let comment = raw[idx..].trim_end().to_string();
                if raw[..idx].trim().is_empty() {
                    full_line.insert(line_no, comment);
                } else {
                    trailing.insert(line_no, comment);
                }
            }
            None if raw.trim().is_empty() => {
                blank.insert(line_no);
            }
            None => {}
        }
    }
    Comments {
        full_line,
        trailing,
        blank,
        max_line: line_no,
    }
}

// ---------------------------------------------------------------------------
// The serializer.

struct Formatter<'a> {
    sm: &'a SourceMap,
    file: FileId,
    c: Comments,
    out: Vec<String>,
    /// The next source line not yet accounted for (1-based).
    cursor: u32,
}

/// Layout syntax is stored by category in the AST. Keep references together
/// while printing so M2 blocks can follow source order without moving comments.
enum LayoutMember<'a> {
    Const(&'a ConstStmt),
    Constraint(&'a LayoutConstraint),
    Outline(&'a BoardOutline),
    Place(&'a Placement),
    For(&'a LayoutFor),
}

impl LayoutMember<'_> {
    fn span(&self) -> Span {
        match self {
            Self::Const(c) => c.span,
            Self::Constraint(c) => c.span(),
            Self::Outline(o) => o.span,
            Self::Place(p) => p.span,
            Self::For(f) => f.span,
        }
    }
}

impl Formatter<'_> {
    fn line_start(&self, span: Span) -> u32 {
        self.sm.line_col(self.file, span.start).line
    }
    fn line_end(&self, span: Span) -> u32 {
        self.sm.line_col(self.file, span.end).line
    }

    fn push(&mut self, indent: usize, text: impl AsRef<str>) {
        let mut s = INDENT.repeat(indent);
        s.push_str(text.as_ref());
        while s.ends_with(' ') {
            s.pop();
        }
        self.out.push(s);
    }

    /// Emit one blank line, collapsing runs (RFC-009: an author-placed blank is
    /// preserved — including immediately after an opening brace — and 2+
    /// consecutive blanks collapse to 1; only file-leading blanks are dropped).
    fn push_blank(&mut self) {
        match self.out.last() {
            None => {}
            Some(l) if l.is_empty() => {}
            _ => self.out.push(String::new()),
        }
    }

    /// Emit full-line comments and preserved blank lines occupying source lines
    /// `[cursor, before)`, then advance the cursor to `before`. Comments are
    /// consumed from the map — each source comment is emitted exactly once, by
    /// construction.
    fn flush_leading(&mut self, before: u32, indent: usize) {
        if before <= self.cursor {
            return;
        }
        let mut l = self.cursor;
        while l < before {
            if let Some(cmt) = self.c.full_line.remove(&l) {
                self.push(indent, cmt);
            } else if self.c.blank.contains(&l) {
                self.push_blank();
            }
            l += 1;
        }
        self.cursor = before;
    }

    /// Re-attach (and consume) a trailing comment sitting on source line
    /// `end_line` to the last emitted output line, and advance the cursor.
    fn attach_trailing(&mut self, end_line: u32) {
        if let Some(cmt) = self.c.trailing.remove(&end_line) {
            if let Some(last) = self.out.last_mut() {
                if !last.is_empty() {
                    last.push(' ');
                    last.push_str(&cmt);
                }
            }
        }
        self.cursor = self.cursor.max(end_line + 1);
    }

    /// Close out a leaf construct spanning source lines `[start, end]` (a
    /// statement, pin, or spec field): attach a trailing comment on its last
    /// line, then rescue any comment stranded on an *interior* line — a
    /// full-line comment inside a wrapped member list, or a trailing comment on
    /// a non-final line — by re-emitting it as a full-line comment (RFC-009:
    /// comments are never dropped; a reflowed statement cannot keep a comment
    /// mid-list, so it moves to its own line rather than vanishing). No-op for
    /// the common single-line construct (`start == end`).
    fn finish_construct(&mut self, start: u32, end: u32, indent: usize) {
        self.finish_construct_ext(start, end, indent, true);
    }

    /// `finish_construct` with control over the end-line trailing attach —
    /// deferred when a sibling construct continues on the same source line.
    fn finish_construct_ext(&mut self, start: u32, end: u32, indent: usize, attach_end: bool) {
        if attach_end {
            self.attach_trailing(end);
        }
        for l in start..end {
            if let Some(c) = self.c.full_line.remove(&l) {
                self.push(indent, c);
            } else if let Some(c) = self.c.trailing.remove(&l) {
                self.push(indent, c);
            }
        }
        let past = if attach_end { end + 1 } else { end };
        self.cursor = self.cursor.max(past);
    }

    /// For a construct that starts and ends on ONE source line, take that
    /// line's trailing comment out of circulation so no interior emitter
    /// steals it — the caller re-attaches it to the construct's LAST emitted
    /// line (`append_held`), preserving "this comment describes the whole
    /// construct" association.
    fn hold_line_comment(&mut self, start: u32, end: u32) -> Option<String> {
        if start == end {
            self.c.trailing.remove(&end)
        } else {
            None
        }
    }

    fn append_held(&mut self, held: Option<String>) {
        if let Some(c) = held {
            if let Some(last) = self.out.last_mut() {
                if !last.is_empty() {
                    last.push(' ');
                    last.push_str(&c);
                }
            }
        }
    }

    /// Any comment on a line strictly between `after` and `before`?
    fn has_comments_between(&self, after: u32, before: u32) -> bool {
        (after + 1..before)
            .any(|l| self.c.full_line.contains_key(&l) || self.c.trailing.contains_key(&l))
    }

    fn finish(mut self) -> String {
        // RFC-009 "never dropped" backstop: any comment not consumed by a
        // structural emitter (e.g. trailing a brace on its own line) is
        // appended at the end rather than lost. The emitters above handle
        // positioning for every common shape; this guarantees totality.
        let mut leftovers: Vec<(u32, String)> = self
            .c
            .full_line
            .iter()
            .map(|(l, c)| (*l, c.clone()))
            .chain(self.c.trailing.iter().map(|(l, c)| (*l, c.clone())))
            .collect();
        leftovers.sort_by_key(|(l, _)| *l);
        for (_, c) in leftovers {
            self.push(0, c);
        }
        while self.out.last().is_some_and(|l| l.is_empty()) {
            self.out.pop();
        }
        let mut s = self.out.join("\n");
        s.push('\n');
        s
    }

    // -- top level -----------------------------------------------------------

    fn file(&mut self, ast: &SourceFile) {
        let items = &ast.items;
        let mut i = 0;
        while i < items.len() {
            // RFC-016: a contiguous run of `use` imports is canonical when
            // sorted by path. Interior full-line comments pin the author's
            // order instead (comment preservation outranks sorting — the
            // formatter never separates a comment from its statement).
            if matches!(items[i].kind, ItemKind::Use(_)) {
                let mut j = i;
                while j < items.len() && matches!(items[j].kind, ItemKind::Use(_)) {
                    j += 1;
                }
                self.use_run(&items[i..j]);
                i = j;
                continue;
            }
            let item = &items[i];
            self.flush_leading(self.line_start(item.span), 0);
            let end = self.line_end(item.span);
            // A comment trailing a ONE-line item describes the whole item —
            // hold it so no interior emitter claims it, then re-attach to the
            // item's last emitted line.
            let held = self.hold_line_comment(self.line_start(item.span), end);
            self.item(item);
            self.append_held(held);
            // A trailing comment on a multi-line item's closing line.
            self.attach_trailing(end);
            i += 1;
        }
        // Any comments trailing the last item.
        self.flush_leading(self.c.max_line + 1, 0);
    }

    /// One contiguous run of `use` imports: sorted by path when no full-line
    /// comment BETWEEN imports pins the source order; each import keeps its
    /// own comments either way. A comment inside a single import's own
    /// (multi-line) path is that import's — it rides along when the run
    /// sorts, emitted just above its canonicalized one-line form (an
    /// interior-comment line has no in-line home after canonicalization).
    /// This keeps fmt(fmt(x)) == fmt(x): the pin/sort decision depends only
    /// on BETWEEN-import comments, which emission preserves in place.
    fn use_run(&mut self, run: &[Item]) {
        let first_line = self.line_start(run[0].span);
        let last_line = self.line_end(run[run.len() - 1].span);
        self.flush_leading(first_line, 0);
        // Line ranges each import's own span occupies.
        let intra: Vec<(u32, u32)> = run
            .iter()
            .map(|it| (self.line_start(it.span), self.line_end(it.span)))
            .collect();
        let has_between = (first_line + 1..=last_line).any(|l| {
            self.c.full_line.contains_key(&l) && !intra.iter().any(|(s, e)| l > *s && l <= *e)
        });
        let mut order: Vec<&Item> = run.iter().collect();
        if !has_between {
            order.sort_by_key(|it| match &it.kind {
                ItemKind::Use(u) => u.path_text(),
                _ => unreachable!("use_run only receives use items"),
            });
        }
        for it in order {
            if has_between {
                self.flush_leading(self.line_start(it.span), 0);
            }
            let (start, end) = (self.line_start(it.span), self.line_end(it.span));
            // Comments inside the import's own multi-line path: just above.
            for l in start + 1..=end {
                if let Some(c) = self.c.full_line.remove(&l) {
                    self.push(0, c);
                }
            }
            let ItemKind::Use(u) = &it.kind else {
                unreachable!("use_run only receives use items")
            };
            self.push(0, format!("use {};", u.path_text()));
            // Trailing comments on ANY of the import's source lines ride the
            // emitted line (a multi-line path collapses to one).
            for l in start..=end {
                self.attach_trailing(l);
            }
        }
        self.cursor = self.cursor.max(last_line + 1);
    }

    /// Emit a single-string opaque attribute (`#[NAME("...")]`) on its own line,
    /// preceding the declaration it annotates — RFC-012 `#[intent]` and RFC-013
    /// `#[placement_hint]`, same placement as `#[designator]`. Comment-aware:
    /// leading comments before the attribute stay before it, and a trailing
    /// comment on the attribute's own line survives.
    /// `stop_line` is where the annotated construct begins: a comment on that
    /// line belongs to the construct, not the attribute, so the attach is
    /// skipped when the attribute shares it.
    /// RFC-027: one physics attribute's canonical text.
    fn phys_attr_text(pa: &PhysAttr) -> String {
        match pa {
            PhysAttr::Ground {
                primary,
                region_pour,
                ..
            } => format!(
                "#[ground({}{})]",
                if *primary { "primary" } else { "secondary" },
                if *region_pour { ", region_pour" } else { "" }
            ),
            PhysAttr::HighCurrent {
                current,
                power_pour,
                ..
            } => format!(
                "#[high_current({}{})]",
                current.text,
                if *power_pour { ", power_pour" } else { "" }
            ),
            PhysAttr::Impedance {
                impedance,
                frequency,
                ..
            } => format!(
                "#[impedance({}, frequency: {})]",
                impedance.text, frequency.text
            ),
            PhysAttr::Bypass {
                inst,
                index,
                pin,
                capacitance,
                ..
            } => {
                let target = match index {
                    Some((e, _)) => format!("{}[{}]", inst.name, crate::ast::expr_text(e)),
                    None => inst.name.clone(),
                };
                match pin {
                    Some(p) => format!("#[bypass({}.{}, {})]", target, p.name, capacitance.text),
                    // RFC-028: the bare Pin-parameter form.
                    None => format!("#[bypass({}, {})]", target, capacitance.text),
                }
            }
            PhysAttr::CrystalOscillator {
                parent, pin1, pin2, ..
            } => format!(
                "#[crystal_oscillator({}, {}, {})]",
                parent.name, pin1.name, pin2.name
            ),
            PhysAttr::SwitchingConverter {
                inductor,
                input_capacitor,
                output_capacitor,
                ..
            } => {
                let mut t = format!("#[switching_converter(inductor: {}", inductor.name);
                if let Some(c) = input_capacitor {
                    t.push_str(&format!(", input_capacitor: {}", c.name));
                }
                if let Some(c) = output_capacitor {
                    t.push_str(&format!(", output_capacitor: {}", c.name));
                }
                t.push_str(")]");
                t
            }
            PhysAttr::BgaFanout { .. } => "#[bga_fanout]".to_string(),
        }
    }

    /// RFC-027: physics attributes as single-line prefixes, in source order.
    fn emit_phys_attrs(&mut self, phys: &[PhysAttr], indent: usize, stop_line: u32) {
        for pa in phys {
            let span = pa.span();
            self.flush_leading(self.line_start(span), indent);
            self.push(indent, Self::phys_attr_text(pa));
            let end = self.line_end(span);
            if end < stop_line {
                self.attach_trailing(end);
            }
        }
    }

    fn emit_string_attr(
        &mut self,
        name: &str,
        value: &Option<(String, Span)>,
        indent: usize,
        stop_line: u32,
    ) {
        if let Some((text, span)) = value {
            self.flush_leading(self.line_start(*span), indent);
            self.push(indent, format!("#[{}({})]", name, str_lit(text)));
            let end = self.line_end(*span);
            if end < stop_line {
                self.attach_trailing(end);
            }
        }
    }

    fn item(&mut self, item: &Item) {
        // Item-level attributes (#[doc] × N + #[intent]) in SOURCE order —
        // reordering would migrate their comments (RFC-016 round-2 lesson).
        let mut attrs: Vec<(&str, &(String, Span))> =
            item.docs.iter().map(|d| ("doc", d)).collect();
        if let Some(i) = &item.intent {
            attrs.push(("intent", i));
        }
        let mut attrs: Vec<(String, Span)> = attrs
            .into_iter()
            .map(|(name, (text, span))| (format!("#[{}({})]", name, str_lit(text)), *span))
            .collect();
        if let ItemKind::Part(p) = &item.kind {
            if let Some(a) = &p.source_unspecified {
                attrs.push((attr_text(a), a.span));
            }
        }
        attrs.sort_by_key(|(_, sp)| sp.start);
        for (text, span) in attrs {
            self.flush_leading(self.line_start(span), 0);
            self.push(0, text);
            if self.line_end(span) < self.line_start(item.decl_span) {
                self.attach_trailing(self.line_end(span));
            }
        }
        // Comments between the attribute and the declaration stay between.
        self.flush_leading(self.line_start(item.decl_span), 0);
        let vis = if item.is_pub { "pub " } else { "" };
        match &item.kind {
            ItemKind::Trait(t) => self.trait_def(vis, item, t),
            ItemKind::Device(d) => self.device_def(vis, item, d),
            ItemKind::Impl(i) => self.impl_def(i),
            ItemKind::Fn(f) => self.fn_def(vis, item, f),
            ItemKind::Part(p) => self.part_def(vis, item, p),
            ItemKind::PartContract(c) => {
                self.push(
                    0,
                    format!("contract for {} mpn {} {{", c.part.name, str_lit(&c.mpn)),
                );
                self.attach_trailing(self.line_start(item.decl_span));
                self.clause_block(&c.clauses.iter().collect::<Vec<_>>(), 1);
                self.flush_leading(self.line_end(item.span), 1);
                self.push(0, "}");
            }
            ItemKind::Design(d) => self.design_def(vis, item, d),
            ItemKind::Pad(p) => self.pad_def(vis, item, p),
            ItemKind::Footprint(f) => self.footprint_def(vis, item, f),
            ItemKind::Subdesign(s) => self.subdesign_def(vis, item, s),
            // Reached only when a use import is emitted outside a run.
            ItemKind::Use(u) => self.push(0, format!("use {};", u.path_text())),
        }
    }

    // -- traits --------------------------------------------------------------

    fn trait_def(&mut self, vis: &str, item: &Item, t: &TraitDef) {
        let mut header = format!("{}trait {}", vis, t.name.name);
        if !t.super_traits.is_empty() {
            header.push_str(": ");
            header.push_str(&join(t.super_traits.iter().map(|s| s.name.clone()), " + "));
        }
        let has_body = t.designator_prefix.is_some() || !t.pins.is_empty() || !t.specs.is_empty();
        if !has_body {
            // A member-less body may still hold comments — interior full-line
            // comments AND a trailing comment on the opener line both keep
            // the braces open (collapsing would exile them).
            let start = self.line_start(item.decl_span);
            let end = self.line_end(item.span);
            let opener_comment = start != end && self.c.trailing.contains_key(&start);
            if opener_comment || self.has_comments_between(start, end) {
                self.push(0, format!("{} {{", header));
                self.attach_trailing(start);
                self.flush_leading(end, 1);
                self.push(0, "}");
            } else {
                self.push(0, format!("{} {{}}", header));
            }
            return;
        }
        self.push(0, format!("{} {{", header));
        self.attach_trailing(self.line_start(item.decl_span));

        // Body members in source order, so interleaved comments/blanks keep
        // their author-chosen positions.
        enum Member {
            Prefix,
            Pins,
            Spec,
        }
        let mut members: Vec<(u32, Member)> = Vec::new();
        if let Some((_, span)) = &t.designator_prefix {
            members.push((self.line_start(*span), Member::Prefix));
        }
        if let Some(ps) = t.pins_span {
            members.push((self.line_start(ps), Member::Pins));
        }
        if let Some(ss) = t.spec_span {
            members.push((self.line_start(ss), Member::Spec));
        }
        members.sort_by_key(|(l, _)| *l);

        for (start, m) in members {
            self.flush_leading(start, 1);
            match m {
                Member::Prefix => {
                    let (prefix, span) = t.designator_prefix.as_ref().unwrap();
                    self.push(1, format!("designator_prefix: {}", str_lit(prefix)));
                    self.attach_trailing(self.line_end(*span));
                }
                Member::Pins => {
                    let ps = t.pins_span.unwrap();
                    let held = self.hold_line_comment(self.line_start(ps), self.line_end(ps));
                    self.push(1, "pins {");
                    self.attach_trailing(self.line_start(ps));
                    for p in &t.pins {
                        self.flush_leading(self.line_start(p.span), 2);
                        self.push(
                            2,
                            format!("{} {}: pin", p.obligation.keyword(), p.name.name),
                        );
                        self.finish_construct(self.line_start(p.span), self.line_end(p.span), 2);
                    }
                    self.flush_leading(self.line_end(ps), 2);
                    self.push(1, "}");
                    self.append_held(held);
                    self.attach_trailing(self.line_end(ps));
                }
                Member::Spec => {
                    let ss = t.spec_span.unwrap();
                    let held = self.hold_line_comment(self.line_start(ss), self.line_end(ss));
                    self.push(1, "spec {");
                    self.attach_trailing(self.line_start(ss));
                    for s in &t.specs {
                        self.flush_leading(self.line_start(s.span), 2);
                        self.push(2, format!("{}: {}", s.name.name, s.ty.unit.type_name()));
                        self.finish_construct(self.line_start(s.span), self.line_end(s.span), 2);
                    }
                    self.flush_leading(self.line_end(ss), 2);
                    self.push(1, "}");
                    self.append_held(held);
                    self.attach_trailing(self.line_end(ss));
                }
            }
        }
        self.flush_leading(self.line_end(item.span), 1);
        self.push(0, "}");
    }

    // -- devices -------------------------------------------------------------

    fn device_def(&mut self, vis: &str, item: &Item, d: &DeviceDef) {
        let mut header = format!("{}device {}", vis, d.name.name);
        if !d.generics.is_empty() {
            header.push_str(&generic_params(&d.generics));
        }
        self.push(0, format!("{} {{", header));
        self.attach_trailing(self.line_start(item.decl_span));

        // Device-body members, emitted in source order so author blank lines
        // and comments between them are preserved.
        enum Member {
            Variants,
            Pins(usize),
            Spec(usize),
        }
        let mut members: Vec<(u32, Member)> = Vec::new();
        if let Some(vs) = d.variants_span {
            members.push((self.line_start(vs), Member::Variants));
        }
        for (i, pb) in d.pin_blocks.iter().enumerate() {
            members.push((self.line_start(pb.span), Member::Pins(i)));
        }
        for (i, sb) in d.spec_blocks.iter().enumerate() {
            members.push((self.line_start(sb.span), Member::Spec(i)));
        }
        members.sort_by_key(|(l, _)| *l);

        for (start, m) in members {
            self.flush_leading(start, 1);
            match m {
                Member::Variants => {
                    let names: Vec<String> = d.variants.iter().map(|v| v.name.clone()).collect();
                    if names.is_empty() {
                        self.push(1, "variants { }");
                    } else {
                        self.wrapped(1, "variants { ", &names, " }");
                    }
                    if let Some(vs) = d.variants_span {
                        self.finish_construct(self.line_start(vs), self.line_end(vs), 1);
                    }
                }
                Member::Pins(i) => self.pin_block(&d.pin_blocks[i], 1),
                Member::Spec(i) => self.spec_block(&d.spec_blocks[i], 1),
            }
        }
        let clauses: Vec<&Clause> = d.clauses.iter().collect();
        if !clauses.is_empty() {
            if d.variants_span.is_some() || !d.pin_blocks.is_empty() || !d.spec_blocks.is_empty() {
                self.push_blank();
            }
            self.clause_block(&clauses, 1);
        }
        self.flush_leading(self.line_end(item.span), 1);
        self.push(0, "}");
    }

    fn pin_block(&mut self, pb: &PinBlock, indent: usize) {
        let open = match &pb.variant {
            Some(v) => format!("pins[{}] {{", v.name),
            None => "pins {".to_string(),
        };
        let held = self.hold_line_comment(self.line_start(pb.span), self.line_end(pb.span));
        self.push(indent, open);
        self.attach_trailing(self.line_start(pb.span));
        for pin in &pb.pins {
            self.flush_leading(self.line_start(pin.span), indent + 1);
            // Pin buses wrap aligned under the first pin number, with the
            // role bracket on the last line (RFC-009).
            let prefix = format!("{} {}: ", pin.obligation.keyword(), pin.name.name);
            let numbers: Vec<String> = pin.numbers.iter().map(|n| n.text.clone()).collect();
            let role = match pin.role {
                Some((r, _)) => format!(" [{}]", r.name()),
                None => String::new(),
            };
            self.wrapped(indent + 1, &prefix, &numbers, &role);
            self.finish_construct(
                self.line_start(pin.span),
                self.line_end(pin.span),
                indent + 1,
            );
        }
        self.flush_leading(self.line_end(pb.span), indent + 1);
        self.push(indent, "}");
        self.append_held(held);
        self.attach_trailing(self.line_end(pb.span));
    }

    fn spec_block(&mut self, sb: &SpecBlock, indent: usize) {
        let open = match &sb.variant {
            Some(v) => format!("spec[{}] {{", v.name),
            None => "spec {".to_string(),
        };
        let held = self.hold_line_comment(self.line_start(sb.span), self.line_end(sb.span));
        self.push(indent, open);
        self.attach_trailing(self.line_start(sb.span));
        for field in &sb.fields {
            self.flush_leading(self.line_start(field.span), indent + 1);
            self.push(indent + 1, spec_field_text(field));
            self.finish_construct(
                self.line_start(field.span),
                self.line_end(field.span),
                indent + 1,
            );
        }
        self.flush_leading(self.line_end(sb.span), indent + 1);
        self.push(indent, "}");
        self.append_held(held);
        self.attach_trailing(self.line_end(sb.span));
    }

    // -- impls ---------------------------------------------------------------

    fn impl_def(&mut self, i: &ImplDef) {
        let header = format!("impl {} for {}", i.trait_name.name, i.device_name.name);
        if i.pin_map.is_empty() && i.spec_map.is_empty() {
            let start = self.line_start(i.span);
            let end = self.line_end(i.span);
            let opener_comment = start != end && self.c.trailing.contains_key(&start);
            if opener_comment || self.has_comments_between(start, end) {
                self.push(0, format!("{} {{", header));
                self.attach_trailing(start);
                self.flush_leading(end, 1);
                self.push(0, "}");
            } else {
                self.push(0, format!("{} {{}}", header));
            }
            return;
        }
        self.push(0, format!("{} {{", header));
        self.attach_trailing(self.line_start(i.span));

        // Mapping sub-blocks in source order, comment-aware (like traits).
        let mut blocks: Vec<(u32, bool)> = Vec::new(); // (line, is_pins)
        if let Some(ps) = i.pins_span {
            blocks.push((self.line_start(ps), true));
        }
        if let Some(ss) = i.spec_span {
            blocks.push((self.line_start(ss), false));
        }
        blocks.sort_by_key(|(l, _)| *l);
        for (start, is_pins) in blocks {
            self.flush_leading(start, 1);
            let (kw, span, entries) = if is_pins {
                ("pins {", i.pins_span.unwrap(), &i.pin_map)
            } else {
                ("spec {", i.spec_span.unwrap(), &i.spec_map)
            };
            let held = self.hold_line_comment(self.line_start(span), self.line_end(span));
            self.push(1, kw);
            self.attach_trailing(self.line_start(span));
            for e in entries {
                self.flush_leading(self.line_start(e.span), 2);
                self.push(2, format!("{}: {}", e.role.name, e.target.name));
                self.finish_construct(self.line_start(e.span), self.line_end(e.span), 2);
            }
            self.flush_leading(self.line_end(span), 2);
            self.push(1, "}");
            self.append_held(held);
            self.attach_trailing(self.line_end(span));
        }
        self.flush_leading(self.line_end(i.span), 1);
        self.push(0, "}");
    }

    // -- fns & designs -------------------------------------------------------

    fn fn_def(&mut self, vis: &str, item: &Item, f: &FnDef) {
        let mut header = format!("{}fn {}", vis, f.name.name);
        if !f.generics.is_empty() {
            header.push_str(&generic_params(&f.generics));
        }
        let params = join(f.params.iter().map(param_text), ", ");
        self.push(0, format!("{}({}) {{", header, params));
        self.body(&f.body, item);
        self.push(0, "}");
    }

    fn design_def(&mut self, vis: &str, item: &Item, d: &DesignDef) {
        self.push(0, format!("{}design {} {{", vis, d.name.name));
        self.attach_trailing(self.line_start(item.decl_span));
        let rest = self.leading_clauses(&d.body, 1);
        self.stmts(&rest, 1);
        self.flush_leading(self.line_end(item.span), 1);
        self.push(0, "}");
    }

    /// RFC-036 draft canonical order: emit a body's clauses first (quantity →
    /// requires → ensures → theorem, source order within a kind), then hand
    /// back the remaining statements for ordinary source-order emission.
    fn leading_clauses(&mut self, body: &[Stmt], indent: usize) -> Vec<Stmt> {
        let clauses: Vec<&Clause> = body
            .iter()
            .filter_map(|s| match s {
                Stmt::Clause(c) => Some(c),
                _ => None,
            })
            .collect();
        let rest: Vec<Stmt> = body
            .iter()
            .filter(|s| !matches!(s, Stmt::Clause(_)))
            .cloned()
            .collect();
        if !clauses.is_empty() {
            self.clause_block(&clauses, indent);
            if !rest.is_empty() {
                self.push_blank();
            }
        }
        rest
    }

    /// The clause group. Each clause carries with it the full-line comments
    /// directly above it (no blank between), its own trailing comment, and
    /// any interior comment; the blank lines that preceded it in source are
    /// consumed so the later source-order walk does not re-emit them.
    /// Kinds are separated by one blank line; a kind's clauses are not.
    fn clause_block(&mut self, clauses: &[&Clause], indent: usize) {
        let mut ordered: Vec<&Clause> = clauses.to_vec();
        ordered.sort_by_key(|c| c.kind); // stable: source order within a kind
        let mut prev_kind: Option<ClauseKind> = None;
        for c in ordered {
            if prev_kind.is_some_and(|k| k != c.kind) {
                self.push_blank();
            }
            prev_kind = Some(c.kind);
            let first = self.line_start(c.span);
            let end = self.line_end(c.span);
            let mut top = first;
            while top > 1 && self.c.full_line.contains_key(&(top - 1)) {
                top -= 1;
            }
            let mut b = top;
            while b > 1 && self.c.blank.contains(&(b - 1)) {
                b -= 1;
                self.c.blank.remove(&b);
            }
            for l in top..first {
                if let Some(cmt) = self.c.full_line.remove(&l) {
                    self.push(indent, cmt);
                }
            }
            for l in first..=end {
                self.c.blank.remove(&l);
            }
            let held = self.c.trailing.remove(&end);
            self.clause_lines(c, indent);
            self.append_held(held);
            for l in first..end {
                if let Some(cmt) = self.c.full_line.remove(&l) {
                    self.push(indent, cmt);
                } else if let Some(cmt) = self.c.trailing.remove(&l) {
                    self.push(indent, cmt);
                }
            }
        }
    }

    fn clause_lines(&mut self, c: &Clause, indent: usize) {
        if let Some((v, _)) = &c.source {
            self.push(indent, format!("#[source({})]", str_lit(v)));
        }
        self.push(indent, clause_text(c));
    }

    /// RFC-032 `subdesign` declaration. Canonical form: the `ports { … }`
    /// block first (one entry per line, comma-less), then body statements in
    /// declaration order — the same convention design bodies follow.
    fn subdesign_def(&mut self, vis: &str, item: &Item, s: &SubdesignDef) {
        let mut header = format!("{}subdesign {}", vis, s.name.name);
        if !s.generics.is_empty() {
            header.push_str(&generic_params(&s.generics));
        }
        self.push(0, format!("{} {{", header));
        self.attach_trailing(self.line_start(item.decl_span));
        if let Some(ps) = s.ports_span {
            self.flush_leading(self.line_start(ps), 1);
            let held = self.hold_line_comment(self.line_start(ps), self.line_end(ps));
            self.push(1, "ports {");
            self.attach_trailing(self.line_start(ps));
            for p in &s.ports {
                self.flush_leading(self.line_start(p.span), 2);
                self.push(
                    2,
                    format!("{} {}: Pin", p.obligation.keyword(), p.name.name),
                );
                self.finish_construct(self.line_start(p.span), self.line_end(p.span), 2);
            }
            self.flush_leading(self.line_end(ps), 2);
            self.push(1, "}");
            self.append_held(held);
            self.attach_trailing(self.line_end(ps));
        }
        if s.ports_span.is_some() && s.body.iter().any(|st| matches!(st, Stmt::Clause(_))) {
            self.push_blank();
        }
        let rest = self.leading_clauses(&s.body, 1);
        self.stmts(&rest, 1);
        self.flush_leading(self.line_end(item.span), 1);
        self.push(0, "}");
    }

    fn body(&mut self, stmts: &[Stmt], item: &Item) {
        // A trailing comment on the fn/design header line survives.
        self.attach_trailing(self.line_start(item.decl_span));
        self.stmts(stmts, 1);
        self.flush_leading(self.line_end(item.span), 1);
    }

    /// Use the same comment ownership at every circuit-body nesting level.
    fn stmts(&mut self, stmts: &[Stmt], indent: usize) {
        for (idx, stmt) in stmts.iter().enumerate() {
            self.flush_leading(self.stmt_first_line(stmt), indent);
            let end = self.line_end(stmt.span());
            let next_shares = stmts
                .get(idx + 1)
                .is_some_and(|n| self.stmt_first_line(n) == end);
            // A nested emitter must not take a comment belonging to a later
            // sibling on the same source line.
            let deferred = if next_shares {
                self.c.trailing.remove(&end)
            } else {
                None
            };
            self.stmt(stmt, indent);
            if let Some(comment) = deferred {
                self.c.trailing.insert(end, comment);
            }
            self.finish_construct_ext(self.line_start(stmt.span()), end, indent, !next_shares);
        }
    }

    /// The first source line a statement occupies, attributes included.
    fn stmt_first_line(&self, stmt: &Stmt) -> u32 {
        let mut first = self.line_start(stmt.span());
        let mut consider = |span: &Span| {
            let l = self.sm.line_col(self.file, span.start).line;
            if l < first {
                first = l;
            }
        };
        match stmt {
            Stmt::Inst(s) => {
                if let Some((_, sp)) = &s.intent {
                    consider(sp);
                }
                if let Some((_, sp)) = &s.placement_hint {
                    consider(sp);
                }
                for a in &s.attrs {
                    consider(&a.span);
                }
                for pa in &s.phys {
                    consider(&pa.span());
                }
            }
            // RFC-033: const/for spans ride the statement's own span.
            Stmt::Const(s) => consider(&s.span),
            Stmt::For(f) => consider(&f.span),
            Stmt::Net(s) => {
                if let Some((_, sp)) = &s.intent {
                    consider(sp);
                }
                for pa in &s.phys {
                    consider(&pa.span());
                }
            }
            Stmt::Nc(s) => {
                if let Some((_, sp)) = &s.intent {
                    consider(sp);
                }
            }
            Stmt::Call(s) => {
                if let Some((_, sp)) = &s.intent {
                    consider(sp);
                }
            }
            Stmt::SubdesignUse(s) => {
                if let Some((_, sp)) = &s.intent {
                    consider(sp);
                }
            }
            Stmt::Layout(_) | Stmt::Clause(_) | Stmt::Sequence(_) => {}
        }
        first
    }

    fn stmt(&mut self, stmt: &Stmt, indent: usize) {
        match stmt {
            // A clause in a body that has no canonical clause slot (a `fn`,
            // a `for` body — both rejected by the checker) stays in place.
            Stmt::Clause(c) => self.clause_lines(c, indent),
            Stmt::Sequence(q) => {
                // Items keep source order — settle order is the semantics.
                self.flush_leading(self.line_start(q.span), indent);
                self.push(indent, format!("sequence {} {{", q.name.name));
                self.attach_trailing(self.line_start(q.span));
                for it in &q.items {
                    let sp = it.span();
                    self.flush_leading(self.line_start(sp), indent + 1);
                    self.push(indent + 1, seq_item_text(it));
                    self.finish_construct(self.line_start(sp), self.line_end(sp), indent + 1);
                }
                self.flush_leading(self.line_end(q.span), indent + 1);
                self.push(indent, "}");
                self.attach_trailing(self.line_end(q.span));
            }
            Stmt::Const(c) => {
                self.flush_leading(self.line_start(c.span), indent);
                let ty = match c.ty {
                    ConstTy::Int => "Int",
                    ConstTy::Length => "Length",
                };
                self.push(
                    indent,
                    format!("const {}: {} = {}", c.name.name, ty, expr_text(&c.value)),
                );
            }
            Stmt::For(f) => {
                let held = self.hold_line_comment(self.line_start(f.span), self.line_end(f.span));
                self.flush_leading(self.line_start(f.span), indent);
                self.push(
                    indent,
                    format!(
                        "for {}: {} in {}..{} {{",
                        f.label.name,
                        f.binder.name,
                        expr_text(&f.start),
                        expr_text(&f.end)
                    ),
                );
                self.attach_trailing(self.line_start(f.span));
                self.stmts(&f.body, indent + 1);
                self.flush_leading(self.line_end(f.span), indent + 1);
                self.push(indent, "}");
                self.append_held(held);
                self.cursor = self.cursor.max(self.line_end(f.span) + 1);
            }
            Stmt::Inst(s) => {
                // All attributes in SOURCE order (never a fixed canonical
                // order — reordering would drag comments with it), with the
                // inst line's own comment left for the statement.
                let stop = self.line_start(s.span);
                let mut attrs: Vec<(String, Span)> = Vec::new();
                if let Some((v, sp)) = &s.intent {
                    attrs.push((format!("#[intent({})]", str_lit(v)), *sp));
                }
                if let Some((v, sp)) = &s.placement_hint {
                    attrs.push((format!("#[placement_hint({})]", str_lit(v)), *sp));
                }
                for attr in &s.attrs {
                    attrs.push((attr_text(attr), attr.span));
                }
                // RFC-027 physics attributes join the same source-ordered list.
                for pa in &s.phys {
                    attrs.push((Self::phys_attr_text(pa), pa.span()));
                }
                // Byte-offset order — several attributes on ONE source line
                // keep their exact written order (line-sorting would fall back
                // to category insertion order).
                attrs.sort_by_key(|(_, sp)| sp.start);
                for (i, (text, sp)) in attrs.iter().enumerate() {
                    self.flush_leading(self.line_start(*sp), indent);
                    self.push(indent, text);
                    let end = self.line_end(*sp);
                    // A trailing comment on an attribute line belongs to the
                    // LAST attribute sharing that line (or the declaration,
                    // when the declaration shares it).
                    let next_shares_line = attrs
                        .get(i + 1)
                        .is_some_and(|(_, nsp)| self.line_start(*nsp) == end);
                    if end < stop && !next_shares_line {
                        self.attach_trailing(end);
                    }
                }
                self.flush_leading(stop, indent);
                // RFC-024: `[Device; N]` in type position — dropping the array
                // length here would silently turn an N-element array into a
                // single instance on reformat.
                let ty = match &s.array_len {
                    Some((e, _)) => {
                        format!("[{}; {}]", type_ref_text(&s.ty), crate::ast::expr_text(e))
                    }
                    None => type_ref_text(&s.ty),
                };
                self.push(indent, format!("inst {}: {}", s.name.name, ty));
            }
            Stmt::Net(s) => {
                self.emit_string_attr("intent", &s.intent, indent, self.line_start(s.span));
                self.emit_phys_attrs(&s.phys, indent, self.line_start(s.span));
                self.flush_leading(self.line_start(s.span), indent);
                let name = s.name.as_ref().map_or("_".to_string(), |n| n.name.clone());
                let ann = match &s.annotation {
                    Some(NetAnnotation::Voltage(v, _)) => format!(" [{}]", v.text),
                    Some(NetAnnotation::Gnd(_)) => " [gnd]".to_string(),
                    None => String::new(),
                };
                let prefix = format!("net {}{}: ", name, ann);
                let members: Vec<String> = s.members.iter().map(|m| m.to_string()).collect();
                self.wrapped(indent, &prefix, &members, "");
            }
            Stmt::Nc(s) => {
                self.emit_string_attr("intent", &s.intent, indent, self.line_start(s.span));
                self.flush_leading(self.line_start(s.span), indent);
                let members: Vec<String> = s.members.iter().map(|m| m.to_string()).collect();
                self.wrapped(indent, "nc: ", &members, "");
            }
            Stmt::Layout(s) => {
                // Comment-aware like pins/spec blocks (RFC-013 uses the same
                // block-formatting rules), with per-constraint wrapping.
                let held = self.hold_line_comment(self.line_start(s.span), self.line_end(s.span));
                self.push(indent, "layout {");
                self.attach_trailing(self.line_start(s.span));
                let mut members: Vec<_> = s.consts.iter().map(LayoutMember::Const).collect();
                members.extend(s.constraints.iter().map(LayoutMember::Constraint));
                members.extend(s.board_outline.iter().map(LayoutMember::Outline));
                members.extend(s.placements.iter().map(LayoutMember::Place));
                members.extend(s.loops.iter().map(LayoutMember::For));
                // Preserve the pre-M2 canonical category order for old blocks.
                if !s.consts.is_empty() || !s.loops.is_empty() {
                    members.sort_by_key(|m| m.span().start);
                }
                self.layout_members(&members, indent + 1);
                self.flush_leading(self.line_end(s.span), indent + 1);
                self.push(indent, "}");
                self.append_held(held);
                self.cursor = self.cursor.max(self.line_end(s.span) + 1);
            }
            Stmt::Call(s) => {
                self.emit_string_attr("intent", &s.intent, indent, self.line_start(s.span));
                self.flush_leading(self.line_start(s.span), indent);
                let generics = if s.generic_args.is_empty() {
                    String::new()
                } else {
                    format!(
                        "::<{}>",
                        join(s.generic_args.iter().map(generic_arg_text), ", ")
                    )
                };
                let args = join(s.args.iter().map(|a| a.to_string()), ", ");
                self.push(indent, format!("{}{}({})", s.callee.name, generics, args));
            }
            Stmt::SubdesignUse(s) => {
                self.emit_string_attr("intent", &s.intent, indent, self.line_start(s.span));
                self.flush_leading(self.line_start(s.span), indent);
                // RFC-024: dropping the array length would silently turn an
                // N-node array into a single node on reformat (same rule as
                // `inst`).
                let ty = match &s.array_len {
                    Some((e, _)) => {
                        format!("[{}; {}]", type_ref_text(&s.ty), crate::ast::expr_text(e))
                    }
                    None => type_ref_text(&s.ty),
                };
                if s.conns.is_empty() {
                    self.push(indent, format!("subdesign {}: {}", s.name.name, ty));
                } else {
                    self.push(indent, format!("subdesign {}: {} {{", s.name.name, ty));
                    for c in &s.conns {
                        self.flush_leading(self.line_start(c.span), indent + 1);
                        self.push(indent + 1, format!("{}: {}", c.port.name, c.value));
                        self.finish_construct(
                            self.line_start(c.span),
                            self.line_end(c.span),
                            indent + 1,
                        );
                    }
                    self.flush_leading(self.line_end(s.span), indent + 1);
                    self.push(indent, "}");
                }
            }
        }
    }

    /// A labelled layout loop with source-ordered members and comments.
    fn layout_for(&mut self, f: &LayoutFor, indent: usize) {
        let held = self.hold_line_comment(self.line_start(f.span), self.line_end(f.span));
        self.flush_leading(self.line_start(f.span), indent);
        self.push(
            indent,
            format!(
                "for {}: {} in {}..{} {{",
                f.label.name,
                f.binder.name,
                expr_text(&f.start),
                expr_text(&f.end)
            ),
        );
        self.attach_trailing(self.line_start(f.span));
        let mut members: Vec<_> = f.consts.iter().map(LayoutMember::Const).collect();
        members.extend(f.placements.iter().map(LayoutMember::Place));
        members.extend(f.loops.iter().map(LayoutMember::For));
        members.sort_by_key(|m| m.span().start);
        self.layout_members(&members, indent + 1);
        self.flush_leading(self.line_end(f.span), indent + 1);
        self.push(indent, "}");
        self.append_held(held);
        self.cursor = self.cursor.max(self.line_end(f.span) + 1);
    }

    fn layout_members(&mut self, members: &[LayoutMember<'_>], indent: usize) {
        for (idx, member) in members.iter().enumerate() {
            let span = member.span();
            let end = self.line_end(span);
            self.flush_leading(self.line_start(span), indent);
            let next_shares = members
                .get(idx + 1)
                .is_some_and(|next| self.line_start(next.span()) == end);
            let deferred = if next_shares {
                self.c.trailing.remove(&end)
            } else {
                None
            };
            match member {
                LayoutMember::Const(c) => {
                    let ty = match c.ty {
                        ConstTy::Int => "Int",
                        ConstTy::Length => "Length",
                    };
                    self.push(
                        indent,
                        format!("const {}: {} = {}", c.name.name, ty, expr_text(&c.value)),
                    );
                }
                LayoutMember::Constraint(c) => self.layout_constraint(c, indent),
                LayoutMember::Outline(o) => {
                    self.push(indent, format!("board_outline: {}", str_lit(&o.path)))
                }
                LayoutMember::Place(p) => {
                    let rot = match &p.rotate {
                        None => String::new(),
                        Some(e) if matches!(e.as_int_literal(), Some(0)) => String::new(),
                        Some(e) => format!(" rotate {}", expr_text(e)),
                    };
                    let side = match p.side {
                        PlacementSide::Top => "",
                        PlacementSide::Bottom => " side bottom",
                    };
                    self.push(
                        indent,
                        format!(
                            "place {} at ({}, {}){}{}",
                            p.path_text(),
                            expr_text(&p.at.0),
                            expr_text(&p.at.1),
                            rot,
                            side
                        ),
                    );
                }
                LayoutMember::For(f) => self.layout_for(f, indent),
            }
            if let Some(comment) = deferred {
                self.c.trailing.insert(end, comment);
            }
            self.finish_construct_ext(self.line_start(span), end, indent, !next_shares);
        }
    }

    /// One layout constraint, wrapping long net lists at the soft column limit.
    fn layout_constraint(&mut self, c: &LayoutConstraint, indent: usize) {
        match c {
            LayoutConstraint::NetClass { name, nets, .. } => {
                if nets.is_empty() {
                    self.push(indent, format!("net_class {} {{ }}", name.name));
                } else {
                    let names: Vec<String> = nets.iter().map(|n| n.name.clone()).collect();
                    self.wrapped(
                        indent,
                        &format!("net_class {} {{ ", name.name),
                        &names,
                        " }",
                    );
                }
            }
            LayoutConstraint::DiffPair {
                nets,
                differential_impedance,
                single_ended_impedance,
                frequency,
                ..
            } => {
                let names: Vec<String> = nets.iter().map(|n| n.name.clone()).collect();
                // RFC-027: the optional physics bracket, fixed field order;
                // an unannotated pair renders exactly as before.
                let mut fields: Vec<String> = Vec::new();
                if let Some(v) = differential_impedance {
                    fields.push(format!("differential_impedance: {}", v.text));
                }
                if let Some(v) = single_ended_impedance {
                    fields.push(format!("single_ended_impedance: {}", v.text));
                }
                if let Some(v) = frequency {
                    fields.push(format!("frequency: {}", v.text));
                }
                let suffix = if fields.is_empty() {
                    ")".to_string()
                } else {
                    format!(") [{}]", fields.join(", "))
                };
                self.wrapped(indent, "diff_pair(", &names, &suffix);
            }
            LayoutConstraint::LengthMatch {
                nets, tolerance, ..
            } => {
                let names: Vec<String> = nets.iter().map(|n| n.name.clone()).collect();
                let suffix = match tolerance {
                    Some((s, _)) => format!(") [tolerance: {}]", tolerance_text(s)),
                    None => ")".to_string(),
                };
                self.wrapped(indent, "length_match(", &names, &suffix);
            }
        }
    }

    /// Emit a `prefix`-led, comma-separated member list with a closing
    /// `suffix`, wrapping onto continuation lines aligned under the first
    /// member when the single line exceeds `WIDTH`. The suffix rides on the
    /// last line.
    fn wrapped(&mut self, indent: usize, prefix: &str, members: &[String], suffix: &str) {
        let base = indent * INDENT.len();
        let oneline = format!("{}{}{}", prefix, members.join(", "), suffix);
        if base + oneline.len() <= WIDTH || members.len() <= 1 {
            self.push(indent, oneline);
            return;
        }
        let align = " ".repeat(prefix.len());
        let mut line = prefix.to_string();
        let mut first_on_line = true;
        for (i, m) in members.iter().enumerate() {
            let piece = if i + 1 < members.len() {
                format!("{},", m)
            } else {
                format!("{}{}", m, suffix)
            };
            let extra = if first_on_line { 0 } else { 1 };
            if !first_on_line && base + line.len() + extra + piece.len() > WIDTH {
                self.push(indent, &line);
                line = align.clone();
                first_on_line = true;
            }
            if !first_on_line {
                line.push(' ');
            }
            line.push_str(&piece);
            first_on_line = false;
        }
        self.push(indent, &line);
    }

    // -- parts ---------------------------------------------------------------

    /// RFC-018 `pad NAME { … }` — one field per line, canonical field order
    /// as written (source order; the closed vocabulary has no mandated
    /// ordering).
    fn pad_def(&mut self, vis: &str, item: &Item, p: &PadDef) {
        self.push(0, format!("{}pad {} {{", vis, p.name.name));
        self.attach_trailing(self.line_start(item.decl_span));
        let mut fields: Vec<(u32, String)> = Vec::new();
        if let Some((shape, sp)) = &p.shape {
            fields.push((sp.start, format!("shape: {}", shape.name())));
        }
        if let Some(sp) = &p.size_span {
            fields.push((sp.start, format!("size: ({})", unit_list(&p.size))));
        }
        if let Some((points, sp)) = &p.vertices {
            let points = points
                .iter()
                .map(|(x, y)| format!("({}, {})", x.text, y.text))
                .collect::<Vec<_>>()
                .join(", ");
            fields.push((sp.start, format!("vertices: [{}]", points)));
        }
        if let Some((layer, sp)) = &p.layer {
            fields.push((sp.start, format!("layer: {}", layer.name())));
        }
        if let Some((plating, sp)) = &p.plating {
            fields.push((sp.start, format!("plating: {}", plating.name())));
        }
        if let Some((d, sp)) = &p.drill {
            fields.push((sp.start, format!("drill: {}", pad_drill_text(d))));
        }
        if let Some((corner, cut, sp)) = &p.chamfer {
            fields.push((
                sp.start,
                format!("chamfer: ({}, {})", corner.name(), cut.text),
            ));
        }
        if let Some((radius, sp)) = &p.corner_radius {
            fields.push((sp.start, format!("corner_radius: {}", radius.text)));
        }
        if let Some((margin, sp)) = &p.mask_expansion {
            fields.push((sp.start, format!("mask_expansion: {}", margin.text)));
        }
        if let Some((paste, sp)) = &p.paste {
            let value = match paste {
                crate::ast::PadPaste::None => "none".to_string(),
                crate::ast::PadPaste::Rect(w, h) => format!("({}, {})", w.text, h.text),
                crate::ast::PadPaste::Circle(diameter) => {
                    format!("circle({})", diameter.text)
                }
                crate::ast::PadPaste::SegmentedAnnulus(values) => format!(
                    "segmented_annulus({}, {}, {})",
                    values[0].text, values[1].text, values[2].text
                ),
            };
            fields.push((sp.start, format!("paste: {}", value)));
        }
        fields.sort_by_key(|(s, _)| *s);
        for (offset, line) in fields {
            let l = self.sm.line_col(self.file, offset).line;
            self.flush_leading(l, 1);
            self.push(1, line);
            self.attach_trailing(l);
        }
        self.flush_leading(self.line_end(item.span), 1);
        self.push(0, "}");
    }

    /// RFC-017/018 `footprint NAME { … }` — pad placements one per line in
    /// source order; an empty placeholder body stays `{}` (comments keep the
    /// braces open, same rule as member-less traits).
    fn footprint_def(&mut self, vis: &str, item: &Item, f: &FootprintDef) {
        let header = format!("{}footprint {}", vis, f.name.name);
        let start = self.line_start(item.decl_span);
        let end = self.line_end(item.span);
        let has_body = !f.pads.is_empty()
            || !f.mount_holes.is_empty()
            || f.courtyard.is_some()
            || !f.keepouts.is_empty()
            || f.window.is_some()
            || f.silkscreen.is_some()
            || f.silkscreen_ref.is_some();
        if !has_body {
            let opener_comment = start != end && self.c.trailing.contains_key(&start);
            if opener_comment || self.has_comments_between(start, end) {
                self.push(0, format!("{} {{", header));
                self.attach_trailing(start);
                self.flush_leading(end, 1);
                self.push(0, "}");
            } else {
                self.push(0, format!("{} {{}}", header));
            }
            return;
        }
        self.push(0, format!("{} {{", header));
        self.attach_trailing(start);
        // Body members in source order (comments keep their positions).
        enum M<'a> {
            Pad(&'a PadPlace),
            MountHole(&'a MountHole),
            Courtyard(&'a Courtyard),
            Keepout(&'a Courtyard),
            Window(&'a Courtyard),
            Silkscreen(&'a SilkscreenBlock),
            Silk(&'a (UnitValue, UnitValue, Span)),
        }
        let mut members: Vec<(u32, M)> = f.pads.iter().map(|p| (p.span.start, M::Pad(p))).collect();
        for m in &f.mount_holes {
            members.push((m.span.start, M::MountHole(m)));
        }
        for k in &f.keepouts {
            members.push((k.span.start, M::Keepout(k)));
        }
        if let Some(c) = &f.courtyard {
            members.push((c.span.start, M::Courtyard(c)));
        }
        if let Some(w) = &f.window {
            members.push((w.span.start, M::Window(w)));
        }
        if let Some(b) = &f.silkscreen {
            members.push((b.span.start, M::Silkscreen(b)));
        }
        if let Some(s) = &f.silkscreen_ref {
            members.push((s.2.start, M::Silk(s)));
        }
        members.sort_by_key(|(s, _)| *s);
        for (offset, m) in members {
            let l = self.sm.line_col(self.file, offset).line;
            self.flush_leading(l, 1);
            match m {
                M::Pad(p) => {
                    // RFC-025: `rotate` is a trailing clause; the default 0 is
                    // never spelled out, so pre-RFC-025 pads stay byte-stable.
                    let rot = if p.rotate == 0 {
                        String::new()
                    } else {
                        format!(" rotate {}", p.rotate)
                    };
                    self.push(
                        1,
                        format!(
                            "pad {}: {} at ({}, {}){}",
                            p.number.text, p.pad.name, p.x.text, p.y.text, rot
                        ),
                    );
                }
                M::MountHole(m) => {
                    // RFC-023: `shape:` is round-tripped only when written —
                    // canonical form never spells out the `circle` default, so
                    // pre-RFC-023 sources stay byte-identical under `fmt`.
                    let shape = match m.shape {
                        Some((s, _)) => format!(" shape: {}", s.name()),
                        None => String::new(),
                    };
                    let geom = match &m.geom {
                        crate::ast::MountHoleGeom::Diameter(d) => {
                            format!("diameter {}", d.text)
                        }
                        crate::ast::MountHoleGeom::Size(dims, _) => {
                            format!("size: ({})", unit_list(dims))
                        }
                    };
                    self.push(
                        1,
                        format!(
                            "mount_hole {}: {}{} at ({}, {}) {}",
                            m.number.text,
                            m.plating.name(),
                            shape,
                            m.x.text,
                            m.y.text,
                            geom
                        ),
                    );
                }
                M::Courtyard(c) | M::Keepout(c) => {
                    let keyword = if matches!(m, M::Keepout(_)) {
                        "keepout"
                    } else {
                        "courtyard"
                    };
                    self.push(
                        1,
                        format!(
                            "{} {{ shape: {}, at: ({}, {}), size: ({}) }}",
                            keyword,
                            c.shape.0.name(),
                            c.at.0.text,
                            c.at.1.text,
                            unit_list(&c.size)
                        ),
                    );
                }
                M::Window(w) => {
                    self.push(
                        1,
                        format!(
                            "window {{ shape: {}, at: ({}, {}), size: ({}) }}",
                            w.shape.0.name(),
                            w.at.0.text,
                            w.at.1.text,
                            unit_list(&w.size)
                        ),
                    );
                }
                M::Silkscreen(b) => {
                    self.push(1, "silkscreen {");
                    // RFC-031 canonical order: semantic markers first, then
                    // raw primitives — each on its own line.
                    let (mut markers, mut prims) = (Vec::new(), Vec::new());
                    for it in &b.items {
                        match it {
                            SilkItem::Graphic(g, _) => prims.push(silk_graphic_text(g)),
                            SilkItem::Pin1Marker { pad, shape, .. } => markers.push(format!(
                                "pin_1_marker near pad {} shape {}",
                                pad.text,
                                match shape {
                                    Pin1Shape::Dot => "dot",
                                    Pin1Shape::Triangle => "triangle",
                                }
                            )),
                            SilkItem::PolarityMarker {
                                cathode_pad, shape, ..
                            } => markers.push(format!(
                                "polarity_marker cathode_pin {} shape {}",
                                cathode_pad.text,
                                match shape {
                                    PolarityShape::Band => "band",
                                    PolarityShape::Arrow => "arrow",
                                }
                            )),
                        }
                    }
                    markers.append(&mut prims);
                    for line in markers {
                        self.push(2, line);
                    }
                    self.push(1, "}");
                }
                M::Silk(s) => {
                    self.push(
                        1,
                        format!("silkscreen_ref {{ at: ({}, {}) }}", s.0.text, s.1.text),
                    );
                }
            }
            self.attach_trailing(l);
        }
        self.flush_leading(end, 1);
        self.push(0, "}");
    }

    fn part_def(&mut self, vis: &str, item: &Item, p: &PartDef) {
        self.push(
            0,
            format!(
                "{}part {}: {} {{",
                vis,
                p.name.name,
                type_ref_text(&p.device)
            ),
        );
        self.attach_trailing(self.line_start(item.decl_span));
        let mut entries: Vec<(&'static str, &AvlEntry)> = vec![("primary", &p.primary)];
        for alt in &p.alts {
            entries.push(("alt", alt));
        }
        entries.sort_by_key(|(_, e)| self.line_start(e.span));
        for (kw, entry) in entries {
            self.flush_leading(self.line_start(entry.span), 1);
            // String fields + the footprint SYMBOL (RFC-017, unquoted),
            // in source order by span.
            let mut cells: Vec<(u32, String)> = entry
                .fields
                .iter()
                .map(|f| {
                    (
                        f.span.start,
                        format!("{}: {}", f.name.name, str_lit(&f.value)),
                    )
                })
                .collect();
            if let Some(fp) = &entry.footprint {
                cells.push((fp.span.start, format!("footprint: {}", fp.name)));
            }
            cells.sort_by_key(|(s, _)| *s);
            let mut fields: Vec<String> = cells.into_iter().map(|(_, t)| t).collect();
            // RFC-034: supplier clauses follow all ordinary fields, while
            // retaining declaration order and explicit default-valued items.
            fields.extend(entry.suppliers.iter().map(|s| {
                let mut text = format!("supplier {} {}", s.supplier.name, str_lit(&s.part_number));
                if let Some((x, y)) = &s.at {
                    text.push_str(&format!(" at ({}, {})", x.text, y.text));
                }
                if let Some((rotate, _)) = &s.rotate {
                    text.push_str(&format!(" rotate {rotate}"));
                }
                text
            }));
            // AVL entries wrap like other long argument lists (RFC-009).
            self.wrapped(1, &format!("{} {{ ", kw), &fields, " }");
            self.finish_construct(self.line_start(entry.span), self.line_end(entry.span), 1);
        }
        if !p.clauses.is_empty() {
            self.push_blank();
            self.clause_block(&p.clauses.iter().collect::<Vec<_>>(), 1);
        }
        self.flush_leading(self.line_end(item.span), 1);
        self.push(0, "}");
    }
}

// ---------------------------------------------------------------------------
// Text builders (pure functions of the AST — no layout state).

/// Comma-space list of unit literal texts (`0.3mm, 0.9mm`).
fn unit_list(vals: &[UnitValue]) -> String {
    vals.iter()
        .map(|v| v.text.as_str())
        .collect::<Vec<_>>()
        .join(", ")
}

/// Canonical tolerance spelling: a value that lexes as a single RFC-001 unit
/// literal is emitted unquoted (`[tolerance: 1ms]`); anything else keeps the
/// quoted-string escape hatch (`[tolerance: "0.15mm"]`). Both spellings parse
/// to the same AST value, so one canonical output is required — and this
/// choice round-trips (unquoted re-lexes to the same pass-through text).
fn tolerance_text(s: &str) -> String {
    let mut sm = SourceMap::new();
    let f = sm.add_file("tolerance", s);
    let mut diags = Diagnostics::new();
    let tokens = crate::lex::lex(f, sm.text(f), &mut diags);
    // Only a TIME or LENGTH literal may unquote (exactly what the parser
    // accepts unquoted — RFC-013's <Time-or-length-unit>, with Length real
    // since RFC-018); unquoting any other unit-shaped string would make
    // valid source invalid after formatting.
    let unquotable = !diags.has_errors()
        && tokens.len() == 2
        && matches!(
            &tokens[0].kind,
            crate::lex::TokenKind::Unit(v)
                if matches!(v.unit, crate::units::UnitType::Time | crate::units::UnitType::Length)
        );
    if unquotable {
        s.to_string()
    } else {
        str_lit(s)
    }
}

fn spec_field_text(field: &DeviceSpecField) -> String {
    let value = match &field.value {
        SpecValue::Lit(v, _) => v.text.clone(),
        SpecValue::GenericRef(id) => id.name.clone(),
    };
    format!("{}: {}", field.name.name, value)
}

fn attr_text(attr: &Attr) -> String {
    if attr.args.is_empty() {
        format!("#[{}]", attr.name.name)
    } else {
        let args = join(attr.args.iter().map(|(s, _)| str_lit(s)), ", ");
        format!("#[{}({})]", attr.name.name, args)
    }
}

fn type_ref_text(ty: &TypeRef) -> String {
    let mut s = ty.name.name.clone();
    if !ty.generic_args.is_empty() {
        s.push('<');
        s.push_str(&join(ty.generic_args.iter().map(generic_arg_text), ", "));
        s.push('>');
    }
    if let Some(v) = &ty.variant {
        s.push('[');
        s.push_str(&v.name);
        s.push(']');
    }
    s
}

fn generic_arg_text(arg: &GenericArg) -> String {
    match arg {
        GenericArg::Unit(v, _) => v.text.clone(),
        GenericArg::Name(id) => id.name.clone(),
        GenericArg::Number(n, _) => n.clone(),
        GenericArg::Expr(e) => crate::ast::expr_text(e),
    }
}

fn generic_params(params: &[GenericParam]) -> String {
    let inner = join(
        params.iter().map(|p| {
            let bound = match &p.bound {
                GenericBound::Unit(u) => u.unit.type_name().to_string(),
                GenericBound::Traits(ts) => join(ts.iter().map(|t| t.name.clone()), " + "),
                // RFC-033: `const N: Int` — the `const` is part of the
                // canonical spelling (round-trips byte-identically).
                GenericBound::Int(_) => format!("const {}: Int", p.name.name),
            };
            let default = match &p.default {
                Some(GenericDefault::Unit(v, _)) => format!(" = {}", v.text),
                Some(GenericDefault::Int(n, _)) => format!(" = {}", n),
                None => String::new(),
            };
            // An Int param's `bound` already carries the full
            // `const NAME: Int` spelling; the legacy `{name}: {bound}`
            // shape would double the name.
            match &p.bound {
                GenericBound::Int(_) => format!("{}{}", bound, default),
                _ => format!("{}: {}{}", p.name.name, bound, default),
            }
        }),
        ", ",
    );
    format!("<{}>", inner)
}

fn param_text(p: &FnParam) -> String {
    let ty = match &p.ty {
        FnParamTy::Pin(_) => "Pin".to_string(),
        FnParamTy::Generic(id) => id.name.clone(),
        FnParamTy::ImplTrait(ts, _) => {
            format!("impl {}", join(ts.iter().map(|t| t.name.clone()), " + "))
        }
    };
    format!("{}: {}", p.name.name, ty)
}

/// A double-quoted string literal, emitted verbatim. The CoHDL grammar has no
/// string escapes: the lexer reads the raw bytes between quotes and never
/// unescapes (src/lex.rs), so a value can contain neither `"` nor a newline
/// (either would terminate the literal). Introducing a `\"`/`\\` escape here
/// would therefore NOT round-trip — the escape would be re-read as literal
/// backslashes and grow on every `fmt` pass, breaking idempotence and semantic
/// inertness (RFC-009). So the value is emitted exactly as parsed.
fn str_lit(s: &str) -> String {
    format!("\"{}\"", s)
}

fn join(items: impl Iterator<Item = String>, sep: &str) -> String {
    items.collect::<Vec<_>>().join(sep)
}
