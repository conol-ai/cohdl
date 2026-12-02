//! RFC-035 §4: the ONE derivation behind every rendering of a footprint's 3D
//! model — the `.kicad_mod` clause, the `.kicad_pcb` clause, the copied file
//! and the `-models.json` manifest row.
//!
//! Two layers, one answer:
//!
//! - [`model_ref`] is pure: from the world and one footprint it computes the
//!   output-relative file (`3d/<scope>__<basename>`) and both numeric
//!   triples, already rendered. Both KiCad emitters call it and render
//!   [`ModelRef::kicad_clause`] — neither re-derives a name or a transform —
//!   so the two clauses for one footprint are the same bytes by construction.
//! - [`collect`] adds what only the file system knows — the source path, its
//!   bytes and their sha256 — on top of the SAME `ModelRef`, for the copy and
//!   the manifest. It never re-derives a name either.
//!
//! The compiler never reads a model's contents for meaning: it hashes the
//! bytes and copies them, nothing more.

use crate::ast::FootprintDef;
use crate::ir::DesignIr;
use crate::resolve::World;
use std::collections::BTreeMap;
use std::fmt::Write as _;
use std::path::{Path, PathBuf};

/// A footprint's model, fully derived and rendered — everything an emitter
/// needs, with no file-system knowledge.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct ModelRef {
    /// The footprint's fully-qualified path, as the compiler spells it.
    pub footprint: String,
    /// The owning package's declared name (`@st/stm32`), or its FQ root
    /// when the compile carries no package-name map (single-file and
    /// in-memory checks).
    pub package: String,
    /// The package-relative source path, exactly as written in `model "…"`.
    pub path: String,
    /// The output-relative copy: `3d/<scope>__<basename>`.
    pub file: String,
    /// `at (x, y, z)` in millimetres, rendered (see [`render_mm`]), in the
    /// footprint's own frame (+y down, the frame pads use, RFC-035 §1). This
    /// is what the neutral manifest carries.
    pub offset: [String; 3],
    /// The same offset in KiCad's 3D model frame, whose +y is the board's -y:
    /// `(x, -y, z)`. Consumers convert on the way out; KiCad's y-up is
    /// KiCad's convention, not the language's.
    pub kicad_offset: [String; 3],
    /// `rotate (rx, ry, rz)` in whole degrees, rendered.
    pub rotate: [String; 3],
}

impl ModelRef {
    /// KiCad's own clause, in the shape pcbnew itself writes (pinned against
    /// a pcbnew-saved KiCad 10 board): `offset`, then the identity `scale`
    /// KiCad always carries, then `rotate`, each an `(xyz …)` triple. CoHDL
    /// has no scale (RFC-035 §1); `(xyz 1 1 1)` is KiCad's representation of
    /// "none", not a scale feature. The path resolves under `${KIPRJMOD}`,
    /// which is the output directory when it is opened as a project.
    pub fn kicad_clause(&self) -> String {
        format!(
            "(model {} (offset (xyz {} {} {})) (scale (xyz 1 1 1)) (rotate (xyz {} {} {})))",
            quote(&format!("${{KIPRJMOD}}/{}", self.file)),
            self.kicad_offset[0],
            self.kicad_offset[1],
            self.kicad_offset[2],
            self.rotate[0],
            self.rotate[1],
            self.rotate[2],
        )
    }
}

/// `<scope>`: the owning package's name with path separators mapped to `_`
/// (`@st/stm32` → `@st_stm32`). Unconditional — never "only on collision" —
/// so a file's output name does not depend on which other packages happen
/// to be in the graph.
pub fn scope(package: &str) -> String {
    package.replace(['/', '\\'], "_")
}

