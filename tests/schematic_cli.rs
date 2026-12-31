//! `cohdl check-schematic` at the binary boundary: exit codes, the text and
//! JSON reports, and that nothing is written. The design in
//! tests/fixtures/schematic/project is drawn in amp.kicad_sch, and the one in
//! stereo-project in stereo.kicad_sch, on three levels with a sheet used twice.

use serde_json::Value;
use std::path::{Path, PathBuf};
use std::process::{Command, Output};

fn fixtures() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("tests/fixtures/schematic")
}

/// Run on the fixture project; returns exit code, stdout and stderr.
fn run(schematic: &Path, flags: &[&str]) -> (i32, String, String) {
    run_project(&fixtures().join("project"), schematic, flags)
}

fn run_project(project: &Path, schematic: &Path, flags: &[&str]) -> (i32, String, String) {
    let out = cohdl(|c| {
        c.arg("check-schematic")
            .args([project, schematic])
            .arg("--no-std")
            .args(flags)
    });
    let text = |bytes: &[u8]| String::from_utf8(bytes.to_vec()).unwrap();
    (
        out.status.code().unwrap(),
        text(&out.stdout),
        text(&out.stderr),
    )
}

fn cohdl(build: impl FnOnce(&mut Command) -> &mut Command) -> Output {
    build(&mut Command::new(env!("CARGO_BIN_EXE_cohdl")))
        .output()
        .unwrap()
}

/// A scratch directory removed on drop.
struct Scratch(PathBuf);

impl Scratch {
    fn new(name: &str) -> Self {
        let dir = std::env::temp_dir().join(format!("cohdl-sch-{name}-{}", std::process::id()));
        let _ = std::fs::remove_dir_all(&dir);
        std::fs::create_dir_all(&dir).unwrap();
        Scratch(dir)
    }

    fn write(&self, name: &str, text: &str) -> PathBuf {
        let path = self.0.join(name);
        std::fs::write(&path, text).unwrap();
        path
    }

    /// A copy of the fixture project.
    fn project(&self, edit: impl Fn(String) -> String) -> PathBuf {
        let (from, to) = (fixtures().join("project"), self.0.join("project"));
        std::fs::create_dir_all(to.join("src")).unwrap();
        for file in ["cohdl.toml", "design.lock"] {
            std::fs::copy(from.join(file), to.join(file)).unwrap();
        }
        let source = std::fs::read_to_string(from.join("src/main.cohdl")).unwrap();
        std::fs::write(to.join("src/main.cohdl"), edit(source)).unwrap();
        to
    }
}

impl Drop for Scratch {
    fn drop(&mut self) {
        let _ = std::fs::remove_dir_all(&self.0);
    }
}

fn amp() -> String {
    std::fs::read_to_string(fixtures().join("amp.kicad_sch")).unwrap()
}

/// `amp.kicad_sch` with exactly one occurrence of `from` replaced.
fn edited(from: &str, to: &str) -> String {
    let text = amp();
    assert_eq!(text.matches(from).count(), 1, "{from}");
    text.replace(from, to)
}

/// Remove the top-level `(<head> …)` element that contains `needle`.
fn without(text: &str, head: &str, needle: &str) -> String {
    let open = format!("\n\t({head}\n");
    let mut from = 0;
    while let Some(i) = text[from..].find(&open).map(|i| i + from) {
        let end = i + text[i..].find("\n\t)").unwrap() + 3;
        if text[i..end].contains(needle) {
            return format!("{}{}", &text[..i], &text[end..]);
        }
        from = end;
    }
    panic!("no ({head}) with {needle}");
}

fn json(schematic: &Path, flags: &[&str]) -> (i32, Value) {
    let mut all = vec!["--json"];
    all.extend(flags);
    let (code, stdout, stderr) = run(schematic, &all);
    let value = serde_json::from_str(&stdout).unwrap_or_else(|e| panic!("{e}: {stdout}{stderr}"));
    (code, value)
}

