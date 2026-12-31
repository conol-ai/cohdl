//! The native `.kicad_sch` reader against KiCad's own netlister.
//!
//! Checked-in `.net` files hold what `kicad-cli sch export netlist` 10.0.9
//! produced for each fixture, so CI verifies the reader without KiCad. Tests
//! that run `kicad-cli` themselves skip when it is not installed.

use cohdl::schematic::{kicad_net, kicad_sch, PinRef, SchematicNetlist};
use std::collections::BTreeSet;
use std::fmt::Write as _;
use std::path::{Path, PathBuf};
use std::process::Command;

fn fixtures() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("tests/fixtures/schematic")
}

fn have_kicad() -> bool {
    let found = Command::new("kicad-cli").arg("version").output().is_ok();
    if !found {
        eprintln!("skipped: kicad-cli is not installed");
    }
    found
}

fn export(sch: &Path, net: &Path) -> String {
    let out = Command::new("kicad-cli")
        .args(["sch", "export", "netlist", "--format", "kicadsexpr", "-o"])
        .args([net, sch])
        .output()
        .unwrap();
    std::fs::read_to_string(net).unwrap_or_else(|e| {
        panic!(
            "kicad-cli on {}: {e}\n{}{}",
            sch.display(),
            String::from_utf8_lossy(&out.stdout),
            String::from_utf8_lossy(&out.stderr)
        )
    })
}

type Partition = BTreeSet<BTreeSet<PinRef>>;

fn partition(m: &SchematicNetlist) -> Partition {
    let connections = m.nets.iter().filter(|n| n.is_connection());
    connections.map(|n| n.pins.clone()).collect()
}

/// Same components, values and pin partition.
fn assert_agrees(what: &str, ours: &SchematicNetlist, kicad: &SchematicNetlist) {
    let parts = |m: &SchematicNetlist| -> Vec<(String, String)> {
        m.components
            .iter()
            .map(|(r, c)| (r.0.clone(), c.value.clone()))
            .collect()
    };
    assert_eq!(parts(ours), parts(kicad), "{what}: components");
    let (a, b) = (partition(ours), partition(kicad));
    let show = |only: Vec<&BTreeSet<PinRef>>| -> String {
        only.iter()
            .map(|n| format!("\n    {}", cohdl::schematic::join_pins(*n)))
            .collect()
    };
    assert!(
        a == b,
        "{what}: nets only in our reading:{}\n  only in KiCad's:{}",
        show(a.difference(&b).collect()),
        show(b.difference(&a).collect())
    );
    // KiCad's list also covers units that are not placed.
    for (refdes, component) in &ours.components {
        let listed = &kicad.components[refdes].pins;
        assert!(
            component.pins.is_subset(listed) && !component.pins.is_empty(),
            "{what}: pins of {}: {:?} here, {listed:?} in KiCad's libparts",
            refdes.0,
            component.pins
        );
    }
    // KiCad exports a marker only for a pin that is unconnected and unnamed.
    // Our model also keeps contradictory markers, so that it can warn.
    let missed: Vec<&PinRef> = kicad.no_connects.difference(&ours.no_connects).collect();
    assert!(
        missed.is_empty(),
        "{what}: markers only KiCad reports: {}",
        cohdl::schematic::join_pins(missed)
    );
    let missed: Vec<&PinRef> = kicad
        .unconnectable
        .difference(&ours.unconnectable)
        .collect();
    assert!(
        missed.is_empty(),
        "{what}: `no_connect` pin types only KiCad reports: {}",
        cohdl::schematic::join_pins(missed)
    );
}

// ---- generated sheets -----------------------------------------------------

const ROOT: &str = "11111111-1111-4111-8111-111111111111";

const LIBRARY: &str = r##"(lib_symbols
  (symbol "T:P" (exclude_from_sim no) (in_bom yes) (on_board yes)
    (property "Reference" "TP" (at 0 0 0)) (property "Value" "P" (at 0 0 0))
    (symbol "P_1_1" (pin passive line (at 0 0 0) (length 0) (name "p") (number "1"))))
  (symbol "T:A" (exclude_from_sim no) (in_bom yes) (on_board yes)
    (property "Reference" "U" (at 0 0 0)) (property "Value" "A" (at 0 0 0))
    (symbol "A_1_1"
      (pin passive line (at 2.54 5.08 0) (length 0) (name "a") (number "1"))
      (pin passive line (at -5.08 -2.54 0) (length 0) (name "b") (number "2"))
      (pin no_connect line (at 5.08 0 0) (length 0) (name "c") (number "3"))))
  (symbol "T:V" (power) (exclude_from_sim no) (in_bom yes) (on_board yes)
    (property "Reference" "#PWR" (at 0 0 0)) (property "Value" "V" (at 0 0 0))
    (symbol "V_1_1" (pin power_in line (at 0 0 0) (length 0) (name "x") (number "1")))))
