//! `cohdl inventory` at the binary boundary (docs/inventory.md): every
//! component and physical pin is listed, the connectivity is the one `build`
//! and `check-schematic` see, and nothing is written.

use cohdl::schematic::{format_by_id, SchematicNetlist};
use serde_json::Value;
use std::collections::{BTreeMap, BTreeSet};
use std::path::{Path, PathBuf};
use std::process::Command;

fn root() -> &'static Path {
    Path::new(env!("CARGO_MANIFEST_DIR"))
}

/// A scratch directory with a project in it, removed on drop.
struct Scratch(PathBuf);

impl Drop for Scratch {
    fn drop(&mut self) {
        let _ = std::fs::remove_dir_all(&self.0);
    }
}

impl Scratch {
    fn new(name: &str, from: &str) -> Self {
        let dir = std::env::temp_dir().join(format!("cohdl-inv-{name}-{}", std::process::id()));
        let _ = std::fs::remove_dir_all(&dir);
        copy(&root().join(from), &dir.join("project"));
        Scratch(dir)
    }

    fn amp(name: &str, edit: impl Fn(String) -> String) -> Self {
        let scratch = Scratch::new(name, "tests/fixtures/schematic/project");
        let main = scratch.project().join("src/main.cohdl");
        let source = std::fs::read_to_string(&main).unwrap();
        std::fs::write(&main, edit(source)).unwrap();
        scratch
    }

    fn project(&self) -> PathBuf {
        self.0.join("project")
    }

    /// Exit code, stdout and stderr of `cohdl COMMAND <project> FLAGS`.
    fn run(&self, command: &str, flags: &[&str]) -> (i32, String, String) {
        let out = Command::new(env!("CARGO_BIN_EXE_cohdl"))
            .current_dir(root())
            .env_remove("COHDL_STD")
            .env("COHDL_HOME", self.0.join("home"))
            .arg(command)
            .arg(self.project())
            .args(flags)
            .output()
            .unwrap();
        (
            out.status.code().unwrap(),
            String::from_utf8(out.stdout).unwrap(),
            String::from_utf8(out.stderr).unwrap(),
        )
    }

    fn inventory(&self, flags: &[&str]) -> Value {
        let (code, stdout, stderr) = self.run("inventory", flags);
        assert_eq!(code, 0, "{stderr}");
        serde_json::from_str(&stdout).unwrap()
    }
}

fn copy(from: &Path, to: &Path) {
    std::fs::create_dir_all(to).unwrap();
    for entry in std::fs::read_dir(from).unwrap() {
        let entry = entry.unwrap();
        let target = to.join(entry.file_name());
        if entry.file_type().unwrap().is_dir() {
            copy(&entry.path(), &target);
        } else {
            std::fs::copy(entry.path(), target).unwrap();
        }
    }
}

/// Every file under `dir` with its bytes.
fn snapshot(dir: &Path) -> BTreeMap<PathBuf, Vec<u8>> {
    let mut files = BTreeMap::new();
    for entry in std::fs::read_dir(dir).unwrap() {
        let path = entry.unwrap().path();
        if path.is_dir() {
            files.insert(path.clone(), Vec::new());
            files.extend(snapshot(&path));
        } else {
            files.insert(path.clone(), std::fs::read(&path).unwrap());
        }
    }
    files
}

fn text(value: &Value) -> String {
    value.as_str().unwrap().to_string()
}

fn component<'a>(inventory: &'a Value, refdes: &str) -> &'a Value {
    let list = inventory["components"].as_array().unwrap();
    list.iter().find(|c| c["ref"] == refdes).unwrap()
}

/// `number name net nc` for each pin.
fn pins(component: &Value) -> Vec<String> {
    let list = component["pins"].as_array().unwrap();
    list.iter()
        .map(|p| {
            format!(
                "{} {} {} {}",
                text(&p["number"]),
                text(&p["name"]),
                p["net"].as_str().unwrap_or("-"),
                p["nc"]
            )
        })
        .collect()
}

type Nets = BTreeMap<String, BTreeSet<String>>;

/// The inventory's nets, once from `nets` and once from the pins' `net`.
fn nets(inventory: &Value) -> (Nets, Nets) {
    let (mut listed, mut from_pins) = (Nets::new(), Nets::new());
    for net in inventory["nets"].as_array().unwrap() {
        let pins = net["pins"].as_array().unwrap().iter();
        let pins = pins.map(|p| format!("{}.{}", text(&p["ref"]), text(&p["pin"])));
        assert!(listed.insert(text(&net["name"]), pins.collect()).is_none());
    }
    for c in inventory["components"].as_array().unwrap() {
        for pin in c["pins"].as_array().unwrap() {
            if let Some(net) = pin["net"].as_str() {
                let at = format!("{}.{}", text(&c["ref"]), text(&pin["number"]));
                assert!(from_pins.entry(net.to_string()).or_default().insert(at));
            }
        }
    }
    (listed, from_pins)
}