fn kinds(report: &Value) -> Vec<&str> {
    let list = report["differences"].as_array().unwrap();
    list.iter().map(|d| d["kind"].as_str().unwrap()).collect()
}

fn pins(value: &Value) -> Vec<String> {
    let list = value.as_array().unwrap();
    list.iter()
        .map(|p| {
            format!(
                "{}.{}",
                p["ref"].as_str().unwrap(),
                p["pin"].as_str().unwrap()
            )
        })
        .collect()
}

#[test]
fn the_drawn_design_is_equivalent() {
    let (code, stdout, stderr) = run(&fixtures().join("amp.kicad_sch"), &[]);
    assert_eq!(code, 0, "{stdout}{stderr}");
    assert!(stdout.ends_with("(kicad): EQUIVALENT\n"), "{stdout}");
    assert!(!stdout.contains("warning"), "{stdout}");
}

#[test]
fn json_shape_is_pinned() {
    let project = fixtures().join("project");
    let out = cohdl(|c| {
        c.current_dir(fixtures())
            .arg("check-schematic")
            .arg(&project)
            .args(["amp.kicad_sch", "--no-std", "--json"])
    });
    let want = r#"{
  "schema_version": 1,
  "equivalent": true,
  "values_compared": true,
  "design": { "name": "Amp", "components": 5, "nets": 6, "connected_pins": 18, "no_connects": 1 },
  "schematic": { "path": "amp.kicad_sch", "format": "kicad", "components": 5, "nets": 6, "connected_pins": 18, "no_connects": 1 },
  "counts": { "missing_component": 0, "extra_component": 0, "value_mismatch": 0, "net_split": 0, "net_short": 0 },
  "differences": [],
  "warnings": []
}
"#;
    assert_eq!(String::from_utf8(out.stdout).unwrap(), want);
    assert_eq!(out.status.code(), Some(0));
}

/// KiCad's export of the drawing, and CoHDL's own netlist of the design, are
/// both equivalent to the design.
#[test]
fn netlists_are_accepted_too() {
    let (code, report) = json(&fixtures().join("amp.net"), &[]);
    assert_eq!(
        (code, &report["schematic"]["format"]),
        (0, &"kicad-net".into())
    );

    let scratch = Scratch::new("own-net");
    let project = scratch.project(|s| s);
    let out = cohdl(|c| {
        c.arg("build")
            .arg(&project)
            .args(["--no-std", "--logical-only"])
    });
    assert!(out.status.success());
    // An explicit format overrides the extension.
    let odd = scratch.write(
        "netlist.txt",
        &std::fs::read_to_string(project.join("out/amp.net")).unwrap(),
    );
    let (code, stdout, stderr) = run_project(&project, &odd, &["--format", "kicad-net"]);
    assert_eq!(code, 0, "{stdout}{stderr}");
}

#[test]
fn value_mismatch_is_an_error_unless_ignored() {
    let scratch = Scratch::new("value");
    let sch = scratch.write("a.kicad_sch", &edited("\"4k7\"", "\"47k\""));
    let (code, report) = json(&sch, &[]);
    assert_eq!((code, kinds(&report)), (1, vec!["value_mismatch"]));
    let d = &report["differences"][0];
    assert_eq!(
        (&d["ref"], &d["design_value"], &d["schematic_value"]),
        (&"R2".into(), &"4.7kohm".into(), &"47k".into())
    );
    let (code, stdout, _) = run(&sch, &["--ignore-values"]);
    assert_eq!(code, 0);
    assert!(
        stdout.contains("EQUIVALENT (values not compared)"),
        "{stdout}"
    );
}