/// A length in millimetres for the KiCad clause and the manifest — one form,
/// so a reader can compare the two literally: no unit, no exponent, the
/// shortest decimal (trailing zeros trimmed), never `-0`, and at most six
/// decimals. A literal finer than a nanometre is rounded half away from zero
/// to the nanometre — the only rounding on this path; every literal of six
/// or fewer decimals renders exactly.
pub fn render_mm(femto: i128) -> String {
    const PER_NM: i128 = 1_000_000_000; // femto-mm per nanometre (10^-6 mm)
    let half = PER_NM / 2;
    let nm = if femto >= 0 {
        (femto + half) / PER_NM
    } else {
        -((-femto + half) / PER_NM)
    };
    crate::emit::geom::render(nm, 6)
}

/// RFC-035's pure derivation for one footprint: `None` when it carries no
/// `model`. `fq` is the footprint's key in `world.footprints`.
pub fn model_ref(world: &World, fq: &str, fp: &FootprintDef) -> Option<ModelRef> {
    let m = fp.model.as_ref()?;
    let root = fq.split("::").next().unwrap_or(fq);
    let package = world
        .package_names
        .get(root)
        .cloned()
        .unwrap_or_else(|| root.to_string());
    let basename = m.path.rsplit(['/', '\\']).next().unwrap_or(&m.path);
    let (offset, kicad_offset) = match &m.offset {
        Some((x, y, z)) => (
            [render_mm(x.femto), render_mm(y.femto), render_mm(z.femto)],
            [render_mm(x.femto), render_mm(-y.femto), render_mm(z.femto)],
        ),
        None => (
            ["0".to_string(), "0".to_string(), "0".to_string()],
            ["0".to_string(), "0".to_string(), "0".to_string()],
        ),
    };
    let rotate = match m.rotate {
        Some((rx, ry, rz)) => [rx.to_string(), ry.to_string(), rz.to_string()],
        None => ["0".to_string(), "0".to_string(), "0".to_string()],
    };
    Some(ModelRef {
        footprint: fq.to_string(),
        file: format!("3d/{}__{}", scope(&package), basename),
        package,
        path: m.path.clone(),
        offset,
        kicad_offset,
        rotate,
    })
}

/// A model the build copies: the derived reference plus what the file system
/// says about its source.
#[derive(Debug, Clone)]
pub struct ModelFile {
    pub r: ModelRef,
    /// The source file, absolute where the platform can say so.
    pub source: PathBuf,
    pub bytes: Vec<u8>,
    /// Lower-case hex sha256 of `bytes`.
    pub sha256: String,
}

/// Every model the build emits a clause for — the footprints `.kicad_mod`
/// projects (each bound part's primary and alternates, the set the board's
/// placed footprints are drawn from) — in fully-qualified-path order.
/// `package_dirs` maps an FQ root to its package directory (the same map the
/// E817 probe uses; E817 has already passed). Two DIFFERENT sources that
/// derive the same output file are an error: one would silently overwrite
/// the other. The same source reached from two footprints is one file.
pub fn collect(
    world: &World,
    ir: &DesignIr,
    package_dirs: &BTreeMap<String, PathBuf>,
) -> Result<Vec<ModelFile>, String> {
    let mut out = Vec::new();
    let mut claimed: BTreeMap<String, (String, String)> = BTreeMap::new();
    for fq in crate::emit::kicad_mod::used_footprints(world, ir) {
        let Some(fp) = world.footprints.get(fq) else {
            continue;
        };
        let Some(r) = model_ref(world, fq, fp) else {
            continue;
        };
        let root = fq.split("::").next().unwrap_or(fq);
        let dir = package_dirs.get(root).ok_or_else(|| {
            format!(
                "footprint `{}`: no package directory is known for `{}` to copy its 3D model from",
                fq, root
            )
        })?;
        let identity = (r.package.clone(), r.path.clone());
        if let Some(prev) = claimed.get(&r.file) {
            if *prev != identity {
                return Err(format!(
                    "3D models `{}` and `{}` of package `{}` would both be copied to `{}` — rename one of the files",
                    prev.1, r.path, r.package, r.file
                ));
            }
        }
        claimed.insert(r.file.clone(), identity);
        let joined = dir.join(&r.path);
        let bytes = std::fs::read(&joined)
            .map_err(|e| format!("cannot read 3D model `{}`: {}", joined.display(), e))?;
        let sha256 = crate::hash::sha256_hex(&bytes);
        let source = std::fs::canonicalize(&joined).unwrap_or(joined);
        out.push(ModelFile {
            r,
            source,
            bytes,
            sha256,
        });
    }
    Ok(out)
}

