//! RFC-010: structured diagnostics — `cohdl check --json` / `cohdl build --json`.
//!
//! A versioned, byte-stable JSON re-projection of the exact `Diagnostic`
//! values the pipeline already produced. Nothing is invented: every field maps
//! 1:1 onto the real `Diagnostic`/`Label`/`Span` types (src/diag.rs,
//! src/span.rs), with spans resolved to 1-based line/col via the existing
//! `SourceMap`. The plain-text renderer and this emitter read the *same*
//! `Diagnostics` list, so they can never disagree on which diagnostics exist —
//! the RFC-010 equivalence guarantee, checked in tests/json_output.rs.
//!
//! Hand-rolled (zero external dependencies, per the project constitution) and
//! deterministic: `checked.diags` is already sorted, so same source → same
//! bytes.

use crate::diag::{Label, Severity};
use crate::pipeline::Checked;
use crate::span::{SourceMap, Span};
use std::collections::BTreeMap;
use std::fmt::Write as _;

/// Bumped only on a breaking change to this schema's *shape* — never for new
/// diagnostic codes or messages (those are ordinary content).
pub const SCHEMA_VERSION: u32 = 1;

/// Emitted-artifact paths for `build --json`, present only on a passing build.
pub struct SupplierBuildArtifacts {
    pub bom: String,
    pub map: String,
    pub cpl: Option<String>,
    pub bottom_rotation: String,
}

pub struct BuildArtifacts {
    pub netlist: String,
    pub bom: String,
    /// Supplier ID to its successfully written supplier artifacts.
    pub suppliers: BTreeMap<String, SupplierBuildArtifacts>,
    /// RFC-034 neutral CPL path, present only for a physical placed design.
    pub cpl: Option<String>,
    /// RFC-013 `layout.json` path, present only when the design emits one.
    pub layout: Option<String>,
    /// RFC-015 IPC-2581 document path, present only when `--emit ipc2581`
    /// was requested (same only-when-emitted pattern as `layout`).
    pub ipc2581: Option<String>,
    /// Native KiCad board path, present only when `--emit kicad_pcb` was
    /// requested (same only-when-emitted pattern).
    pub kicad_pcb: Option<String>,
    /// LCEDA Pro `.enet` netlist path, present only when `--emit easyeda`
    /// was requested (same only-when-emitted pattern).
    pub easyeda: Option<String>,
    /// RFC-018 `.kicad_mod` projections, present only when the design uses
    /// pad-bearing footprints (one path per projected footprint).
    pub kicad_mod: Vec<String>,
    /// RFC-027 Quilter physics-constraint CSV paths, present only when the
    /// design carries physics facts (the same only-when-emitted pattern).
    pub quilter: Option<Vec<String>>,
    /// RFC-036-draft `<name>-contracts.json` path, present only when a
    /// reachable declaration carries a clause or sequence (only-when-emitted).
    pub contracts: Option<String>,
}

/// A span resolved to the JSON schema's location shape (1-based line/col).
pub struct JsonLoc {
    pub file: String,
    pub start_line: u32,
    pub start_col: u32,
    pub end_line: u32,
    pub end_col: u32,
    pub message: String,
}

/// One diagnostic in the schema's shape — the structured model the JSON string
/// is serialized from, exposed so the equivalence test can compare it directly
/// against the plain-text renderer's view of the same `Diagnostic`s.
pub struct JsonDiag {
    pub code: &'static str,
    pub severity: &'static str,
    pub message: String,
    pub primary: JsonLoc,
    pub secondary: Vec<JsonLoc>,
    pub help: Vec<String>,
}

fn loc(sm: &SourceMap, span: Span, message: &str) -> JsonLoc {
    let start = sm.line_col(span.file, span.start);
    let end = sm.line_col(span.file, span.end);
    JsonLoc {
        file: sm.name(span.file).to_string(),
        start_line: start.line,
        start_col: start.col,
        end_line: end.line,
        end_col: end.col,
        message: message.to_string(),
    }
}

fn label_loc(sm: &SourceMap, label: &Label) -> JsonLoc {
    loc(sm, label.span, &label.message)
}

/// The structured diagnostic model, one entry per pipeline `Diagnostic`, in the
/// same order the plain-text renderer emits them.
pub fn model(checked: &Checked) -> Vec<JsonDiag> {
    checked
        .diags
        .iter()
        .map(|d| JsonDiag {
            code: d.code,
            severity: match d.severity {
                Severity::Error => "error",
                Severity::Warning => "warning",
            },
            message: d.message.clone(),
            primary: label_loc(&checked.sm, &d.primary),
            secondary: d
                .secondary
                .iter()
                .map(|l| label_loc(&checked.sm, l))
                .collect(),
            help: d.help.clone(),
        })
        .collect()
}