/// A Value may be the bound part's MPN where the design's value is only a
/// device name. A quantity has no such way out.
#[test]
fn an_mpn_matches_a_device_name_but_never_a_quantity() {
    let scratch = Scratch::new("mpn");
    // J1 is a `Header5` bound to HDR-5; R1 is 10kohm bound to R-10K.
    for (from, to, accepted) in [
        ("\"Header5\"", "\"HDR-5\"", true),
        ("\"Header5\"", "\"hdr-5\"", false),
        ("\"10k\"", "\"R-10K\"", false),
    ] {
        let property = format!("(property \"Value\" {from}");
        assert!(amp().contains(&property));
        let text = amp().replace(&property, &format!("(property \"Value\" {to}"));
        let sch = scratch.write("a.kicad_sch", &text);
        let (code, report) = json(&sch, &[]);
        let want = if accepted {
            vec![]
        } else {
            vec!["value_mismatch"]
        };
        assert_eq!((code == 0, kinds(&report)), (accepted, want), "{to}");
    }
    let text = amp().replace("\"Header5\"", "\"HDR-6\"");
    let (_, stdout, _) = run(&scratch.write("a.kicad_sch", &text), &[]);
    let want = "value of J1: design `Header5` (or MPN `HDR-5`), schematic `HDR-6`\n";
    assert!(stdout.contains(want), "{stdout}");
}

/// The netlist route knows each symbol's pins from `(libparts …)`.
#[test]
fn a_netlist_reports_symbol_pins_and_dropped_markers() {
    let scratch = Scratch::new("net-pins");
    let net = std::fs::read_to_string(fixtures().join("amp.net")).unwrap();
    let warnings = |report: &Value| -> Vec<String> {
        let list = report["warnings"].as_array().unwrap();
        list.iter()
            .map(|w| w.as_str().unwrap().to_string())
            .collect()
    };

    let unmarked = net.replace("passive+no_connect", "passive");
    let (code, report) = json(&scratch.write("a.net", &unmarked), &[]);
    let want = "`nc` in the design, unconnected but not marked no-connect in the schematic: J1.5";
    assert_eq!((code, warnings(&report)), (0, vec![want.to_string()]));

    // The header drawn with its third contact numbered 6.
    let (rest, libparts) = net.split_at(net.find("(libparts").unwrap());
    let (libparts, nets) = libparts.split_at(libparts.find("(nets").unwrap());
    let header = libparts.find("(part \"Header5\")").unwrap();
    let (before, header) = libparts.split_at(header);
    let header = header.replacen("(num \"3\")", "(num \"6\")", 1);
    let sig = "(ref \"J1\")\n\t\t\t\t(pin \"3\")";
    assert_eq!(nets.matches(sig).count(), 1);
    let nets = nets.replace(sig, &sig.replace('3', "6"));
    let text = format!("{rest}{before}{header}{nets}");
    let (code, report) = json(&scratch.write("b.net", &text), &[]);
    assert_eq!((code, kinds(&report)), (1, vec!["net_split", "net_short"]));
    let absent = &report["differences"][0]["fragments"][1];
    assert_eq!(absent["status"], "absent");
    assert_eq!(pins(&absent["pins"]), ["J1.3"]);
    assert_eq!(
        warnings(&report),
        [
            "the symbol for J1 lacks pins: 3",
            "the symbol for J1 has pins the design's device lacks: 6"
        ]
    );
}

#[test]
fn missing_and_extra_components() {
    let scratch = Scratch::new("components");
    let text = without(&amp(), "symbol", "(property \"Reference\" \"C1\"");
    let sch = scratch.write("a.kicad_sch", &text);
    let (code, report) = json(&sch, &[]);
    // Reported once, not again as a hole in VCC and in GND.
    assert_eq!((code, kinds(&report)), (1, vec!["missing_component"]));
    let d = &report["differences"][0];
    assert_eq!((&d["ref"], &d["value"]), (&"C1".into(), &"100nF".into()));
    assert_eq!(d["attributes"]["MPN"], "C-100N");
    assert_eq!(d["connections"][0]["net"], "VCC");
    assert_eq!(d["connections"][1]["net"], "GND");

    let renamed = amp().replace("\"C1\"", "\"C9\"");
    let (_, report) = json(&scratch.write("b.kicad_sch", &renamed), &[]);
    assert_eq!(kinds(&report), ["missing_component", "extra_component"]);
}