/// Build the project and hold the inventory against `out/<name>.net`.
fn assert_matches_build(scratch: &Scratch, name: &str, flags: &[&str]) -> Value {
    let mut build = vec!["--logical-only"];
    build.extend(flags);
    let (code, _, stderr) = scratch.run("build", &build);
    assert_eq!(code, 0, "{stderr}");
    let inventory = scratch.inventory(flags);
    let path = scratch.project().join(format!("out/{name}.net"));
    let reader = format_by_id("kicad-net").unwrap().unwrap();
    let built: SchematicNetlist = reader.read(&path).unwrap();

    let of_build: Vec<(String, String)> = built
        .components
        .iter()
        .map(|(r, c)| (r.0.clone(), c.value.clone()))
        .collect();
    let listed = inventory["components"].as_array().unwrap().iter();
    let listed: Vec<_> = listed
        .map(|c| (text(&c["ref"]), text(&c["value"])))
        .collect();
    assert_eq!(listed, of_build);

    let of_build: Nets = built
        .nets
        .iter()
        .map(|n| {
            let pins = n.pins.iter().map(|p| p.to_string()).collect();
            (n.name.clone(), pins)
        })
        .collect();
    let (listed, from_pins) = nets(&inventory);
    assert_eq!(listed, of_build);
    assert_eq!(from_pins, of_build);

    for c in inventory["components"].as_array().unwrap() {
        let marked: Vec<&Value> = c["pins"]
            .as_array()
            .unwrap()
            .iter()
            .filter(|p| p["nc"] == true)
            .inspect(|p| assert!(p["net"].is_null()))
            .map(|p| &p["number"])
            .collect();
        assert_eq!(
            c["nc"].as_array().unwrap().iter().collect::<Vec<_>>(),
            marked
        );
    }
    inventory
}

#[test]
fn json_shape_is_pinned() {
    let scratch = Scratch::amp("shape", |s| s);
    let (code, stdout, stderr) = scratch.run("inventory", &["--no-std"]);
    assert_eq!((code, stderr.as_str()), (0, ""));
    let head = r#"{
  "schema_version": 1,
  "design": "Amp",
  "unlocked_designators": [],
  "components": [
    {
      "ref": "C1",
"#;
    assert!(stdout.starts_with(head), "{stdout}");
    let header = r#"
    {
      "ref": "J1",
      "path": "Amp::input",
      "value": "Header5",
      "device": "amp::Header5",
      "device_name": "Header5",
      "variant": null,
      "part": "amp::HDR5",
      "mpn": "HDR-5",
      "mfr": "Example",
      "footprint": "amp::Land",
      "nc": ["5"],
      "pins": [
        { "number": "1", "name": "VCC", "role": "passive", "net": "VCC", "nc": false },
        { "number": "2", "name": "GND", "role": "passive", "net": "GND", "nc": false },
        { "number": "3", "name": "SIG", "role": "passive", "net": "SIG", "nc": false },
        { "number": "4", "name": "GND", "role": "passive", "net": "GND", "nc": false },
        { "number": "5", "name": "SPARE", "role": "passive", "net": null, "nc": true }
      ]
    },
"#;
    assert!(stdout.contains(header), "{stdout}");
    let tail = r#"    { "name": "VCC", "pins": [{ "ref": "C1", "pin": "1" }, { "ref": "J1", "pin": "1" }, { "ref": "U1", "pin": "8" }] }
  ]
}
"#;
    assert!(stdout.ends_with(tail), "{stdout}");
    assert_eq!(scratch.run("inventory", &["--no-std"]).1, stdout);
}

#[test]
fn it_agrees_with_the_build_and_with_check_schematic() {
    let scratch = Scratch::amp("amp", |s| s);
    let inventory = assert_matches_build(&scratch, "amp", &["--no-std"]);
    let sch = root().join("tests/fixtures/schematic/amp.kicad_sch");
    let flags = [sch.to_str().unwrap(), "--no-std", "--json"];
    let (code, stdout, _) = scratch.run("check-schematic", &flags);
    assert_eq!(code, 0);
    let design = &serde_json::from_str::<Value>(&stdout).unwrap()["design"];
    let count = |key: &str| inventory[key].as_array().unwrap().len();
    assert_eq!(design["components"], count("components"));
    assert_eq!(design["nets"], count("nets"));
    assert_eq!(design["no_connects"], 1);
    assert_eq!(component(&inventory, "J1")["nc"], serde_json::json!(["5"]));
}