"##;

#[derive(Default)]
struct Sheet {
    body: String,
    items: u32,
}

impl Sheet {
    fn uuid(&mut self) -> String {
        self.items += 1;
        format!("(uuid \"00000000-0000-4000-8000-{:012}\")", self.items)
    }

    fn symbol(&mut self, lib: &str, refdes: &str, value: &str, at: &str, mirror: &str) {
        let uuid = self.uuid();
        let _ = writeln!(
            self.body,
            "(symbol (lib_id \"T:{lib}\") (at {at}) {mirror} (unit 1) {uuid} \
             (property \"Reference\" \"{refdes}\" (at 0 0 0)) (property \"Value\" \"{value}\" (at 0 0 0)) \
             (instances (project \"p\" (path \"/{ROOT}\" (reference \"{refdes}\") (unit 1)))))"
        );
    }

    fn wire(&mut self, a: &str, b: &str) {
        let uuid = self.uuid();
        let _ = writeln!(self.body, "(wire (pts (xy {a}) (xy {b})) {uuid})");
    }

    fn mark(&mut self, kind: &str, at: &str) {
        let uuid = self.uuid();
        let _ = writeln!(self.body, "({kind} (at {at}) {uuid})");
    }

    fn label(&mut self, kind: &str, name: &str, at: &str) {
        let uuid = self.uuid();
        let _ = writeln!(self.body, "({kind} \"{name}\" (at {at} 0) {uuid})");
    }

    fn text(&self) -> String {
        format!(
            "(kicad_sch (version 20260306) (generator \"t\") (generator_version \"10.0\") \
             (uuid \"{ROOT}\") (paper \"A0\")\n{LIBRARY}{}(sheet_instances (path \"/\" (page \"1\"))))\n",
            self.body
        )
    }
}

/// xorshift64: a fixed sequence, so a failure is reproducible.
struct Random(u64);

impl Random {
    fn below(&mut self, n: u64) -> u64 {
        self.0 ^= self.0 << 13;
        self.0 ^= self.0 >> 7;
        self.0 ^= self.0 << 17;
        (self.0 >> 20) % n
    }
}

/// Hundreds of independent little drawings on one sheet, each on its own 4 × 4
/// grid with its own net names: dense enough that wires overlap, cross and end
/// on each other, and markers, labels and pins pile up on single points.
fn random_sheet(seed: u64, cells: u64) -> String {
    let mut random = Random(seed);
    let mut sheet = Sheet::default();
    for cell in 0..cells {
        let (left, top) = (20 + 14 * (cell % 40), 20 + 14 * (cell / 40));
        let point = |random: &mut Random| {
            let grid = |base: u64, step: u64| (base + step) as f64 * 2.54;
            let (x, y) = (random.below(4), random.below(4));
            format!("{:.2} {:.2}", grid(left, x), grid(top, y))
        };
        for _ in 0..1 + random.below(6) {
            let (a, b) = (point(&mut random), point(&mut random));
            if a != b {
                sheet.wire(&a, &b);
            }
        }
        for n in 0..2 + random.below(5) {
            let at = point(&mut random);
            sheet.symbol(
                "P",
                &format!("P{}", cell * 10 + n + 1),
                "P",
                &format!("{at} 0"),
                "",
            );
        }
        if random.below(3) == 0 {
            let at = point(&mut random);
            let turn = 90 * random.below(4);
            let mirror = ["", "(mirror x)", "(mirror y)"][random.below(3) as usize];
            sheet.symbol(
                "A",
                &format!("U{}", cell + 1),
                "A",
                &format!("{at} {turn}"),
                mirror,
            );
        }
        for _ in 0..random.below(3) {
            let at = point(&mut random);
            sheet.mark("junction", &at);
        }
        if random.below(4) == 0 {
            let at = point(&mut random);
            sheet.mark("no_connect", &at);
        }
        for _ in 0..random.below(4) {
            let at = point(&mut random);
            let name = format!("N{cell}_{}", random.below(2));
            match random.below(4) {
                0 => sheet.label("label", &name, &at),
                1 => sheet.label("global_label", &name, &at),
                2 => sheet.label("hierarchical_label", &name, &at),
                _ => {
                    let refdes = format!("#PWR{}", sheet.items);
                    sheet.symbol("V", &refdes, &name, &format!("{at} 0"), "");
                }
            }
        }
    }
    sheet.text()
}