#[test]
fn a_removed_wire_is_a_split_and_a_shared_label_is_a_short() {
    let scratch = Scratch::new("nets");
    // The wire from amplifier 1's output to the feedback corner.
    let sch = scratch.write("a.kicad_sch", &without(&amp(), "wire", "(xy 109.22 76.2)"));
    let (code, stdout, _) = run(&sch, &[]);
    assert_eq!(code, 1);
    assert!(
        stdout.contains("split: design net `STAGE` is not one net in the schematic"),
        "{stdout}"
    );
    let (_, report) = json(&sch, &[]);
    assert_eq!(kinds(&report), ["net_split"]);
    assert_eq!(pins(&report["differences"][0]["missing_pins"]), ["U1.1"]);

    let shorted = amp().replace("(label \"OUT\"", "(label \"SIG\"");
    let sch = scratch.write("b.kicad_sch", &shorted);
    let (code, report) = json(&sch, &[]);
    assert_eq!((code, kinds(&report)), (1, vec!["net_short"]));
    let d = &report["differences"][0];
    assert_eq!(d["schematic_net"], "SIG");
    assert_eq!(d["fragments"].as_array().unwrap().len(), 2);
}

/// The comparison is symmetric: editing the design instead shows up too.
#[test]
fn an_edited_design_is_caught() {
    let scratch = Scratch::new("design");
    let project = scratch.project(|s| {
        let s = s.replace("amp.INN1, r1.A, r2.A", "amp.INN1, r1.A, r2.A, input.SPARE");
        s.replace("    nc: input.SPARE\n", "")
    });
    let (code, stdout, _) = run_project(&project, &fixtures().join("amp.kicad_sch"), &[]);
    assert_eq!(code, 1);
    assert!(
        stdout.contains("missing from schematic net") && stdout.contains("J1.5"),
        "{stdout}"
    );
    assert!(
        stdout.contains("unconnected in the schematic: J1.5"),
        "{stdout}"
    );
}

#[test]
fn a_dropped_marker_only_warns() {
    let scratch = Scratch::new("marker");
    let sch = scratch.write("a.kicad_sch", &without(&amp(), "no_connect", "at"));
    let (code, report) = json(&sch, &[]);
    assert_eq!(code, 0);
    let warnings = report["warnings"].as_array().unwrap();
    assert_eq!(warnings.len(), 1);
    assert!(warnings[0].as_str().unwrap().contains("J1.5"));
}

/// J1.5 is open on both sides and the design does not say `nc`. A marker there
/// is worth a warning; a pin whose electrical type is `no_connect` is not.
#[test]
fn only_a_real_marker_warns_on_an_open_pad() {
    let scratch = Scratch::new("open-pad");
    let open = scratch.project(|s| {
        s.replace("required SPARE", "optional SPARE")
            .replace("    nc: input.SPARE\n", "")
    });
    let warnings = |project: &Path, text: &str| {
        let sch = scratch.write("a.kicad_sch", text);
        let (code, stdout, stderr) = run_project(project, &sch, &["--json"]);
        assert_eq!(code, 0, "{stdout}{stderr}");
        let report: Value = serde_json::from_str(&stdout).unwrap();
        (
            report["schematic"]["no_connects"].as_u64().unwrap(),
            report["warnings"].clone(),
        )
    };
    let marked =
        serde_json::json!(["marked no-connect in the schematic but not `nc` in the design: J1.5"]);
    let none = serde_json::json!([]);
    assert_eq!(warnings(&open, &amp()), (1, marked.clone()));

    // The same pad with electrical type `no_connect` in the symbol.
    let text = amp();
    let number = text.rfind("(number \"5\"").unwrap();
    let pin = text[..number].rfind("(pin passive").unwrap();
    let typed = format!(
        "{}(pin no_connect{}",
        &text[..pin],
        &text[pin + "(pin passive".len()..]
    );
    assert_eq!(warnings(&open, &typed), (1, marked));
    let typed = without(&typed, "no_connect", "at");
    assert_eq!(warnings(&open, &typed), (0, none.clone()));
    // `nc` in the design needs no marker on such a pin either.
    let nc = fixtures().join("project");
    assert_eq!(warnings(&nc, &typed), (0, none));
}