/// `<design>-models.json`, schema_version 1: one row per footprint, sorted
/// by its fully-qualified path; paths relative to the output directory;
/// `offset_mm`/`rotate_deg` as JSON numbers in the footprint's own frame
/// (the source's `at`/`rotate`, +y down); the KiCad clause carries the same
/// offset with y negated. Hand-rolled like every other emitter (zero dependencies).
pub fn manifest_json(files: &[ModelFile]) -> String {
    let mut rows: Vec<&ModelFile> = files.iter().collect();
    rows.sort_by(|a, b| a.r.footprint.cmp(&b.r.footprint));
    let js = crate::emit::json::json_str;
    let mut s = String::from("{\n  \"schema_version\": 1,\n  \"models\": [");
    for (i, f) in rows.iter().enumerate() {
        s.push_str(if i == 0 { "\n" } else { ",\n" });
        let _ = write!(
            s,
            "    {{\n      \"footprint\": {},\n      \"file\": {},\n      \"sha256\": {},\n      \"offset_mm\": [{}, {}, {}],\n      \"rotate_deg\": [{}, {}, {}]\n    }}",
            js(&f.r.footprint),
            js(&f.r.file),
            js(&f.sha256),
            f.r.offset[0],
            f.r.offset[1],
            f.r.offset[2],
            f.r.rotate[0],
            f.r.rotate[1],
            f.r.rotate[2],
        );
    }
    if !rows.is_empty() {
        s.push_str("\n  ");
    }
    s.push_str("]\n}\n");
    s
}

/// The copies to write: each output file once (two footprints may share
/// one source), in output-path order.
pub fn unique_files(files: &[ModelFile]) -> Vec<&ModelFile> {
    let mut seen: BTreeMap<&str, &ModelFile> = BTreeMap::new();
    for f in files {
        seen.entry(f.r.file.as_str()).or_insert(f);
    }
    seen.into_values().collect()
}

/// An output-relative model path under `out_dir`, joined segment by segment.
pub fn out_path(out_dir: &Path, file: &str) -> PathBuf {
    file.split('/')
        .fold(out_dir.to_path_buf(), |p, seg| p.join(seg))
}

fn quote(s: &str) -> String {
    format!("\"{}\"", s.replace('\\', "\\\\").replace('"', "\\\""))
}

#[cfg(test)]
mod tests {
    use super::{render_mm, scope};

    #[test]
    fn render_mm_is_exact_to_six_decimals_and_never_negative_zero() {
        let f = |mm: f64| (mm * 1e15).round() as i128;
        assert_eq!(render_mm(0), "0");
        assert_eq!(render_mm(f(0.55)), "0.55");
        assert_eq!(render_mm(f(-0.55)), "-0.55");
        assert_eq!(render_mm(f(1.0)), "1");
        assert_eq!(render_mm(f(0.123456)), "0.123456");
        // Finer than a nanometre: rounded half away from zero.
        assert_eq!(render_mm(1_234_567_500_000), "0.001235");
        assert_eq!(render_mm(-1_234_567_500_000), "-0.001235");
        // A sub-half-nanometre negative rounds to zero, rendered `0`.
        assert_eq!(render_mm(-400_000_000), "0");
    }

    #[test]
    fn scope_maps_path_separators() {
        assert_eq!(scope("@st/stm32"), "@st_stm32");
        assert_eq!(scope("passive"), "passive");
        assert_eq!(scope("rpi-pico2"), "rpi-pico2");
    }
}
