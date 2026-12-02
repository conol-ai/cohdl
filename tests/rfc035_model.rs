//! RFC-035 stage 1: the footprint `model` clause — its language surface
//! (parse, `fmt`), the declaration-time structure check (E816) and the
//! build/publish existence check (E817). Emission (stage 2) is covered by
//! `tests/rfc035_emit.rs`; here a model may change only the `.kicad_mod` it
//! belongs to, by exactly its one clause line.

use cohdl::lock::LockState;
use cohdl::pipeline::{build_artifacts, check_files_in, check_model_files};
use std::path::{Path, PathBuf};
use std::process::Command;

const PAD: &str =
    "pub pad P { shape: rect, size: (0.6mm, 0.7mm), layer: top_copper, plating: smd }\n";

/// A single-pad footprint whose body ends with `line` (a `model` clause, or
/// anything under test).
fn footprint_with(line: &str) -> String {
    format!("{PAD}pub footprint F {{\n    pad 1: P at (0mm, 0mm)\n    {line}\n}}\n")
}

fn check(src: &str) -> cohdl::pipeline::Checked {
    let files = vec![("main.cohdl".to_string(), src.to_string())];
    let mut checked = check_files_in("board", &files, None).expect("selection");
    checked.diags.sort(&checked.sm);
    checked
}

/// Every error as (code, the exact source text under its primary span).
fn errors(src: &str) -> Vec<(String, String)> {
    let checked = check(src);
    checked
        .diags
        .iter()
        .filter(|d| d.severity == cohdl::diag::Severity::Error)
        .map(|d| {
            let span = d.primary.span;
            let text = checked.sm.text(span.file);
            (
                d.code.to_string(),
                text[span.start as usize..span.end as usize].to_string(),
            )
        })
        .collect()
}

/// The clause produces exactly one error: E816 at exactly `at`.
fn assert_e816(line: &str, at: &str) {
    let src = footprint_with(line);
    let errs = errors(&src);
    assert_eq!(
        errs,
        vec![("E816".to_string(), at.to_string())],
        "for `{line}`:\n{}",
        check(&src).diags.render(&check(&src).sm)
    );
}

fn assert_clean(src: &str) {
    let checked = check(src);
    assert!(
        !checked.diags.has_errors(),
        "{}",
        checked.diags.render(&checked.sm)
    );
}

// ---------------------------------------------------------------------------
// Accepted forms
// ---------------------------------------------------------------------------

#[test]
fn the_full_clause_and_its_shorter_forms_check_clean() {
    for line in [
        r#"model "3d/SOT-23.step" at (0mm, 0mm, 0.55mm) rotate (0, 0, 180)"#,
        r#"model "3d/SOT-23.step""#,
        r#"model "3d/SOT-23.step" at (0.1mm, -0.2mm, -0.55mm)"#,
        r#"model "3d/SOT-23.step" rotate (90, 0, 359)"#,
        r#"model "SOT-23.stp""#,
        r#"model "./3d/legacy.wrl""#,
        // The extension set is case-insensitive.
        r#"model "3d/A.STEP""#,
        r#"model "3d/A.Stp""#,
        r#"model "3d/A.WRL""#,
    ] {
        assert_clean(&footprint_with(line));
    }
}

#[test]
fn a_footprint_may_carry_only_a_model() {
    assert_clean(&format!(
        "{PAD}pub footprint F {{\n    model \"3d/x.step\"\n}}\n"
    ));
}

#[test]
fn model_stays_an_ordinary_identifier_outside_a_footprint_body() {
    // `model` as a device, a pin, an instance and a net name — beside a real
    // `model` clause — and, separately, as a footprint name: none of these
    // change meaning.
    assert_clean(&format!(
        "{PAD}pub footprint model {{\n    model \"3d/x.step\"\n}}\n"
    ));
    let src = format!(
        "{PAD}pub footprint LAND {{\n    pad 1: P at (0mm, 0mm)\n    model \"3d/x.step\"\n}}\n\
         pub device model {{ pins {{ model: 1 [passive] }} }}\n\
         pub part model_part: model {{ primary {{ mfr: \"m\", mpn: \"n\", footprint: LAND }} }}\n\
         design B {{\n    inst model: model_part\n    net model: model.model\n}}\n"
    );
    assert_clean(&src);
    assert!(!cohdl::lex::is_keyword("model"));
}