/// One extra marker on J1.2, which is wired into GND: only that pin is named
/// and counted, and the verdict does not change.
#[test]
fn a_marker_on_a_connected_pin_names_only_that_pin() {
    let scratch = Scratch::new("marked-gnd");
    let marker = "(no_connect (at 43.18 78.74) (uuid \"00000000-0000-4000-8000-0000000000ff\"))";
    let sch = edited("(paper \"A3\")", &format!("(paper \"A3\") {marker}"));
    let (code, report) = json(&scratch.write("a.kicad_sch", &sch), &[]);
    assert_eq!((code, &report["equivalent"]), (0, &true.into()));
    assert_eq!(report["schematic"]["no_connects"], 2);
    assert_eq!(
        report["warnings"],
        serde_json::json!(["connected in the schematic but also marked no-connect there: J1.2"])
    );
}

/// A symbol nudged off its wires says where the wires came loose.
#[test]
fn a_moved_symbol_leaves_located_wire_ends() {
    let scratch = Scratch::new("nudged");
    let sch = scratch.write(
        "a.kicad_sch",
        &edited("(at 38.1 76.2 180)", "(at 39.37 76.2 180)"),
    );
    let (code, stdout, _) = run(&sch, &[]);
    assert_eq!(code, 1);
    for y in ["73.66", "76.2", "78.74", "81.28"] {
        let hint = format!("warning: a wire end at (43.18, {y}) touches nothing");
        assert!(stdout.contains(&hint), "{stdout}");
    }
}

#[test]
fn nothing_is_written_and_unlocked_designators_are_flagged() {
    let scratch = Scratch::new("readonly");
    let project = scratch.project(|s| s);
    std::fs::remove_file(project.join("design.lock")).unwrap();
    let (code, stdout, _) = run_project(&project, &fixtures().join("amp.kicad_sch"), &[]);
    assert_eq!(code, 0, "{stdout}");
    assert!(stdout.contains("5 of 5 designators are not in design.lock"));
    let mut names: Vec<_> = std::fs::read_dir(&project)
        .unwrap()
        .map(|e| e.unwrap().file_name().into_string().unwrap())
        .collect();
    names.sort();
    assert_eq!(names, ["cohdl.toml", "src"]);
}

