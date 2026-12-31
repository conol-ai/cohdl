//! The native `.kicad_sch` reader against KiCad's own netlister.
//!
//! Checked-in `.net` files hold what `kicad-cli sch export netlist` 10.0.9
//! produced for each fixture, so CI verifies the reader without KiCad. Tests
//! that run `kicad-cli` themselves skip when it is not installed.

use cohdl::schematic::{kicad_net, kicad_sch, PinRef, SchematicFormat, SchematicNetlist};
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

struct Sheet {
    body: String,
    items: u32,
    /// The file's own uuid, and the instance paths it is used at.
    file: String,
    paths: Vec<String>,
    /// Wires drawn, and the names of hierarchical labels.
    wires: Vec<[(f64, f64); 2]>,
    ports: BTreeSet<String>,
}

impl Default for Sheet {
    fn default() -> Self {
        Sheet::at(ROOT, vec![format!("/{ROOT}")])
    }
}

/// The reference of the `n`-th use of a symbol: `P12`, `PB12`, `PC12`, …
fn numbered(refdes: &str, n: usize) -> String {
    let digits = refdes.find(|c: char| c.is_ascii_digit()).unwrap();
    let letter = ["", "B", "C", "D", "E", "F", "G", "H"][n];
    format!("{}{letter}{}", &refdes[..digits], &refdes[digits..])
}

fn coordinates(at: &str) -> (f64, f64) {
    let (x, y) = at.split_once(' ').unwrap();
    (x.parse().unwrap(), y.parse().unwrap())
}

impl Sheet {
    /// Wires through or ending at a point.
    fn wires_at(&self, at: &str) -> usize {
        let p = coordinates(at);
        let on = |[a, b]: &&[(f64, f64); 2]| {
            let cross = (b.0 - a.0) * (p.1 - a.1) - (b.1 - a.1) * (p.0 - a.0);
            let within = |v: f64, a: f64, b: f64| v > a.min(b) - 0.01 && v < a.max(b) + 0.01;
            cross.abs() < 0.01 && within(p.0, a.0, b.0) && within(p.1, a.1, b.1)
        };
        self.wires.iter().filter(on).count()
    }

    fn at(file: &str, paths: Vec<String>) -> Self {
        Sheet {
            body: String::new(),
            items: 0,
            file: file.to_string(),
            paths,
            wires: Vec::new(),
            ports: BTreeSet::new(),
        }
    }

    fn uuid(&mut self) -> String {
        self.items += 1;
        format!("(uuid \"{}-{:012}\")", &self.file[..23], self.items)
    }

    fn symbol(&mut self, lib: &str, refdes: &str, value: &str, at: &str, mirror: &str) {
        let uuid = self.uuid();
        let mut instances = String::new();
        for (n, path) in self.paths.iter().enumerate() {
            let refdes = numbered(refdes, n);
            let _ = write!(
                instances,
                "(path \"{path}\" (reference \"{refdes}\") (unit 1))"
            );
        }
        let _ = writeln!(
            self.body,
            "(symbol (lib_id \"T:{lib}\") (at {at}) {mirror} (unit 1) {uuid} \
             (property \"Reference\" \"{refdes}\" (at 0 0 0)) (property \"Value\" \"{value}\" (at 0 0 0)) \
             (instances (project \"p\" {instances})))"
        );
    }

    fn wire(&mut self, a: &str, b: &str) {
        let uuid = self.uuid();
        self.wires.push([a, b].map(coordinates));
        let _ = writeln!(self.body, "(wire (pts (xy {a}) (xy {b})) {uuid})");
    }

    fn mark(&mut self, kind: &str, at: &str) {
        let uuid = self.uuid();
        let _ = writeln!(self.body, "({kind} (at {at}) {uuid})");
    }

    fn label(&mut self, kind: &str, name: &str, at: &str) {
        let uuid = self.uuid();
        if kind == "hierarchical_label" {
            self.ports.insert(name.to_string());
        }
        let _ = writeln!(self.body, "({kind} \"{name}\" (at {at} 0) {uuid})");
    }

