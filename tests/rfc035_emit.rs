//! RFC-035 stage 2: emission. One derivation (`emit::models`), three
//! renderings — the `.kicad_mod` clause, the `.kicad_pcb` clause and the
//! `-models.json` row — plus the byte-identical copy under `out/3d/` and its
//! sweep. A design with no model changes no byte anywhere.

use cohdl::emit::models;
use cohdl::lock::LockState;
use cohdl::pipeline::{build_artifacts, check_files_in, check_files_in_with_deps, Checked};
use std::collections::BTreeMap;
use std::path::{Path, PathBuf};
use std::process::Command;

const PAD: &str =
    "pub pad P { shape: rect, size: (0.6mm, 0.7mm), layer: top_copper, plating: smd }\n";

/// Two footprints: `ZBODY` with offset + rotate, `ABODY` with a bare model —
/// declared Z first so source order and sorted order differ. Both placed,
/// `ABODY`'s instance on the back.
fn design(z_model: &str, a_model: &str) -> String {
    format!(
        "{PAD}pub footprint ZBODY {{\n    pad 1: P at (-0.5mm, 0mm)\n    pad 2: P at (0.5mm, 0mm)\n    {z_model}\n}}\n\
         pub footprint ABODY {{\n    pad 1: P at (-0.5mm, 0mm)\n    pad 2: P at (0.5mm, 0mm)\n    {a_model}\n}}\n\
         pub device D2 {{ pins {{ A: 1 [passive], B: 2 [passive] }} }}\n\
         pub part Z: D2 {{ primary {{ mfr: \"m\", mpn: \"z\", footprint: ZBODY }} }}\n\
         pub part A: D2 {{ primary {{ mfr: \"m\", mpn: \"a\", footprint: ABODY }} }}\n\
         design B {{\n    inst z1: Z\n    inst a1: A\n    net N: z1.A, a1.A\n    net M: z1.B, a1.B\n\
         \x20   layout {{\n        place z1 at (10mm, 10mm)\n        place a1 at (20mm, 10mm) rotate 90 side bottom\n    }}\n}}\n"
    )
}

const Z_MODEL: &str = r#"model "3d/SOT-23.step" at (0mm, -0.10mm, 0.55mm) rotate (0, 0, 180)"#;
const A_MODEL: &str = r#"model "models/R0402.wrl""#;

fn built(src: &str) -> Checked {
    let files = vec![("main.cohdl".to_string(), src.to_string())];
    let mut checked = check_files_in("board", &files, None).expect("selection");
    assert!(
        !checked.diags.has_errors(),
        "{}",
        checked.diags.render(&checked.sm)
    );
    build_artifacts(&mut checked, &LockState::default()).expect("builds");
    checked
}

fn kicad_mods(c: &Checked) -> BTreeMap<String, String> {
    cohdl::emit::kicad_mod::emit_kicad_mods(&c.world, c.ir.as_ref().unwrap())
        .unwrap()
        .into_iter()
        .map(|(fq, _, text)| (fq, text))
        .collect()
}

fn kicad_pcb(c: &Checked) -> String {
    cohdl::emit::kicad_pcb::emit_kicad_pcb(&c.world, c.ir.as_ref().unwrap(), "board").unwrap()
}

/// The `(model …)` clause of one rendered file, trimmed of its indentation.
fn clauses(text: &str) -> Vec<String> {
    text.lines()
        .filter(|l| l.trim_start().starts_with("(model "))
        .map(|l| l.trim().to_string())
        .collect()
}

/// The board's clause for the footprint embedded as `board-<name>`.
fn pcb_clause(pcb: &str, base: &str) -> Option<String> {
    let start = pcb.find(&format!("\t(footprint \"{base}\""))?;
    let end = start + pcb[start..].find("\n\t)\n")?;
    clauses(&pcb[start..end]).into_iter().next()
}

// The source says `at (0mm, -0.10mm, 0.55mm)` in the footprint's frame (+y
// down); KiCad's model frame is +y up, so its clause carries y = +0.1.
const Z_CLAUSE: &str = "(model \"${KIPRJMOD}/3d/board__SOT-23.step\" (offset (xyz 0 0.1 0.55)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 180)))";
const A_CLAUSE: &str = "(model \"${KIPRJMOD}/3d/board__R0402.wrl\" (offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))";

// ---------------------------------------------------------------------------
// (a) `.kicad_mod`
// ---------------------------------------------------------------------------