/// With real dependencies: `check` records first-resolution rows in
/// cohdl.lock, `check-schematic` does not, and it still verifies the lock.
#[test]
fn cohdl_lock_is_verified_but_never_written() {
    let scratch = Scratch::new("lock");
    let project = scratch.project(|s| s);
    let root = Path::new(env!("CARGO_MANIFEST_DIR"));
    let std = std::fs::read_to_string(root.join("lib/std/cohdl.toml")).unwrap();
    let version = std.lines().find(|l| l.starts_with("version")).unwrap();
    let pin = version.replace("version", "std");
    let manifest = std::fs::read_to_string(project.join("cohdl.toml")).unwrap();
    let manifest = format!("{manifest}\n[dependencies]\n{pin}\n");
    std::fs::write(project.join("cohdl.toml"), manifest).unwrap();
    let lock = project.join("cohdl.lock");
    let run = |command: &str, rest: &[&Path]| {
        let out = cohdl(|c| {
            c.current_dir(root)
                .env_remove("COHDL_STD")
                .env("COHDL_HOME", scratch.0.join("home"))
                .arg(command)
                .arg(&project)
                .args(rest)
        });
        let stderr = String::from_utf8(out.stderr).unwrap();
        (out.status.code().unwrap(), stderr)
    };
    let sch = fixtures().join("amp.kicad_sch");

    let (code, stderr) = run("check-schematic", &[&sch]);
    assert_eq!(code, 0, "{stderr}");
    assert!(!lock.exists());

    let (code, stderr) = run("check", &[]);
    assert_eq!(code, 0, "{stderr}");
    let good = std::fs::read_to_string(&lock).unwrap();

    // Rows that `check` would drop as stale stay as they are.
    let row = good.find("[[package]]").map_or("", |i| &good[i..]);
    assert!(row.contains("std"), "{good}");
    let stale = format!("{good}\n{}", row.replace("\"std\"", "\"gone\""));
    std::fs::write(&lock, &stale).unwrap();
    let (code, stderr) = run("check-schematic", &[&sch]);
    assert_eq!(code, 0, "{stderr}");
    assert_eq!(std::fs::read_to_string(&lock).unwrap(), stale);

    let hash = good.find("sha256:").unwrap() + "sha256:".len();
    let digit = if &good[hash..=hash] == "0" { "1" } else { "0" };
    let wrong = format!("{}{digit}{}", &good[..hash], &good[hash + 1..]);
    std::fs::write(&lock, &wrong).unwrap();
    let (code, stderr) = run("check-schematic", &[&sch]);
    assert_eq!(code, 1);
    assert!(stderr.contains("E1103"), "{stderr}");
    assert_eq!(std::fs::read_to_string(&lock).unwrap(), wrong);
}

#[test]
fn a_design_that_does_not_build_is_exit_1_without_a_report() {
    let scratch = Scratch::new("broken");
    let project = scratch.project(|s| s.replace("net OUT: amp.OUT2", "net OUT: amp.NOPE"));
    let sch = fixtures().join("amp.kicad_sch");
    let (code, stdout, stderr) = run_project(&project, &sch, &[]);
    assert_eq!((code, stdout.as_str()), (1, ""));
    assert!(stderr.contains("was not compared"), "{stderr}");
    let (code, stdout, _) = run_project(&project, &sch, &["--json"]);
    let report: Value = serde_json::from_str(&stdout).unwrap();
    assert_eq!(code, 1);
    assert_eq!(report["verdict"], "fail");
    assert!(report.get("equivalent").is_none());
}

#[test]
fn usage_and_read_errors_are_exit_2() {
    let scratch = Scratch::new("usage");
    let sheet = edited("(paper \"A3\")", "(paper \"A3\") (sheet (at 0 0))");
    let sheet = scratch.write("sheet.kicad_sch", &sheet);
    let bus = edited(
        "(paper \"A3\")",
        "(paper \"A3\") (bus (pts (xy 0 0) (xy 1 0)))",
    );
    let bus = scratch.write("bus.kicad_sch", &bus);
    let cut = scratch.write("cut.kicad_sch", &amp()[..500]);
    let broken = amp().replace("(label \"OUT\"", "(label \"O\nUT\"");
    let broken = scratch.write("broken.kicad_sch", &broken);
    let net = "(export (version \"E\") (components (comp (ref \"R1\") (value \"a\nb\"))) (nets))";
    let net = scratch.write("broken.net", net);
    let unknown = scratch.write("a.schdoc", "");
    let amp = fixtures().join("amp.kicad_sch");
    for (path, flags, what) in [
        (&amp, &["--format", "altium"][..], "available formats"),
        (&amp, &["--format", "kicad-net"], "not a KiCad netlist"),
        (&unknown, &[], "pass --format"),
        (&sheet, &[], "names no file"),
        (&bus, &[], "buses are not supported"),
        (&cut, &[], "malformed S-expression"),
        (&broken, &[], "line break inside a quoted string"),
        (&net, &[], "line break inside a quoted string"),
        (&scratch.0.join("none.kicad_sch"), &[], "cannot read"),
        (
            &amp,
            &["--emit", "easyeda"],
            "not valid with `check-schematic`",
        ),
    ] {
        let (code, stdout, stderr) = run(path, flags);
        assert_eq!((code, stdout.as_str()), (2, ""), "{what}: {stderr}");
        assert!(stderr.contains(what), "{what}: {stderr}");
    }
    let out = cohdl(|c| c.args(["check-schematic", "only-one"]));
    assert_eq!(out.status.code(), Some(2));
    let out = cohdl(|c| c.args(["check", ".", "--ignore-values"]));
    assert_eq!(out.status.code(), Some(2));
    let help = cohdl(|c| c.arg("check-schematic").arg("--help"));
    let help = String::from_utf8(help.stderr).unwrap();
    assert!(help.contains("--ignore-values") && help.contains("--format FORMAT"));
}