/// Every `<name>.kicad_sch` fixture with its recorded `<name>.net`.
fn recorded() -> Vec<(PathBuf, String)> {
    let mut found: Vec<(PathBuf, String)> = std::fs::read_dir(fixtures())
        .unwrap()
        .map(|e| e.unwrap().path())
        .filter(|p| p.extension().is_some_and(|e| e == "kicad_sch"))
        .map(|p| {
            let net = std::fs::read_to_string(p.with_extension("net")).unwrap();
            (p, net)
        })
        .collect();
    found.sort();
    assert!(found.len() >= 3, "fixtures are missing");
    found
}

#[test]
fn fixtures_match_their_recorded_kicad_netlists() {
    for (sch, net) in recorded() {
        let text = std::fs::read_to_string(&sch).unwrap();
        assert_agrees(
            &sch.display().to_string(),
            &kicad_sch::parse(&text).unwrap(),
            &kicad_net::parse(&net).unwrap(),
        );
    }
}

#[test]
fn recorded_netlists_match_the_installed_kicad() {
    if !have_kicad() {
        return;
    }
    let dir = std::env::temp_dir().join(format!("cohdl-sch-recorded-{}", std::process::id()));
    std::fs::create_dir_all(&dir).unwrap();
    for (sch, net) in recorded() {
        let live = export(&sch, &dir.join("live.net"));
        assert_agrees(
            &sch.display().to_string(),
            &kicad_net::parse(&live).unwrap(),
            &kicad_net::parse(&net).unwrap(),
        );
    }
    std::fs::remove_dir_all(&dir).unwrap();
}

/// KiCad refuses a line feed inside any quoted string and accepts every other
/// control character there. The reader must draw the same line.
#[test]
fn strings_kicad_cannot_open_are_refused() {
    let mut sheet = Sheet::default();
    sheet.symbol("P", "P1", "VALUE", "50.8 50.8 0", "");
    sheet.label("label", "LABEL", "50.8 50.8");
    let uuid = sheet.uuid();
    let _ = writeln!(sheet.body, "(text \"NOTE\" (at 90 90 0) {uuid})");
    let text = sheet.text();
    let dir = std::env::temp_dir().join(format!("cohdl-sch-strings-{}", std::process::id()));
    std::fs::create_dir_all(&dir).unwrap();
    let kicad = have_kicad();
    for (n, (inside, opens)) in [
        ("\n", false),
        ("\r\n", false),
        ("\\\n", false),
        ("\\n", true),
        ("\t", true),
        ("\r", true),
        ("\u{1}", true),
    ]
    .into_iter()
    .enumerate()
    {
        for place in ["VALUE", "LABEL", "NOTE"] {
            let quoted = format!("\"{place}\"");
            assert_eq!(text.matches(&quoted).count(), 1);
            let text = text.replace(&quoted, &format!("\"a{inside}b\""));
            let what = format!("{inside:?} in {place}");
            assert_eq!(kicad_sch::parse(&text).is_ok(), opens, "{what}: ours");
            if kicad {
                let sch = dir.join(format!("{place}{n}.kicad_sch"));
                let net = dir.join(format!("{place}{n}.net"));
                std::fs::write(&sch, &text).unwrap();
                Command::new("kicad-cli")
                    .args(["sch", "export", "netlist", "-o"])
                    .args([&net, &sch])
                    .output()
                    .unwrap();
                assert_eq!(net.exists(), opens, "{what}: KiCad");
            }
        }
    }
    std::fs::remove_dir_all(&dir).unwrap();
}

#[test]
fn random_drawings_agree_with_kicad() {
    if !have_kicad() {
        return;
    }
    let dir = std::env::temp_dir().join(format!("cohdl-sch-random-{}", std::process::id()));
    std::fs::create_dir_all(&dir).unwrap();
    std::thread::scope(|scope| {
        for seed in 1..=4u64 {
            let dir = &dir;
            scope.spawn(move || {
                let text = random_sheet(seed.wrapping_mul(0x9E37_79B9_7F4A_7C15), 400);
                let sch = dir.join(format!("r{seed}.kicad_sch"));
                std::fs::write(&sch, &text).unwrap();
                let net = export(&sch, &dir.join(format!("r{seed}.net")));
                assert_agrees(
                    &format!("seed {seed}"),
                    &kicad_sch::parse(&text).unwrap(),
                    &kicad_net::parse(&net).unwrap(),
                );
            });
        }
    });
    std::fs::remove_dir_all(&dir).unwrap();
}