#[test]
fn kicad_mod_clause_with_offset_and_rotate_is_exact() {
    let mods = kicad_mods(&built(&design(Z_MODEL, A_MODEL)));
    let z = &mods["board::ZBODY"];
    assert_eq!(clauses(z), vec![Z_CLAUSE.to_string()]);
    // Last child of the footprint, after every pad — where pcbnew puts it.
    assert!(z.ends_with(&format!("  {Z_CLAUSE}\n)\n")), "{z}");
}

#[test]
fn kicad_mod_clause_without_a_transform_still_carries_all_zero_lists() {
    let mods = kicad_mods(&built(&design(Z_MODEL, A_MODEL)));
    assert_eq!(clauses(&mods["board::ABODY"]), vec![A_CLAUSE.to_string()]);
}

#[test]
fn numbers_are_shortest_exact_decimals_and_never_negative_zero() {
    let src = design(
        r#"model "3d/x.step" at (1.500mm, -0mm, 0.000001mm) rotate (90, 0, 359)"#,
        "",
    );
    let mods = kicad_mods(&built(&src));
    assert_eq!(
        clauses(&mods["board::ZBODY"]),
        vec!["(model \"${KIPRJMOD}/3d/board__x.step\" (offset (xyz 1.5 0 0.000001)) (scale (xyz 1 1 1)) (rotate (xyz 90 0 359)))".to_string()]
    );
}