// ---- several sheets -------------------------------------------------------

const TOP: &str = "stereo.kicad_sch";
const CHANNEL: &str = "stereo/channel.kicad_sch";
const FILTER: &str = "stereo/parts/filter.kicad_sch";

fn run_stereo(top: &Path, flags: &[&str]) -> (i32, String, String) {
    run_project(&fixtures().join("stereo-project"), top, flags)
}

/// A copy of the stereo drawing with one file changed; returns the top file.
fn stereo(scratch: &Scratch, file: &str, edit: impl Fn(String) -> String) -> PathBuf {
    std::fs::create_dir_all(scratch.0.join("stereo/parts")).unwrap();
    for name in [TOP, CHANNEL, FILTER] {
        let text = std::fs::read_to_string(fixtures().join(name)).unwrap();
        let text = if name == file { edit(text) } else { text };
        scratch.write(name, &text);
    }
    scratch.0.join(TOP)
}

#[test]
fn a_hierarchical_drawing_is_read_directly() {
    let (code, stdout, stderr) = run_stereo(&fixtures().join(TOP), &[]);
    assert_eq!((code, stderr.as_str()), (0, ""), "{stdout}");
    assert!(stdout.contains("schematic: 14 components, 11 nets joining 40 pins"));
    assert!(stdout.contains("EQUIVALENT") && !stdout.contains("warning"));
    // The same counts as from KiCad's own netlist, and the same markers.
    let report = |file: &str| -> Value {
        let (code, stdout, _) = run_stereo(&fixtures().join(file), &["--json"]);
        assert_eq!(code, 0);
        serde_json::from_str(&stdout).unwrap()
    };
    let (direct, net) = (report(TOP), report("stereo.net"));
    assert_eq!(direct["warnings"], serde_json::json!([]));
    for key in ["components", "nets", "connected_pins", "no_connects"] {
        assert_eq!(direct["schematic"][key], net["schematic"][key], "{key}");
    }
    // Child files are found beside the file that uses them, not in the
    // current directory, and a bare file name works too.
    let out = cohdl(|c| {
        c.current_dir(fixtures())
            .args(["check-schematic", "stereo-project", TOP, "--no-std"])
    });
    assert_eq!(out.status.code(), Some(0));
}

/// Rails with two global names tied on one sheet, by a label or a second power
/// symbol, that meet one of the names behind a sheet pin. One `Sheetfile` has a
/// backslash, as Windows projects do.
#[test]
fn tied_global_names_are_one_net_across_sheets() {
    let project = fixtures().join("globals-project");
    for file in ["globals.kicad_sch", "globals.net"] {
        let (code, stdout, stderr) = run_project(&project, &fixtures().join(file), &[]);
        assert_eq!((code, stderr.as_str()), (0, ""), "{file}: {stdout}");
        assert!(stdout.contains("schematic: 16 components, 3 nets joining 16 pins"));
        assert!(!stdout.contains("warning"), "{file}: {stdout}");
    }
}