/// The verdict string, computed identically to the CLI's exit-code logic:
/// any error-severity diagnostic ⇒ "fail".
pub fn verdict(checked: &Checked) -> &'static str {
    if checked.diags.has_errors() {
        "fail"
    } else {
        "pass"
    }
}

/// Render the full `--json` document. `build` is `Some` only for a passing
/// `build` invocation (adds the `build` object naming emitted artifacts).
pub fn render(checked: &Checked, build: Option<&BuildArtifacts>) -> String {
    let diags = model(checked);
    let mut out = String::new();
    out.push_str("{\n");
    let _ = writeln!(out, "  \"schema_version\": {},", SCHEMA_VERSION);
    let _ = writeln!(out, "  \"verdict\": \"{}\",", verdict(checked));

    if diags.is_empty() {
        out.push_str("  \"diagnostics\": []");
    } else {
        out.push_str("  \"diagnostics\": [\n");
        for (i, d) in diags.iter().enumerate() {
            write_diag(&mut out, d);
            out.push_str(if i + 1 < diags.len() { ",\n" } else { "\n" });
        }
        out.push_str("  ]");
    }

    if let Some(b) = build {
        out.push_str(",\n  \"build\": {\n");
        // Fixed key order; optional keys (layout, ipc2581) appear only when
        // their artifact was emitted. The last present key has no comma.
        let mut entries: Vec<(&str, &str)> =
            vec![("netlist", b.netlist.as_str()), ("bom", b.bom.as_str())];
        if let Some(path) = &b.layout {
            entries.push(("layout", path));
        }
        if let Some(path) = &b.cpl {
            entries.push(("cpl", path));
        }
        if let Some(path) = &b.ipc2581 {
            entries.push(("ipc2581", path));
        }
        if let Some(path) = &b.kicad_pcb {
            entries.push(("kicad_pcb", path));
        }
        if let Some(path) = &b.easyeda {
            entries.push(("easyeda", path));
        }
        if let Some(path) = &b.contracts {
            entries.push(("contracts", path));
        }
        let has_mods = !b.kicad_mod.is_empty();
        let has_quilter = b.quilter.is_some();
        let has_suppliers = !b.suppliers.is_empty();
        for (i, (key, path)) in entries.iter().enumerate() {
            let comma = if i + 1 < entries.len() || has_mods || has_quilter || has_suppliers {
                ","
            } else {
                ""
            };
            let _ = writeln!(out, "    \"{}\": {}{}", key, json_str(path), comma);
        }
        if has_mods {
            out.push_str("    \"kicad_mod\": [\n");
            for (i, p) in b.kicad_mod.iter().enumerate() {
                let comma = if i + 1 < b.kicad_mod.len() { "," } else { "" };
                let _ = writeln!(out, "      {}{}", json_str(p), comma);
            }
            if has_quilter || has_suppliers {
                out.push_str("    ],\n");
            } else {
                out.push_str("    ]\n");
            }
        }
        // RFC-027: the Quilter CSV set, only when emitted.
        if let Some(csvs) = &b.quilter {
            out.push_str("    \"quilter\": [\n");
            for (i, p) in csvs.iter().enumerate() {
                let comma = if i + 1 < csvs.len() { "," } else { "" };
                let _ = writeln!(out, "      {}{}", json_str(p), comma);
            }
            if has_suppliers {
                out.push_str("    ],\n");
            } else {
                out.push_str("    ]\n");
            }
        }
        if has_suppliers {
            out.push_str("    \"suppliers\": {\n");
            for (index, (supplier, artifacts)) in b.suppliers.iter().enumerate() {
                let comma = if index + 1 < b.suppliers.len() {
                    ","
                } else {
                    ""
                };
                let _ = writeln!(out, "      {}: {{", json_str(supplier));
                let _ = writeln!(
                    out,
                    "        \"bottom_rotation\": {},",
                    json_str(&artifacts.bottom_rotation)
                );
                let _ = writeln!(out, "        \"bom\": {},", json_str(&artifacts.bom));
                let _ = writeln!(
                    out,
                    "        \"map\": {}{}",
                    json_str(&artifacts.map),
                    if artifacts.cpl.is_some() { "," } else { "" }
                );
                if let Some(path) = &artifacts.cpl {
                    let _ = writeln!(out, "        \"cpl\": {}", json_str(path));
                }
                let _ = writeln!(out, "      }}{}", comma);
            }
            out.push_str("    }\n");
        }
        out.push_str("  }");
    }
    out.push_str("\n}\n");
    out
}