/// RFC-035 §1: `at` is in the footprint's own frame, the frame pads use
/// (+y down). KiCad places a model in its 3D frame, whose +y is the board's
/// -y, so the emitter converts: the clause's y offset is the land offset's
/// negation, x and z unchanged, rotation unchanged. Pinned in both
/// directions so a sign flip on either side fails here, not in a render.
#[test]
fn kicad_clause_offset_y_is_the_negation_of_the_land_offset() {
    for (src_y, kicad_y) in [("2mm", "-2"), ("-3.675mm", "3.675"), ("0mm", "0")] {
        let src = design(
            &format!(r#"model "3d/x.step" at (1.25mm, {src_y}, 0.5mm) rotate (0, 0, 90)"#),
            "",
        );
        let mods = kicad_mods(&built(&src));
        assert_eq!(
            clause_list(&clauses(&mods["board::ZBODY"])[0], "offset"),
            vec!["1.25".to_string(), kicad_y.to_string(), "0.5".to_string()],
            "land y {src_y}"
        );
        assert_eq!(
            clause_list(&clauses(&mods["board::ZBODY"])[0], "rotate"),
            vec!["0".to_string(), "0".to_string(), "90".to_string()]
        );
    }
}

// ---------------------------------------------------------------------------
// (b) `.kicad_pcb` — byte-identical to the `.kicad_mod` clause
// ---------------------------------------------------------------------------

#[test]
fn kicad_pcb_clause_is_byte_identical_to_the_kicad_mod_clause() {
    let c = built(&design(Z_MODEL, A_MODEL));
    let mods = kicad_mods(&c);
    let pcb = kicad_pcb(&c);
    for (fq, base) in [
        ("board::ZBODY", "board-ZBODY"),
        // ABODY is placed on the back: the clause is still the same bytes.
        ("board::ABODY", "board-ABODY"),
    ] {
        let from_mod = clauses(&mods[fq]);
        assert_eq!(from_mod.len(), 1);
        assert_eq!(pcb_clause(&pcb, base).as_ref(), Some(&from_mod[0]), "{fq}");
    }
    // And it sits after `(embedded_fonts no)`, as pcbnew writes it.
    assert!(pcb.contains(&format!("\t\t(embedded_fonts no)\n\t\t{Z_CLAUSE}\n\t)\n")));
}

#[test]
fn a_footprint_without_a_model_gets_no_clause_on_the_board() {
    let c = built(&design(Z_MODEL, ""));
    let pcb = kicad_pcb(&c);
    assert!(pcb_clause(&pcb, "board-ZBODY").is_some());
    assert_eq!(pcb_clause(&pcb, "board-ABODY"), None);
    assert_eq!(clauses(&pcb).len(), 1);
}

// ---------------------------------------------------------------------------
// (c)/(d) the copies and the manifest
// ---------------------------------------------------------------------------

struct Tmp(PathBuf);
impl Tmp {
    fn new(tag: &str) -> Tmp {
        let d = std::env::temp_dir().join(format!("cohdl-rfc035e-{}-{}", tag, std::process::id()));
        let _ = std::fs::remove_dir_all(&d);
        std::fs::create_dir_all(&d).unwrap();
        Tmp(d)
    }
    fn put(&self, rel: &str, bytes: &[u8]) {
        let p = self.0.join(rel);
        std::fs::create_dir_all(p.parent().unwrap()).unwrap();
        std::fs::write(p, bytes).unwrap();
    }
}
impl Drop for Tmp {
    fn drop(&mut self) {
        let _ = std::fs::remove_dir_all(&self.0);
    }
}

fn dirs(pairs: &[(&str, &Path)]) -> BTreeMap<String, PathBuf> {
    pairs
        .iter()
        .map(|(k, v)| (k.to_string(), v.to_path_buf()))
        .collect()
}

/// The bracketed numbers after `"key": ` in a manifest.
fn json_list(json: &str, key: &str, nth: usize) -> Vec<String> {
    let mut rest = json;
    for _ in 0..=nth {
        let at = rest.find(&format!("\"{key}\": [")).expect(key);
        rest = &rest[at + key.len() + 5..];
    }
    rest[..rest.find(']').unwrap()]
        .split(", ")
        .map(str::to_string)
        .collect()
}

/// The `(xyz …)` numbers of `offset` / `rotate` in a clause.
fn clause_list(clause: &str, key: &str) -> Vec<String> {
    let at = clause.find(&format!("({key} (xyz ")).unwrap() + key.len() + 7;
    clause[at..at + clause[at..].find(')').unwrap()]
        .split(' ')
        .map(str::to_string)
        .collect()
}

#[test]
fn manifest_shape_order_hash_and_numbers() {
    let t = Tmp::new("manifest");
    t.put("3d/SOT-23.step", b"abc");
    t.put("models/R0402.wrl", b"");
    let c = built(&design(Z_MODEL, A_MODEL));
    let files =
        models::collect(&c.world, c.ir.as_ref().unwrap(), &dirs(&[("board", &t.0)])).unwrap();
    let json = models::manifest_json(&files);
    assert_eq!(
        json,
        "{\n  \"schema_version\": 1,\n  \"models\": [\n    {\n      \"footprint\": \"board::ABODY\",\n      \"file\": \"3d/board__R0402.wrl\",\n      \"sha256\": \"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855\",\n      \"offset_mm\": [0, 0, 0],\n      \"rotate_deg\": [0, 0, 0]\n    },\n    {\n      \"footprint\": \"board::ZBODY\",\n      \"file\": \"3d/board__SOT-23.step\",\n      \"sha256\": \"ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad\",\n      \"offset_mm\": [0, -0.1, 0.55],\n      \"rotate_deg\": [0, 0, 180]\n    }\n  ]\n}\n"
    );
    // The two hashes above are the published SHA-256 test vectors for ""
    // and "abc" — independent of this crate's own hash implementation.
    // Numbers: the manifest carries the footprint's frame (the source's own
    // `at`), the KiCad clause the same offset with y negated; rotation is the
    // same in both.
    let mods = kicad_mods(&c);
    for (row, fq) in ["board::ABODY", "board::ZBODY"].into_iter().enumerate() {
        let clause = &clauses(&mods[fq])[0];
        let (land, kicad) = (
            json_list(&json, "offset_mm", row),
            clause_list(clause, "offset"),
        );
        assert_eq!((&land[0], &land[2]), (&kicad[0], &kicad[2]));
        let y = |v: &str| v.parse::<f64>().unwrap();
        assert_eq!(
            y(&kicad[1]),
            -y(&land[1]),
            "{fq}: KiCad y must be the land y negated"
        );
        assert_eq!(
            json_list(&json, "rotate_deg", row),
            clause_list(clause, "rotate")
        );
        assert!(clause.contains(&format!(
            "${{KIPRJMOD}}/{}",
            files.iter().find(|f| f.r.footprint == fq).unwrap().r.file
        )));
    }
}

#[test]
fn two_packages_vendoring_the_same_basename_get_distinct_scoped_paths() {
    let a = Tmp::new("pkg-board");
    let b = Tmp::new("pkg-other");
    a.put("3d/body.step", b"board's body");
    b.put("3d/body.step", b"other's body");
    let files = vec![
        (
            "other/fp.cohdl".to_string(),
            format!("{PAD}pub footprint FP {{\n    pad 1: P at (-0.5mm, 0mm)\n    pad 2: P at (0.5mm, 0mm)\n    model \"3d/body.step\"\n}}\n"),
        ),
        (
            "main.cohdl".to_string(),
            "pub pad Q { shape: rect, size: (0.6mm, 0.7mm), layer: top_copper, plating: smd }\n\
             pub footprint FP {\n    pad 1: Q at (-0.5mm, 0mm)\n    pad 2: Q at (0.5mm, 0mm)\n    model \"3d/body.step\"\n}\n\
             pub device D2 { pins { A: 1 [passive], B: 2 [passive] } }\n\
             pub part MINE: D2 { primary { mfr: \"m\", mpn: \"mine\", footprint: FP } }\n\
             pub part THEIRS: D2 { primary { mfr: \"m\", mpn: \"theirs\", footprint: other::FP } }\n\
             design B {\n    inst x: MINE\n    inst y: THEIRS\n    net N: x.A, y.A\n    net M: x.B, y.B\n}\n"
                .to_string(),
        ),
    ];
    let mut c = check_files_in_with_deps("board", &["other".to_string()], &files, None).unwrap();
    assert!(!c.diags.has_errors(), "{}", c.diags.render(&c.sm));
    build_artifacts(&mut c, &LockState::default()).unwrap();
    let got = models::collect(
        &c.world,
        c.ir.as_ref().unwrap(),
        &dirs(&[("board", &a.0), ("other", &b.0)]),
    )
    .unwrap();
    let paths: Vec<(&str, &[u8])> = got
        .iter()
        .map(|f| (f.r.file.as_str(), f.bytes.as_slice()))
        .collect();
    assert_eq!(
        paths,
        vec![
            ("3d/board__body.step", b"board's body".as_slice()),
            ("3d/other__body.step", b"other's body".as_slice()),
        ]
    );
}

#[test]
fn two_sources_deriving_one_output_path_are_refused() {
    let t = Tmp::new("collide");
    t.put("a/body.step", b"one");
    t.put("b/body.step", b"two");
    let c = built(&design(r#"model "a/body.step""#, r#"model "b/body.step""#));
    let err =
        models::collect(&c.world, c.ir.as_ref().unwrap(), &dirs(&[("board", &t.0)])).unwrap_err();
    assert!(err.contains("3d/board__body.step"), "{err}");
    // One source reached from two footprints is one file, not a collision.
    let c = built(&design(r#"model "a/body.step""#, r#"model "a/body.step""#));
    let got = models::collect(&c.world, c.ir.as_ref().unwrap(), &dirs(&[("board", &t.0)])).unwrap();
    assert_eq!(got.len(), 2);
    assert_eq!(models::unique_files(&got).len(), 1);
}

// ---------------------------------------------------------------------------
// Through the real CLI
// ---------------------------------------------------------------------------

struct Pkg(Tmp);
impl Pkg {
    fn new(tag: &str, src: &str) -> Pkg {
        let t = Tmp::new(tag);
        t.put(
            "cohdl.toml",
            b"[package]\nname = \"board\"\nversion = \"0.1.0\"\nlicense = \"MIT\"\n",
        );
        t.put("src/main.cohdl", src.as_bytes());
        Pkg(t)
    }
    fn dir(&self) -> &Path {
        &self.0 .0
    }
    fn build(&self, extra: &[&str]) -> (bool, String, String) {
        let out = Command::new(env!("CARGO_BIN_EXE_cohdl"))
            .arg("build")
            .arg(self.dir())
            .arg("--no-std")
            .args(extra)
            .output()
            .unwrap();
        (
            out.status.success(),
            String::from_utf8_lossy(&out.stdout).into_owned(),
            String::from_utf8_lossy(&out.stderr).into_owned(),
        )
    }
    fn read(&self, rel: &str) -> Vec<u8> {
        std::fs::read(self.dir().join(rel)).unwrap_or_else(|e| panic!("{rel}: {e}"))
    }
}

/// A STEP-ish body with every byte value, so a text-mode copy would show.
fn binary_body() -> Vec<u8> {
    let mut v = b"ISO-10303-21;\r\n".to_vec();
    v.extend(0u8..=255);
    v
}

#[test]
fn build_copies_models_byte_identically_and_reports_the_manifest() {
    let p = Pkg::new("cli-copy", &design(Z_MODEL, A_MODEL));
    p.0.put("3d/SOT-23.step", &binary_body());
    p.0.put("models/R0402.wrl", b"#VRML V2.0 utf8\n");
    let (ok, stdout, err) = p.build(&["--emit", "kicad_pcb", "--json"]);
    assert!(ok, "{err}\n{stdout}");
    assert_eq!(p.read("out/3d/board__SOT-23.step"), binary_body());
    assert_eq!(p.read("out/3d/board__R0402.wrl"), b"#VRML V2.0 utf8\n");
    let manifest = String::from_utf8(p.read("out/board-models.json")).unwrap();
    assert!(manifest.contains("\"file\": \"3d/board__SOT-23.step\""));
    assert!(stdout.contains("\"models\": "), "{stdout}");
    // The board and the library name the files the build actually wrote.
    let pcb = String::from_utf8(p.read("out/board.kicad_pcb")).unwrap();
    for f in ["3d/board__SOT-23.step", "3d/board__R0402.wrl"] {
        assert!(pcb.contains(&format!("${{KIPRJMOD}}/{f}")));
        assert!(p.dir().join("out").join(f).is_file());
    }
}

#[test]
fn a_design_without_models_emits_no_3d_output() {
    let p = Pkg::new("cli-none", &design("", ""));
    let (ok, stdout, err) = p.build(&["--emit", "kicad_pcb", "--json"]);
    assert!(ok, "{err}");
    assert!(!p.dir().join("out/3d").exists());
    assert!(!p.dir().join("out/board-models.json").exists());
    assert!(!stdout.contains("\"models\""), "{stdout}");
    for rel in [
        "out/board.kicad_pcb",
        "out/footprints/board-ZBODY.kicad_mod",
        "out/footprints/board-ABODY.kicad_mod",
    ] {
        assert!(
            !String::from_utf8(p.read(rel)).unwrap().contains("(model "),
            "{rel}"
        );
    }
}

#[test]
fn a_model_removed_from_source_is_swept_from_out_3d() {
    let p = Pkg::new("cli-sweep", &design(Z_MODEL, A_MODEL));
    p.0.put("3d/SOT-23.step", b"z");
    p.0.put("models/R0402.wrl", b"a");
    assert!(p.build(&[]).0);
    assert!(p.dir().join("out/3d/board__SOT-23.step").is_file());
    p.0.put("src/main.cohdl", design("", A_MODEL).as_bytes());
    let (ok, _, err) = p.build(&[]);
    assert!(ok, "{err}");
    assert!(err.contains("removed stale"), "{err}");
    assert!(!p.dir().join("out/3d/board__SOT-23.step").exists());
    assert!(p.dir().join("out/3d/board__R0402.wrl").is_file());
    let manifest = String::from_utf8(p.read("out/board-models.json")).unwrap();
    assert!(!manifest.contains("SOT-23"), "{manifest}");
    // The last model goes: the copy and the manifest are both swept.
    p.0.put("src/main.cohdl", design("", "").as_bytes());
    assert!(p.build(&[]).0);
    assert!(!p.dir().join("out/3d/board__R0402.wrl").exists());
    assert!(!p.dir().join("out/board-models.json").exists());
}

#[test]
fn logical_only_writes_no_copies_and_no_manifest() {
    // Models are physical artifacts, like the CPL and `.kicad_mod`.
    let p = Pkg::new("cli-logical", &design(Z_MODEL, A_MODEL));
    p.0.put("3d/SOT-23.step", b"z");
    p.0.put("models/R0402.wrl", b"a");
    assert!(p.build(&[]).0);
    assert!(p.dir().join("out/board-models.json").is_file());
    let (ok, stdout, err) = p.build(&["--logical-only", "--json"]);
    assert!(ok, "{err}");
    assert!(!stdout.contains("\"models\""), "{stdout}");
    assert!(!p.dir().join("out/board-models.json").exists());
    assert!(!p.dir().join("out/3d/board__SOT-23.step").exists());
    assert!(!p.dir().join("out/board-cpl.csv").exists());
}

#[test]
fn the_build_is_reproducible() {
    let p = Pkg::new("cli-repro", &design(Z_MODEL, A_MODEL));
    p.0.put("3d/SOT-23.step", &binary_body());
    p.0.put("models/R0402.wrl", b"a");
    assert!(p.build(&["--emit", "kicad_pcb"]).0);
    let first: Vec<Vec<u8>> = [
        "out/board-models.json",
        "out/board.kicad_pcb",
        "out/.cohdl-manifest",
    ]
    .iter()
    .map(|r| p.read(r))
    .collect();
    assert!(p.build(&["--emit", "kicad_pcb"]).0);
    let second: Vec<Vec<u8>> = [
        "out/board-models.json",
        "out/board.kicad_pcb",
        "out/.cohdl-manifest",
    ]
    .iter()
    .map(|r| p.read(r))
    .collect();
    assert_eq!(first, second);
}