/// A real board with library parts, package variants and many `nc` pins.
#[test]
fn a_library_board_agrees_with_its_build() {
    let scratch = Scratch::new("pico2", "examples/rpi-pico2");
    let manifest = std::fs::read_to_string(scratch.project().join("cohdl.toml")).unwrap();
    let name = manifest.lines().find(|l| l.starts_with("name")).unwrap();
    let inventory = assert_matches_build(&scratch, name.split('"').nth(1).unwrap(), &[]);
    let open = |pin: &Value| pin["net"].is_null();
    let all = inventory["components"].as_array().unwrap().iter();
    let all: Vec<&Value> = all.flat_map(|c| c["pins"].as_array().unwrap()).collect();
    assert!(all.iter().any(|p| open(p) && p["nc"] == true));
}

/// Three ways to be open: `nc`, undeclared, and alone on a net. The pins are
/// the selected variant's, in natural order.
#[test]
fn open_pins_and_variants_are_listed_in_full() {
    let scratch = Scratch::amp("open", |s| {
        let s = s.replace(
            "design Amp {",
            r#"pub device Chip2 {
    variants { SMALL, BIG }
    pins[SMALL] {
        required IO: 1 [passive]
    }
    pins[BIG] {
        optional IO: 10 [bidirectional]
        optional TEST: 9, 2 [input]
        optional NOSE: 1 [output]
        optional LONE: EP [passive]
    }
}
impl Chip for Chip2 {}
pub part Chip2Big: Chip2[BIG] {
    primary { mpn: "CHIP2-B", footprint: Land }
}

design Amp {
    inst extra: Chip2Big
    net LONELY: extra.LONE"#,
        );
        s.replace("nc: input.SPARE", "nc: input.SPARE, extra.TEST")
    });
    let inventory = assert_matches_build(&scratch, "amp", &["--no-std"]);
    let u2 = component(&inventory, "U2");
    assert_eq!(
        pins(u2),
        [
            "1 NOSE - false",
            "2 TEST - true",
            "9 TEST - true",
            "10 IO - false",
            "EP LONE LONELY false"
        ]
    );
    assert_eq!(u2["nc"], serde_json::json!(["2", "9"]));
    assert_eq!((&u2["variant"], &u2["mfr"]), (&"BIG".into(), &Value::Null));
    assert_eq!(u2["pins"][3]["role"], "bidirectional");
}

#[test]
fn nothing_is_written() {
    // No lock files yet, and a real dependency to resolve.
    let scratch = Scratch::amp("readonly", |s| s);
    let project = scratch.project();
    std::fs::remove_file(project.join("design.lock")).unwrap();
    let std = std::fs::read_to_string(root().join("lib/std/cohdl.toml")).unwrap();
    let version = std.lines().find(|l| l.starts_with("version")).unwrap();
    let mut manifest = std::fs::read_to_string(project.join("cohdl.toml")).unwrap();
    manifest += &format!("\n[dependencies]\n{}\n", version.replace("version", "std"));
    std::fs::write(project.join("cohdl.toml"), manifest).unwrap();

    let before = snapshot(&scratch.0);
    let (code, stdout, stderr) = scratch.run("inventory", &[]);
    assert_eq!(code, 0, "{stderr}");
    assert!(stderr.contains("5 of 5 designators are not in design.lock"));
    let inventory: Value = serde_json::from_str(&stdout).unwrap();
    let unlocked = serde_json::json!(["U1", "C1", "J1", "R1", "R2"]);
    assert_eq!(inventory["unlocked_designators"], unlocked);
    assert_eq!(snapshot(&scratch.0), before);

    // The same inventory after a build has written locks and artifacts.
    assert_eq!(scratch.run("build", &["--logical-only"]).0, 0);
    let before = snapshot(&scratch.0);
    assert!(before.contains_key(&project.join("cohdl.lock")));
    let built = scratch.inventory(&[]);
    assert_eq!(built["components"], inventory["components"]);
    assert_eq!(built["unlocked_designators"], serde_json::json!([]));
    assert_eq!(snapshot(&scratch.0), before);
}

#[test]
fn failures_print_no_json() {
    let broken = Scratch::amp("broken", |s| s.replace("amp.OUT2", "amp.NOPE"));
    let (code, stdout, stderr) = broken.run("inventory", &["--no-std"]);
    assert_eq!((code, stdout.as_str()), (1, ""));
    assert!(stderr.contains("no inventory was printed"), "{stderr}");

    let empty = Scratch::amp("empty", |_| "pub footprint Land {}\n".to_string());
    std::fs::write(
        empty.project().join("cohdl.toml"),
        "[package]\nname = \"amp\"\n",
    )
    .unwrap();
    let (code, stdout, stderr) = empty.run("inventory", &["--no-std"]);
    assert_eq!((code, stdout.as_str()), (2, ""), "{stderr}");
    assert!(stderr.contains("nothing to list"), "{stderr}");

    for flags in [&["--json"][..], &["--check"], &["--emit", "easyeda"]] {
        let (code, stdout, stderr) = empty.run("inventory", flags);
        assert_eq!((code, stdout.as_str()), (2, ""));
        assert!(stderr.contains("not valid with `inventory`"), "{stderr}");
    }
}