    fn text(&self) -> String {
        format!(
            "(kicad_sch (version 20260306) (generator \"t\") (generator_version \"10.0\") \
             (uuid \"{}\") (paper \"A0\")\n{LIBRARY}{}(sheet_instances (path \"/\" (page \"1\"))))\n",
            self.file, self.body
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

/// The names a little drawing takes its labels from.
#[derive(Clone, Copy)]
enum Names {
    /// Two of its own, for every kind of label.
    Own,
    /// Those of a row, shared by all pages, and some of the row on this page.
    /// The top sheet ties a row's two global names, because the reader refuses
    /// names that meet only through a sheet pin.
    Row(&'static str, u64),
}

/// One little drawing on a 4 × 4 grid with its own net names, dense enough that
/// wires overlap, cross and end on each other, and markers, labels and pins
/// pile up on single points.
fn random_cell(
    random: &mut Random,
    sheet: &mut Sheet,
    cell: u64,
    names: Names,
    (left, top): (u64, u64),
) {
    let point = |random: &mut Random| {
        let grid = |base: u64, step: u64| (base + step) as f64 * 2.54;
        let (x, y) = (random.below(4), random.below(4));
        format!("{:.2} {:.2}", grid(left, x), grid(top, y))
    };
    for _ in 0..1 + random.below(6) {
        let (a, b) = (point(random), point(random));
        if a != b {
            sheet.wire(&a, &b);
        }
    }
    for n in 0..2 + random.below(5) {
        let at = point(random);
        sheet.symbol(
            "P",
            &format!("P{}", cell * 10 + n + 1),
            "P",
            &format!("{at} 0"),
            "",
        );
    }
    if random.below(3) == 0 {
        let at = point(random);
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
        let at = point(random);
        sheet.mark("junction", &at);
    }
    if random.below(4) == 0 {
        let at = point(random);
        sheet.mark("no_connect", &at);
    }
    for _ in 0..random.below(4) {
        let at = point(random);
        let (second, kind) = (random.below(2), random.below(4));
        let name = match (names, kind) {
            (Names::Own, _) => format!("N{cell}_{second}"),
            // A hierarchical label's name stays on its own page, because the
            // sheet pin of that name could clash with another net out there.
            (Names::Row(page, row), 2) => format!("{page}{row}_{second}"),
            (Names::Row(page, row), 0) if second == 0 => format!("{page}{row}_0"),
            (Names::Row(_, row), 0) => format!("N{row}_{}", random.below(2)),
            (Names::Row(_, row), _) => format!("N{row}_{second}"),
        };
        match kind {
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

/// Hundreds of independent little drawings on one sheet.
fn random_sheet(seed: u64, cells: u64) -> String {
    let mut random = Random(seed);
    let mut sheet = Sheet::default();
    for cell in 0..cells {
        let (left, top) = (20 + 14 * (cell % 40), 20 + 14 * (cell / 40));
        random_cell(&mut random, &mut sheet, cell, Names::Own, (left, top));
    }
    sheet.text()
}

const CELLS: u64 = 40;

fn inner_page(file: &str) -> &'static str {
    match file.contains("leaf") {
        true => "L",
        false => "M",
    }
}

/// A sheet symbol whose left and right edges run through a column of little
/// drawings each. Its pins sit among them and use their names, so that some
/// match a hierarchical label inside and some do not.
fn random_sheet_symbol(
    random: &mut Random,
    sheet: &mut Sheet,
    page: &'static str,
    (uuid, name, file): (&str, &str, &str),
    inside: &BTreeSet<String>,
    first_cell: u64,
    left: u64,
) {
    let mm = |grid: u64| format!("{:.2}", grid as f64 * 2.54);
    let mut pins = String::new();
    for cell in 0..CELLS {
        let top = 20 + 8 * cell;
        for (edge, angle) in [(0, 180), (30, 0)] {
            // The grid's second column lies on the edge.
            let number = first_cell + cell + if edge == 0 { 0 } else { CELLS };
            random_cell(
                random,
                sheet,
                number,
                Names::Row(page, cell),
                (left + edge - 1, top),
            );
            for _ in 0..random.below(3) {
                // Pins name the drawings inside by number, from 0.
                let mut pin = format!("{}{cell}_{}", inner_page(file), random.below(2));
                if !inside.contains(&pin) {
                    // Nothing inside: the pin must not join anything.
                    pin = format!("X{cell}_{}", random.below(2));
                }
                let y = mm(top + random.below(4));
                let at = format!("{} {y}", mm(left + edge));
                if sheet.wires_at(&at) > 1 {
                    // Refused without the junction.
                    sheet.mark("junction", &at);
                }
                let _ = write!(
                    pins,
                    "(pin \"{pin}\" input (at {at} {angle}) {})",
                    sheet.uuid()
                );
            }
        }
    }
    let _ = writeln!(
        sheet.body,
        "(sheet (at {} {}) (size {} {}) (uuid \"{uuid}\") \
         (property \"Sheetname\" \"{name}\" (at 0 0 0)) \
         (property \"Sheetfile\" \"{file}\" (at 0 0 0)) {pins})",
        mm(left),
        mm(16),
        mm(30),
        mm(8 * CELLS + 8)
    );
}

/// Three levels in three files: the top uses `mid` twice and `leaf` once, and
/// `mid` uses `leaf` twice. All sheets draw from the same net names.
fn random_hierarchy(seed: u64, dir: &Path) -> PathBuf {
    let mut random = Random(seed);
    let id = |n: u32| format!("{n:08}-1111-4111-8111-111111111111");
    let (root, a, b, c, d, e) = (id(1), id(2), id(3), id(4), id(5), id(6));
    let mids = vec![format!("/{root}/{a}"), format!("/{root}/{b}")];
    let mut leaves = vec![format!("/{root}/{c}")];
    for mid in &mids {
        leaves.extend([format!("{mid}/{d}"), format!("{mid}/{e}")]);
    }
    let mut leaf = Sheet::at(&id(8), leaves);
    for cell in 0..CELLS {
        random_cell(
            &mut random,
            &mut leaf,
            cell,
            Names::Row("L", cell),
            (20, 20 + 8 * cell),
        );
    }
    let mut mid = Sheet::at(&id(7), mids);
    for (n, uuid, name) in [(0, &d, "l1"), (1, &e, "l2")] {
        let sheet = (uuid.as_str(), name, "leaf.kicad_sch");
        let (cell, left) = (n * 2 * CELLS, 20 + 60 * n);
        random_sheet_symbol(&mut random, &mut mid, "M", sheet, &leaf.ports, cell, left);
    }
    let mut top = Sheet::at(&root, vec![format!("/{root}")]);
    for (n, uuid, name, file, inside) in [
        (0, &a, "m1", "sub/mid.kicad_sch", &mid.ports),
        (1, &b, "m2", "sub/mid.kicad_sch", &mid.ports),
        (2, &c, "l", "sub/leaf.kicad_sch", &leaf.ports),
    ] {
        let sheet = (uuid.as_str(), name, file);
        let (cell, left) = (n * 2 * CELLS, 20 + 60 * n);
        random_sheet_symbol(&mut random, &mut top, "T", sheet, inside, cell, left);
    }
    for row in 0..CELLS {
        let at = format!("{:.2} {:.2}", 5.08, (20 + 8 * row) as f64 * 2.54);
        top.label("global_label", &format!("N{row}_0"), &at);
        let refdes = format!("#PWR{}", top.items);
        top.symbol("V", &refdes, &format!("N{row}_1"), &format!("{at} 0"), "");
    }
    std::fs::create_dir_all(dir.join("sub")).unwrap();
    let path = dir.join("top.kicad_sch");
    // One number series per file keeps references apart.
    for (path, sheet, prefix) in [
        (path.clone(), top, "T"),
        (dir.join("sub/mid.kicad_sch"), mid, "M"),
        (dir.join("sub/leaf.kicad_sch"), leaf, "L"),
    ] {
        let mut text = sheet.text();
        for kind in ["P", "U"] {
            for start in ["(property \"Reference\" \"", "(reference \""] {
                for n in 0..8 {
                    let letter = numbered("0", n);
                    let letter = letter.trim_end_matches('0');
                    for digit in 0..10 {
                        text = text.replace(
                            &format!("{start}{kind}{letter}{digit}"),
                            &format!("{start}{prefix}{kind}{letter}{digit}"),
                        );
                    }
                }
            }
        }
        std::fs::write(path, text).unwrap();
    }
    path
}

fn read(path: &Path) -> SchematicNetlist {
    kicad_sch::KicadSch
        .read(path)
        .unwrap_or_else(|e| panic!("{}: {e}", path.display()))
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
    assert!(found.len() >= 6, "fixtures are missing");
    found
}

#[test]
fn fixtures_match_their_recorded_kicad_netlists() {
    for (sch, net) in recorded() {
        assert_agrees(
            &sch.display().to_string(),
            &read(&sch),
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

#[test]
fn random_hierarchies_agree_with_kicad() {
    if !have_kicad() {
        return;
    }
    let dir = std::env::temp_dir().join(format!("cohdl-sch-tree-{}", std::process::id()));
    std::thread::scope(|scope| {
        for seed in 1..=4u64 {
            let dir = dir.join(seed.to_string());
            scope.spawn(move || {
                let sch = random_hierarchy(seed.wrapping_mul(0x9E37_79B9_7F4A_7C15), &dir);
                let net = export(&sch, &dir.join("top.net"));
                let ours = read(&sch);
                assert_agrees(
                    &format!("seed {seed}"),
                    &ours,
                    &kicad_net::parse(&net).unwrap(),
                );
            });
        }
    });
    std::fs::remove_dir_all(&dir).unwrap();
}