#[test]
fn swapped_sheet_pins_are_caught() {
    let scratch = Scratch::new("swap");
    let top = stereo(&scratch, TOP, |text| {
        // Only the first sheet symbol, the left channel.
        text.replacen("(pin \"IN\"", "(pin \"X\"", 1)
            .replacen("(pin \"OUT\"", "(pin \"IN\"", 1)
            .replacen("(pin \"X\"", "(pin \"OUT\"", 1)
    });
    let (code, stdout, _) = run_stereo(&top, &[]);
    assert_eq!(code, 1, "{stdout}");
    assert!(stdout.contains("NOT EQUIVALENT"), "{stdout}");
    assert!(
        stdout.contains("J1.3") && stdout.contains("J2.1"),
        "{stdout}"
    );
    assert!(!stdout.contains("J1.4"), "only the left channel: {stdout}");
}

/// One wire of a file used twice is missing from both channels.
#[test]
fn a_removed_wire_in_a_child_is_located_in_each_use() {
    let scratch = Scratch::new("child-wire");
    let top = stereo(&scratch, CHANNEL, |text| {
        without(&text, "wire", "(xy 152.4 76.2) (xy 152.4 106.68)")
    });
    let (code, stdout, _) = run_stereo(&top, &["--json"]);
    assert_eq!(code, 1);
    let report: Value = serde_json::from_str(&stdout).unwrap();
    assert_eq!(kinds(&report), ["net_split", "net_split"]);
    let warnings: Vec<&str> = report["warnings"]
        .as_array()
        .unwrap()
        .iter()
        .map(|w| w.as_str().unwrap())
        .collect();
    for sheet in ["/left/", "/right/"] {
        let start = format!("sheet `{sheet}` (channel.kicad_sch): a wire end at (152.4, 106.68)");
        assert!(
            warnings.iter().any(|w| w.starts_with(&start)),
            "{warnings:?}"
        );
    }
}

#[test]
fn a_broken_hierarchy_is_exit_2() {
    type Edit = fn(String) -> String;
    let cases: [(&str, &str, Edit, &str); 6] = [
        (
            "missing",
            CHANNEL,
            |t| t.replace("parts/filter.kicad_sch", "parts/none.kicad_sch"),
            "none.kicad_sch`: No such file",
        ),
        (
            "directory",
            CHANNEL,
            |t| t.replace("parts/filter.kicad_sch", "parts"),
            "not a regular file",
        ),
        (
            "cycle",
            CHANNEL,
            |t| t.replace("parts/filter.kicad_sch", "parts/../../stereo.kicad_sch"),
            "a sheet cannot contain itself",
        ),
        (
            "bus",
            FILTER,
            |t| {
                t.replace(
                    "(paper \"A4\")",
                    "(paper \"A4\") (bus (pts (xy 0 0) (xy 1 0)))",
                )
            },
            "in sheet `/left/filter/` (filter.kicad_sch): line 6: buses are not supported",
        ),
        (
            "instance",
            FILTER,
            |t| t.replace("/5e7a1c02-", "/00000000-"),
            "in sheet `/right/filter/` (filter.kicad_sch)",
        ),
        (
            "cut",
            FILTER,
            |t| t[..500].to_string(),
            "malformed S-expression",
        ),
    ];
    for (name, file, edit, what) in cases {
        let scratch = Scratch::new(&format!("broken-{name}"));
        let top = stereo(&scratch, file, edit);
        for flags in [&[][..], &["--json"]] {
            let (code, stdout, stderr) = run_stereo(&top, flags);
            assert_eq!((code, stdout.as_str()), (2, ""), "{name}: {stderr}");
            assert!(stderr.contains(what), "{name}: {stderr}");
        }
    }
}