/// RFC-029: render a `--json` document for a package-resolution failure —
/// the same schema shape (schema_version / verdict / diagnostics), built
/// from pre-source `PackageDiag`s (manifest/lock file + line, no span; the
/// location degrades to a whole-line anchor at column 1).
pub fn render_package_failure(diags: &[crate::deps::PackageDiag]) -> String {
    let model: Vec<JsonDiag> = diags
        .iter()
        .map(|d| JsonDiag {
            code: d.code,
            severity: if d.severity == "warning" {
                "warning"
            } else {
                "error"
            },
            message: d.message.clone(),
            primary: JsonLoc {
                file: d.file.clone(),
                start_line: d.line.max(1),
                start_col: 1,
                end_line: d.line.max(1),
                end_col: 1,
                message: String::new(),
            },
            secondary: Vec::new(),
            help: d.help.clone(),
        })
        .collect();
    let mut out = String::new();
    out.push_str("{\n");
    let _ = writeln!(out, "  \"schema_version\": {},", SCHEMA_VERSION);
    out.push_str("  \"verdict\": \"fail\",\n");
    if model.is_empty() {
        out.push_str("  \"diagnostics\": []");
    } else {
        out.push_str("  \"diagnostics\": [\n");
        for (i, d) in model.iter().enumerate() {
            write_diag(&mut out, d);
            out.push_str(if i + 1 < model.len() { ",\n" } else { "\n" });
        }
        out.push_str("  ]");
    }
    out.push_str("\n}\n");
    out
}

fn write_diag(out: &mut String, d: &JsonDiag) {
    out.push_str("    {\n");
    let _ = writeln!(out, "      \"code\": {},", json_str(d.code));
    let _ = writeln!(out, "      \"severity\": {},", json_str(d.severity));
    let _ = writeln!(out, "      \"message\": {},", json_str(&d.message));
    out.push_str("      \"primary\": ");
    write_loc(out, &d.primary, 6);
    out.push_str(",\n");
    if d.secondary.is_empty() {
        out.push_str("      \"secondary\": [],\n");
    } else {
        out.push_str("      \"secondary\": [\n");
        for (i, l) in d.secondary.iter().enumerate() {
            out.push_str("        ");
            write_loc(out, l, 8);
            out.push_str(if i + 1 < d.secondary.len() {
                ",\n"
            } else {
                "\n"
            });
        }
        out.push_str("      ],\n");
    }
    if d.help.is_empty() {
        out.push_str("      \"help\": []\n");
    } else {
        out.push_str("      \"help\": [\n");
        for (i, h) in d.help.iter().enumerate() {
            let _ = write!(out, "        {}", json_str(h));
            out.push_str(if i + 1 < d.help.len() { ",\n" } else { "\n" });
        }
        out.push_str("      ]\n");
    }
    out.push_str("    }");
}

/// Serialize a location object. `indent` is the column the opening brace sits
/// at; nested fields indent two further.
fn write_loc(out: &mut String, l: &JsonLoc, indent: usize) {
    let pad = " ".repeat(indent + 2);
    out.push_str("{\n");
    let _ = writeln!(out, "{}\"file\": {},", pad, json_str(&l.file));
    let _ = writeln!(out, "{}\"start_line\": {},", pad, l.start_line);
    let _ = writeln!(out, "{}\"start_col\": {},", pad, l.start_col);
    let _ = writeln!(out, "{}\"end_line\": {},", pad, l.end_line);
    let _ = writeln!(out, "{}\"end_col\": {},", pad, l.end_col);
    let _ = writeln!(out, "{}\"message\": {}", pad, json_str(&l.message));
    let _ = write!(out, "{}}}", " ".repeat(indent));
}

/// A JSON string literal, escaped per RFC 8259.
pub(crate) fn json_str(s: &str) -> String {
    let mut out = String::with_capacity(s.len() + 2);
    out.push('"');
    for c in s.chars() {
        match c {
            '"' => out.push_str("\\\""),
            '\\' => out.push_str("\\\\"),
            '\n' => out.push_str("\\n"),
            '\r' => out.push_str("\\r"),
            '\t' => out.push_str("\\t"),
            c if (c as u32) < 0x20 => {
                let _ = write!(out, "\\u{:04x}", c as u32);
            }
            c => out.push(c),
        }
    }
    out.push('"');
    out
}