// ---------------------------------------------------------------------------
// E816 — one sub-case per test, each at its exact span
// ---------------------------------------------------------------------------

#[test]
fn e816_at_takes_exactly_three_values() {
    assert_e816(r#"model "3d/a.step" at (1mm, 2mm)"#, "(1mm, 2mm)");
    assert_e816(
        r#"model "3d/a.step" at (1mm, 2mm, 3mm, 4mm)"#,
        "(1mm, 2mm, 3mm, 4mm)",
    );
    assert_e816(r#"model "3d/a.step" at ()"#, "()");
}

#[test]
fn e816_rotate_takes_exactly_three_values() {
    assert_e816(r#"model "3d/a.step" rotate (0, 90)"#, "(0, 90)");
}

#[test]
fn e816_a_bare_number_in_at() {
    assert_e816(r#"model "3d/a.step" at (1, 0mm, 0.5mm)"#, "1");
}

#[test]
fn e816_another_unit_in_at() {
    assert_e816(r#"model "3d/a.step" at (0mm, 5V, 0.5mm)"#, "5V");
}

#[test]
fn lexer_unit_errors_still_apply_inside_at() {
    // An unknown suffix is the lexer's E103, as everywhere.
    let errs = errors(&footprint_with(
        r#"model "3d/a.step" at (1xyz, 0mm, 0.5mm)"#,
    ));
    assert!(errs.iter().any(|(c, _)| c == "E103"), "{errs:?}");
}

#[test]
fn e816_an_angle_outside_0_to_359() {
    assert_e816(r#"model "3d/a.step" rotate (0, 0, 360)"#, "360");
    assert_e816(r#"model "3d/a.step" rotate (0, -90, 0)"#, "-90");
    assert_e816(
        r#"model "3d/a.step" rotate (99999999999999999999, 0, 0)"#,
        "99999999999999999999",
    );
}

#[test]
fn e816_a_non_integer_angle() {
    assert_e816(r#"model "3d/a.step" rotate (0, 90.5, 0)"#, "90.5");
    assert_e816(r#"model "3d/a.step" rotate (0, 0, 1mm)"#, "1mm");
}

#[test]
fn e816_a_missing_path() {
    assert_e816("model", "model");
    assert_e816("model at (0mm, 0mm, 1mm)", "model");
}

#[test]
fn e816_a_non_string_path() {
    assert_e816("model sot23", "sot23");
    assert_e816("model 3", "3");
}

#[test]
fn e816_an_absolute_path() {
    assert_e816(r#"model "/usr/share/kicad/3d/a.step""#, "/");
    assert_e816(r#"model "\\server\a.step""#, "\\");
}

#[test]
fn e816_a_variable_path() {
    assert_e816(
        r#"model "${KICAD10_3DMODEL_DIR}/Package_TO_SOT_SMD.3dshapes/SOT-23.step""#,
        "${KICAD10_3DMODEL_DIR}",
    );
    assert_e816(r#"model "3d/$KIPRJMOD/a.step""#, "$KIPRJMOD");
}

#[test]
fn e816_a_windows_drive() {
    assert_e816(r#"model "C:/models/a.step""#, "C:");
}

#[test]
fn e816_a_path_escaping_the_package_with_dotdot() {
    assert_e816(r#"model "../other/a.step""#, "..");
    assert_e816(r#"model "3d/../../a.step""#, "..");
}

#[test]
fn e816_a_url() {
    assert_e816(r#"model "https://example.com/a.step""#, "https://");
}

#[test]
fn e816_an_extension_outside_the_closed_set() {
    assert_e816(r#"model "3d/a.obj""#, ".obj");
    assert_e816(r#"model "3d/a.step.gz""#, ".gz");
    assert_e816(r#"model "3d/a""#, "a");
}

#[test]
fn e816_a_second_model_in_one_footprint() {
    assert_e816(
        "model \"3d/a.step\"\n    model \"3d/b.step\" rotate (0, 0, 90)",
        "model \"3d/b.step\" rotate (0, 0, 90)",
    );
}

#[test]
fn e816_restating_the_default_offset() {
    assert_e816(r#"model "3d/a.step" at (0mm, 0mm, 0mm)"#, "(0mm, 0mm, 0mm)");
    // Zero is zero however it is spelt.
    assert_e816(
        r#"model "3d/a.step" at (0mm, 0.0mm, -0mm)"#,
        "(0mm, 0.0mm, -0mm)",
    );
}

#[test]
fn e816_restating_the_default_rotation() {
    assert_e816(r#"model "3d/a.step" rotate (0, 0, 0)"#, "(0, 0, 0)");
}

#[test]
fn e816_scale_is_not_part_of_the_clause() {
    assert_e816(r#"model "3d/a.step" scale (1, 1, 1)"#, "scale");
}

#[test]
fn e816_at_after_rotate_and_repeated_modifiers() {
    assert_e816(
        r#"model "3d/a.step" rotate (0, 0, 90) at (0mm, 0mm, 1mm)"#,
        "at",
    );
    assert_e816(
        r#"model "3d/a.step" at (0mm, 0mm, 1mm) at (0mm, 0mm, 2mm)"#,
        "at",
    );
    assert_e816(
        r#"model "3d/a.step" rotate (0, 0, 90) rotate (0, 0, 180)"#,
        "rotate",
    );
}

#[test]
fn a_broken_model_does_not_swallow_the_members_after_it() {
    // The bad clause is one E816; the pad after it still parses (its unknown
    // pad symbol is reported), and the footprint still closes.
    let src = format!(
        "{PAD}pub footprint F {{\n    model at (0mm, 0mm, 1mm)\n    pad 2: Q at (1mm, 0mm)\n}}\npub footprint G {{}}\n"
    );
    let codes: Vec<String> = errors(&src).into_iter().map(|(c, _)| c).collect();
    assert_eq!(codes, vec!["E816".to_string(), "E202".to_string()], "{src}");
}

// ---------------------------------------------------------------------------
// fmt
// ---------------------------------------------------------------------------

#[test]
fn fmt_canonicalizes_the_clause_and_is_idempotent() {
    let messy = format!(
        "{PAD}pub footprint F {{\n    pad 1: P at (0mm, 0mm)\n    model   \"3d/SOT-23.step\"  at (0mm,0mm,  0.55mm)rotate(0,0,180) // body\n}}\n"
    );
    let once = cohdl::fmt::format_source("main.cohdl", &messy).unwrap();
    assert!(
        once.contains(
            "    model \"3d/SOT-23.step\" at (0mm, 0mm, 0.55mm) rotate (0, 0, 180) // body\n"
        ),
        "{once}"
    );
    let twice = cohdl::fmt::format_source("main.cohdl", &once).unwrap();
    assert_eq!(once, twice);
}

#[test]
fn fmt_keeps_source_order_and_each_part_of_the_clause() {
    let src = format!(
        "{PAD}pub footprint F {{\n    model \"3d/a.stp\" rotate (0, 0, 90)\n    pad 1: P at (0mm, 0mm)\n}}\npub footprint G {{\n    model \"3d/b.wrl\" at (0mm, 0mm, -0.1mm)\n}}\n"
    );
    let out = cohdl::fmt::format_source("main.cohdl", &src).unwrap();
    let f = out
        .find("model \"3d/a.stp\" rotate (0, 0, 90)\n")
        .expect(&out);
    let pad = out.find("pad 1: P at (0mm, 0mm)").expect(&out);
    assert!(f < pad, "source order kept:\n{out}");
    assert!(
        out.contains("    model \"3d/b.wrl\" at (0mm, 0mm, -0.1mm)\n"),
        "{out}"
    );
}

#[test]
fn fmt_never_spells_a_default() {
    let src = footprint_with(r#"model "3d/a.step" at (0mm, 0mm, 0mm) rotate (0, 0, 0)"#);
    let out = cohdl::fmt::format_source("main.cohdl", &src).unwrap();
    assert!(out.contains("    model \"3d/a.step\"\n"), "{out}");
    // An ill-typed zero is not a default: fmt keeps it for check to report.
    let src = footprint_with(r#"model "3d/a.step" at (0V, 0mm, 0mm)"#);
    let out = cohdl::fmt::format_source("main.cohdl", &src).unwrap();
    assert!(out.contains("at (0V, 0mm, 0mm)"), "{out}");
}

#[test]
fn fmt_leaves_a_footprint_without_a_model_untouched() {
    let canonical = format!(
        "{}pub footprint F {{\n    pad 1: P at (0mm, 0mm)\n    courtyard {{ shape: rect, at: (0mm, 0mm), size: (1mm, 1mm) }}\n}}\n",
        cohdl::fmt::format_source("p.cohdl", PAD).unwrap()
    );
    assert_eq!(
        cohdl::fmt::format_source("main.cohdl", &canonical).unwrap(),
        canonical
    );
}

// ---------------------------------------------------------------------------
// Artifacts: stage 1 emits nothing for a model
// ---------------------------------------------------------------------------

fn design_src(model_line: &str) -> String {
    format!(
        "{PAD}pub footprint FP {{\n    pad 1: P at (-0.5mm, 0mm)\n    pad 2: P at (0.5mm, 0mm)\n    courtyard {{ shape: rect, at: (0mm, 0mm), size: (1.9mm, 1.0mm) }}\n    {model_line}\n}}\n\
         pub device Res {{ pins {{ A: 1 [passive], B: 2 [passive] }} }}\n\
         pub part R1: Res {{ primary {{ mfr: \"m\", mpn: \"n\", footprint: FP }} }}\n\
         design B {{\n    inst r1: R1\n    inst r2: R1\n    net N: r1.A, r2.A\n    net M: r1.B, r2.B\n}}\n"
    )
}

/// Netlist, BOM, lock and every `.kicad_mod` of one build.
fn artifacts(src: &str) -> (String, String, String, Vec<(String, String, String)>) {
    let mut checked = check(src);
    assert!(
        !checked.diags.has_errors(),
        "{}",
        checked.diags.render(&checked.sm)
    );
    let a = build_artifacts(&mut checked, &LockState::default()).expect("builds");
    let mods =
        cohdl::emit::kicad_mod::emit_kicad_mods(&checked.world, checked.ir.as_ref().unwrap())
            .unwrap();
    (a.netlist, a.bom, a.lock.render(), mods)
}

#[test]
fn a_model_changes_only_its_kicad_mod_and_only_by_its_clause() {
    let without = artifacts(&design_src(""));
    let with = artifacts(&design_src(
        r#"model "3d/r.step" at (0mm, 0mm, 0.2mm) rotate (0, 0, 90)"#,
    ));
    // Netlist, BOM and lock: byte-identical.
    assert_eq!(
        (&without.0, &without.1, &without.2),
        (&with.0, &with.1, &with.2)
    );
    // The `.kicad_mod`: identical once its one `(model …)` line is removed.
    assert_eq!(without.3.len(), with.3.len());
    for (a, b) in without.3.iter().zip(&with.3) {
        let stripped: String =
            b.2.lines()
                .filter(|l| !l.trim_start().starts_with("(model "))
                .map(|l| format!("{l}\n"))
                .collect();
        assert_eq!((&a.0, &a.1, &a.2), (&b.0, &b.1, &stripped));
        assert_eq!(b.2.lines().count(), a.2.lines().count() + 1);
    }
}

#[test]
fn build_checks_every_footprint_model_declaration_complete() {
    // The design uses FP; UNUSED is never instantiated, yet its model is
    // checked too (like E807). The probe sees (package root, path).
    let src = format!(
        "{}pub footprint UNUSED {{\n    model \"3d/unused.step\"\n}}\n",
        design_src(r#"model "3d/r.step""#)
    );
    let mut checked = check(&src);
    assert!(!checked.diags.has_errors());
    let seen = std::cell::RefCell::new(Vec::new());
    check_model_files(&mut checked, |root, path| {
        seen.borrow_mut().push((root.to_string(), path.to_string()));
        Err("is missing".to_string())
    });
    let mut seen = seen.into_inner();
    seen.sort();
    assert_eq!(
        seen,
        vec![
            ("board".to_string(), "3d/r.step".to_string()),
            ("board".to_string(), "3d/unused.step".to_string()),
        ]
    );
    let e817: Vec<_> = checked.diags.iter().filter(|d| d.code == "E817").collect();
    assert_eq!(e817.len(), 2);
    // And they stop the build.
    assert!(build_artifacts(&mut checked, &LockState::default()).is_none());
}

// ---------------------------------------------------------------------------
// E817 through the real CLI, on a temporary package
// ---------------------------------------------------------------------------

struct TempPkg {
    dir: PathBuf,
}

impl TempPkg {
    /// A package `name` whose one footprint carries `model_line`.
    fn new(tag: &str, model_line: &str) -> TempPkg {
        let dir = std::env::temp_dir().join(format!("cohdl-rfc035-{}-{}", tag, std::process::id()));
        let _ = std::fs::remove_dir_all(&dir);
        std::fs::create_dir_all(dir.join("src")).unwrap();
        std::fs::write(
            dir.join("cohdl.toml"),
            "[package]\nname = \"modelpkg\"\nversion = \"0.1.0\"\nlicense = \"MIT\"\n",
        )
        .unwrap();
        std::fs::write(dir.join("src/main.cohdl"), design_src(model_line)).unwrap();
        TempPkg { dir }
    }

    fn file(&self, rel: &str) {
        let p = self.dir.join(rel);
        std::fs::create_dir_all(p.parent().unwrap()).unwrap();
        std::fs::write(p, b"ISO-10303-21;\n").unwrap();
    }

    /// Run `cohdl <args> <dir>` offline: an empty COHDL_HOME (no token, no
    /// registry cache) and an unroutable registry, so nothing leaves the box.
    fn run(&self, args: &[&str]) -> (bool, String) {
        let home = self.dir.with_extension("home");
        std::fs::create_dir_all(&home).unwrap();
        let out = Command::new(env!("CARGO_BIN_EXE_cohdl"))
            .args(args)
            .arg(&self.dir)
            .env("COHDL_HOME", &home)
            .env("COHDL_REGISTRY", "http://127.0.0.1:9")
            .output()
            .unwrap();
        (
            out.status.success(),
            String::from_utf8_lossy(&out.stderr).into_owned(),
        )
    }

    fn build(&self) -> (bool, String) {
        self.run(&["build", "--no-std"])
    }

    fn publish(&self) -> (bool, String) {
        self.run(&["publish"])
    }

    fn out(&self) -> &Path {
        &self.dir
    }
}

impl Drop for TempPkg {
    fn drop(&mut self) {
        let _ = std::fs::remove_dir_all(&self.dir);
        let _ = std::fs::remove_dir_all(self.dir.with_extension("home"));
    }
}

fn assert_e817(ok: bool, stderr: &str, why: &str) {
    assert!(!ok, "expected failure:\n{stderr}");
    assert!(stderr.contains("error[E817]"), "{stderr}");
    assert!(stderr.contains(why), "expected `{why}` in:\n{stderr}");
}

#[test]
fn e817_build_missing_file() {
    let p = TempPkg::new("missing", r#"model "3d/r.step""#);
    // `check` stays a source-only verdict: existence is not its question.
    let (ok, err) = p.run(&["check", "--no-std"]);
    assert!(ok, "{err}");
    let (ok, err) = p.build();
    assert_e817(ok, &err, "does not exist in the package");
    assert!(err.contains("3d/r.step"), "{err}");
    assert!(!p.out().join("out").exists(), "nothing is written");
    assert!(!p.out().join("design.lock").exists());
}

#[test]
fn e817_build_directory_instead_of_file() {
    let p = TempPkg::new("dir", r#"model "3d/r.step""#);
    std::fs::create_dir_all(p.dir.join("3d/r.step")).unwrap();
    let (ok, err) = p.build();
    assert_e817(ok, &err, "is a directory");
}

#[cfg(unix)]
#[test]
fn e817_build_symlink_escaping_the_package() {
    let p = TempPkg::new("link", r#"model "3d/r.step""#);
    let outside = p.dir.with_extension("outside");
    std::fs::create_dir_all(&outside).unwrap();
    std::fs::write(outside.join("r.step"), b"ISO-10303-21;\n").unwrap();
    std::os::unix::fs::symlink(&outside, p.dir.join("3d")).unwrap();
    let (ok, err) = p.build();
    let _ = std::fs::remove_dir_all(&outside);
    assert_e817(ok, &err, "symlink");
}

#[test]
fn a_present_model_builds_and_leaves_every_model_free_output_unchanged() {
    let with = TempPkg::new("present", r#"model "3d/r.step" at (0mm, 0mm, 0.2mm)"#);
    with.file("3d/r.step");
    let (ok, err) = with.build();
    assert!(ok, "{err}");
    let without = TempPkg::new("absent", "");
    let (ok, err) = without.build();
    assert!(ok, "{err}");
    // The model's own outputs exist (stage 2); every output that does not
    // carry the model is byte-identical.
    assert!(with.dir.join("out/3d/modelpkg__r.step").is_file());
    assert!(!without.dir.join("out/3d").exists());
    for rel in ["out/modelpkg.net", "out/modelpkg-bom.csv", "design.lock"] {
        assert_eq!(
            std::fs::read(with.dir.join(rel)).unwrap(),
            std::fs::read(without.dir.join(rel)).unwrap(),
            "{rel}"
        );
    }
}

#[test]
fn e817_publish_missing_file() {
    let p = TempPkg::new("pub-missing", r#"model "3d/r.step""#);
    let (ok, err) = p.publish();
    assert_e817(ok, &err, "does not exist in the package");
    // Stopped before authentication: no E1201.
    assert!(!err.contains("E1201"), "{err}");
}

#[test]
fn e817_publish_absolute_path() {
    // `publish` runs no check, so the probe itself refuses to join an
    // absolute path under the package root.
    let p = TempPkg::new("pub-abs", r#"model "/etc/hostname.step""#);
    let (ok, err) = p.publish();
    assert_e817(ok, &err, "is an absolute path");
}

#[test]
fn e817_publish_escaping_path() {
    let p = TempPkg::new("pub-escape", r#"model "../sibling/r.step""#);
    let sibling = p.dir.parent().unwrap().join("sibling");
    let existed = sibling.exists();
    let (ok, err) = p.publish();
    assert!(existed || !sibling.exists());
    assert_e817(ok, &err, "leaves the package root");
}

#[test]
fn e817_publish_directory_instead_of_file() {
    let p = TempPkg::new("pub-dir", r#"model "3d/r.step""#);
    std::fs::create_dir_all(p.dir.join("3d/r.step")).unwrap();
    let (ok, err) = p.publish();
    assert_e817(ok, &err, "is a directory");
}

#[test]
fn publish_preflight_passes_a_package_whose_model_exists() {
    // The pre-flight passes, so publish proceeds to authentication — and,
    // with an empty COHDL_HOME, stops there (E1201) without any request.
    let p = TempPkg::new("pub-ok", r#"model "3d/r.step""#);
    p.file("3d/r.step");
    let (ok, err) = p.publish();
    assert!(!ok);
    assert!(!err.contains("E817"), "{err}");
    assert!(err.contains("E1201"), "{err}");
}
