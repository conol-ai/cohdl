//! Contract clauses (RFC-036 draft — prototype): parse, resolve/type-check,
//! the `contracts.json` artifact, the zero-impact guarantee, and `fmt`.

use cohdl::ast::{ClauseKind, ItemKind, PBinOp, PExpr, Stmt};
use cohdl::diag::Diagnostics;
use cohdl::lock::LockState;
use cohdl::pipeline::{build_artifacts, check_files_in, BuildArtifacts, Checked};
use cohdl::span::SourceMap;

/// A charger device, a resistor, a source, a subdesign wrapping the charger,
/// and a design. `{DEV}`, `{SUB}`, `{TOP}` are the clause slots.
const TEMPLATE: &str = r#"
pub trait IcPfx { designator_prefix: "U" }
pub trait ResPfx { designator_prefix: "R" }
pub trait SrcPfx { designator_prefix: "J" }
pub device Chg {
    pins {
        required IN: 1 [power_in]
        required ISET: 2 [passive]
        optional OUT: 3 [power_out]
        required VSS: 4 [power_in]
    }
{DEV}
}
impl IcPfx for Chg {}
pub device Res {
    pins { required A: 1 [passive], required B: 2 [passive] }
    spec { resistance: 3.6kohm }
}
impl ResPfx for Res {}
pub device Src { pins { required V: 1 [power_out], required G: 2 [power_out] } }
impl SrcPfx for Src {}
pub footprint FP {}
pub part CHG: Chg { primary { mfr: "m", mpn: "chg", footprint: FP } }
pub part R3K6: Res { primary { mfr: "m", mpn: "r", footprint: FP } }
pub part SRC: Src { primary { mfr: "m", mpn: "src", footprint: FP } }

subdesign Power {
    ports {
        required VBUS: Pin
        required GND: Pin
    }
{SUB}
    inst charger: CHG
    inst r_iset: R3K6
    net _: VBUS, charger.IN
    net ISET: charger.ISET, r_iset.A
    net _: GND, charger.VSS, r_iset.B
    nc: charger.OUT
}

design Board {
{TOP}
    inst src: SRC
    subdesign power: Power { VBUS: src.V, GND: src.G }
    net VBUS_NET: src.V
}
"#;

const DEV_CLAUSES: &str = r#"
    quantity I_CHG: Current = 890mA * 1kohm / ISET.resistance
    requires iset_range: ISET.resistance in 590ohm .. 8900ohm
    #[source("TI SLUS810N §8.5")]
    ensures charge_current: I_CHG == 890mA * 1kohm / ISET.resistance
"#;

const SUB_CLAUSES: &str = r#"
    requires usb_supply: VBUS.voltage in 4.75V .. 5.25V
    ensures iset_from_r: charger.ISET.resistance == r_iset.resistance
    ensures charge_rate: charger.I_CHG <= 250mA && charger.iset_range
"#;

const TOP_CLAUSES: &str = r#"
    requires usb_vbus: VBUS_NET.voltage in 4.75V .. 5.25V
    theorem charge_ok: power.charge_rate
    theorem rail: !(power.VBUS.voltage > 5.5V) || src.V.voltage - 1V >= 0V
"#;

fn source(dev: &str, sub: &str, top: &str) -> String {
    TEMPLATE
        .replace("{DEV}", dev)
        .replace("{SUB}", sub)
        .replace("{TOP}", top)
}

fn check(src: &str) -> Checked {
    let files = vec![("src/main.cohdl".to_string(), src.to_string())];
    let mut checked = check_files_in("board", &files, Some("Board")).expect("selection");
    checked.diags.sort(&checked.sm);
    checked
}

fn check_clean(src: &str) -> Checked {
    let checked = check(src);
    assert!(
        !checked.diags.has_errors(),
        "clean check expected:\n{}",
        checked.diags.render(&checked.sm)
    );
    checked
}

fn build(src: &str) -> BuildArtifacts {
    let mut checked = check_clean(src);
    build_artifacts(&mut checked, &LockState::default()).expect("build")
}

fn codes(checked: &Checked) -> Vec<String> {
    checked.diags.iter().map(|d| d.code.to_string()).collect()
}

// -- parse -------------------------------------------------------------------

fn parse(src: &str) -> (cohdl::ast::SourceFile, Diagnostics, SourceMap) {
    let mut sm = SourceMap::new();
    let file = sm.add_file("t.cohdl", src);
    let mut diags = Diagnostics::new();
    let tokens = cohdl::lex::lex(file, sm.text(file), &mut diags);
    let ast = cohdl::parse::parse(tokens, &mut diags);
    (ast, diags, sm)
}

#[test]
fn every_clause_form_parses_into_the_right_slot() {
    let (ast, diags, sm) = parse(&source(DEV_CLAUSES, SUB_CLAUSES, TOP_CLAUSES));
    assert!(!diags.has_errors(), "{}", diags.render(&sm));
    let mut seen = Vec::new();
    for item in &ast.items {
        match &item.kind {
            ItemKind::Device(d) if d.name.name == "Chg" => {
                let kinds: Vec<_> = d.clauses.iter().map(|c| c.kind).collect();
                assert_eq!(
                    kinds,
                    [
                        ClauseKind::Quantity,
                        ClauseKind::Requires,
                        ClauseKind::Ensures
                    ]
                );
                assert_eq!(
                    d.clauses[0].ty.as_ref().unwrap().unit.type_name(),
                    "Current"
                );
                assert_eq!(d.clauses[2].source.as_ref().unwrap().0, "TI SLUS810N §8.5");
                assert!(matches!(d.clauses[1].expr, PExpr::In { .. }));
                seen.push("device");
            }
            ItemKind::Subdesign(s) => {
                let n = s
                    .body
                    .iter()
                    .filter(|s| matches!(s, Stmt::Clause(_)))
                    .count();
                assert_eq!(n, 3);
                seen.push("subdesign");
            }
            ItemKind::Design(d) => {
                let kinds: Vec<_> = d
                    .body
                    .iter()
                    .filter_map(|s| match s {
                        Stmt::Clause(c) => Some(c.kind),
                        _ => None,
                    })
                    .collect();
                assert_eq!(
                    kinds,
                    [
                        ClauseKind::Requires,
                        ClauseKind::Theorem,
                        ClauseKind::Theorem
                    ]
                );
                seen.push("design");
            }
            _ => {}
        }
    }
    assert_eq!(seen, ["device", "subdesign", "design"]);
}

#[test]
fn operators_follow_the_documented_precedence() {
    let (ast, diags, sm) = parse("design D {\n    theorem t: a.x + b.y * 2 <= c.z && !p || q\n}\n");
    assert!(!diags.has_errors(), "{}", diags.render(&sm));
    let ItemKind::Design(d) = &ast.items[0].kind else {
        panic!()
    };
    let Stmt::Clause(c) = &d.body[0] else {
        panic!()
    };
    // ((a.x + (b.y * 2)) <= c.z && !p) || q
    let PExpr::Binary {
        op: PBinOp::Or,
        lhs,
        ..
    } = &c.expr
    else {
        panic!("{:?}", c.expr)
    };
    let PExpr::Binary {
        op: PBinOp::And,
        lhs,
        ..
    } = &**lhs
    else {
        panic!()
    };
    let PExpr::Binary {
        op: PBinOp::Le,
        lhs,
        ..
    } = &**lhs
    else {
        panic!()
    };
    let PExpr::Binary {
        op: PBinOp::Add,
        rhs,
        ..
    } = &**lhs
    else {
        panic!()
    };
    assert!(matches!(
        &**rhs,
        PExpr::Binary {
            op: PBinOp::Mul,
            ..
        }
    ));
    assert_eq!(
        cohdl::ast::clause_text(c),
        "theorem t: a.x + b.y * 2 <= c.z && !p || q"
    );
}

#[test]
fn two_character_operators_need_adjacent_characters() {
    for (text, op) in [
        ("a.v <= 1V", PBinOp::Le),
        ("a.v >= 1V", PBinOp::Ge),
        ("a.v == 1V", PBinOp::Eq),
        ("a.v != 1V", PBinOp::Ne),
        ("a.v < 1V", PBinOp::Lt),
        ("a.v > 1V", PBinOp::Gt),
    ] {
        let (ast, diags, sm) = parse(&format!("design D {{\n    theorem t: {text}\n}}\n"));
        assert!(!diags.has_errors(), "{text}: {}", diags.render(&sm));
        let ItemKind::Design(d) = &ast.items[0].kind else {
            panic!()
        };
        let Stmt::Clause(c) = &d.body[0] else {
            panic!()
        };
        assert!(
            matches!(&c.expr, PExpr::Binary { op: o, .. } if *o == op),
            "{text}"
        );
    }
    // `< =` with a space is `<` followed by a stray `=`.
    let (_, diags, _) = parse("design D {\n    theorem t: a.v < = 1V\n}\n");
    assert!(diags.has_errors());
}

#[test]
fn comparisons_do_not_chain_and_clauses_take_only_source() {
    let (_, diags, sm) = parse("design D {\n    theorem t: 1V < a.v < 2V\n}\n");
    assert!(diags.render(&sm).contains("comparisons do not chain"));
    let (_, diags, sm) = parse("design D {\n    #[intent(\"x\")]\n    theorem t: true\n}\n");
    assert!(
        diags.render(&sm).contains("a clause takes only `#[source"),
        "{}",
        diags.render(&sm)
    );
}

#[test]
fn clause_words_stay_contextual() {
    // A net or instance may still be called `requires` / `quantity`.
    let (_, diags, sm) =
        parse("design D {\n    inst quantity: X\n    net requires: quantity.A\n}\n");
    assert!(!diags.has_errors(), "{}", diags.render(&sm));
}

// -- check -------------------------------------------------------------------

#[test]
fn the_fixture_contracts_check_clean() {
    check_clean(&source(DEV_CLAUSES, SUB_CLAUSES, TOP_CLAUSES));
}

/// Each bad clause, alone in its slot, must produce exactly its code.
#[test]
fn each_mistake_has_its_own_code() {
    let cases: &[(&str, &str, &str, &str)] = &[
        // (slot, clause, expected code, message fragment)
        (
            "dev",
            "quantity Q: Voltage = 1A",
            "E110",
            "expected `Voltage`, found `Current`",
        ),
        (
            "dev",
            "requires r: IN.voltage <= 2A",
            "E110",
            "expected `Voltage`, found `Current`",
        ),
        (
            "dev",
            "requires r: IN.voltage + 1 >= 0V",
            "E110",
            "found `Number`",
        ),
        (
            "dev",
            "requires r: ISET.resistance in 1V .. 2V",
            "E110",
            "expected `Resistance`, found `Voltage`",
        ),
        (
            "dev",
            "theorem t: true",
            "E1501",
            "`theorem` is not admitted in a device body",
        ),
        (
            "sub",
            "theorem t: true",
            "E1501",
            "not admitted in a subdesign body",
        ),
        (
            "top",
            "quantity q: Current = 1A",
            "E1501",
            "`quantity` is not admitted in a design body",
        ),
        (
            "dev",
            "requires r: true\n    requires r: false",
            "E1502",
            "already used",
        ),
        (
            "dev",
            "requires ISET: true",
            "E1502",
            "collides with the pin",
        ),
        (
            "dev",
            "requires r: IN.volts <= 1V",
            "E1503",
            "`volts` is not a pin property",
        ),
        (
            "dev",
            "requires r: NOPE.voltage <= 1V",
            "E1503",
            "is not a pin, spec field",
        ),
        (
            "top",
            "theorem t: power.r_iset.resistance <= 1kohm",
            "E1503",
            "internals stay behind its ports",
        ),
        (
            "top",
            "theorem t: power.nope",
            "E1503",
            "is not a port or clause",
        ),
        ("top", "theorem t: src.V", "E1503", "is a pin, not a value"),
        (
            "top",
            "theorem t: missing.voltage <= 1V",
            "E1503",
            "is not an instance",
        ),
        (
            "dev",
            "requires r: IN.voltage",
            "E1504",
            "must state a proposition",
        ),
        ("dev", "requires r: true + 1", "E1504", "must be a value"),
        (
            "dev",
            "requires r: IN.voltage && true",
            "E1504",
            "must be a proposition",
        ),
        (
            "dev",
            "ensures e: IN.voltage <= 6V",
            "E1505",
            "has no `#[source",
        ),
        (
            "top",
            "#[source(\"x\")]\n    requires r: true",
            "E1505",
            "only meaningful on a device `ensures`",
        ),
        (
            "dev",
            "requires a: b\n    requires b: a",
            "E1506",
            "cyclic clause reference: a → b → a",
        ),
    ];
    for (slot, clause, code, fragment) in cases {
        let indented = format!("    {clause}\n");
        let src = match *slot {
            "dev" => source(&indented, "", ""),
            "sub" => source("", &indented, ""),
            _ => source("", "", &indented),
        };
        let checked = check(&src);
        let rendered = checked.diags.render(&checked.sm);
        let got = codes(&checked);
        assert!(
            got.iter().any(|c| c == code) && rendered.contains(fragment),
            "{slot}/{clause}: expected {code} containing {fragment:?}, got:\n{rendered}"
        );
        assert!(
            got.iter().all(|c| c == code),
            "{slot}/{clause}: unexpected extra codes {got:?}:\n{rendered}"
        );
    }
}

#[test]
fn clauses_in_fn_and_loop_bodies_are_rejected() {
    let src = format!(
        "{}\nfn helper(p: Pin) {{\n    requires r: true\n}}\n",
        source(
            "",
            "",
            "    for l: i in 0..1 {\n        theorem t: true\n    }\n"
        )
    );
    let checked = check(&src);
    let rendered = checked.diags.render(&checked.sm);
    assert!(
        rendered.contains("not admitted in a `fn` body"),
        "{rendered}"
    );
    assert!(
        rendered.contains("not admitted in a `for` body"),
        "{rendered}"
    );
}

// -- emit / zero impact ------------------------------------------------------

#[test]
fn clauses_never_change_netlist_bom_or_designators() {
    let plain = build(&source("", "", ""));
    let with = build(&source(DEV_CLAUSES, SUB_CLAUSES, TOP_CLAUSES));
    assert!(plain.contracts.is_none(), "no clause → no contracts.json");
    assert!(with.contracts.is_some());
    assert_eq!(plain.netlist, with.netlist);
    assert_eq!(plain.bom, with.bom);
    assert_eq!(plain.layout, with.layout);
    assert_eq!(plain.lock.render(), with.lock.render());
}

#[test]
fn a_clause_in_any_reachable_declaration_emits_the_artifact() {
    assert!(build(&source(DEV_CLAUSES, "", "")).contracts.is_some());
    assert!(build(&source(
        "",
        SUB_CLAUSES
            .replace("charger.I_CHG <= 250mA && charger.iset_range", "true")
            .as_str(),
        ""
    ))
    .contracts
    .is_some());
    assert!(build(&source("", "", "    theorem t: true\n"))
        .contracts
        .is_some());
}

#[test]
fn contracts_json_is_byte_stable_and_resolved() {
    let src = source(DEV_CLAUSES, SUB_CLAUSES, TOP_CLAUSES);
    let a = build(&src).contracts.unwrap();
    let b = build(&src).contracts.unwrap();
    assert_eq!(a, b);
    assert!(a.starts_with("{\n  \"schema_version\": 1,\n  \"design\": \"Board\",\n"));
    // Declaration order: devices, subdesigns, design; clauses in canonical
    // kind order inside each.
    let dev = a.find("\"path\": \"board::Chg\"").unwrap();
    let sub = a.find("\"path\": \"board::Power\"").unwrap();
    let top = a.find("\"path\": \"Board\"").unwrap();
    assert!(dev < sub && sub < top);
    // Whitespace-insensitive view: every line trimmed and concatenated.
    let flat: String = a.lines().map(str::trim).collect();
    for needle in [
        r#""text": "quantity I_CHG: Current = 890mA * 1kohm / ISET.resistance""#,
        r#""source": "TI SLUS810N §8.5""#,
        r#""op": "in""#,
        r#""value": "0.89""#,
        r#""kind": "quantity","via": "charger","decl": "board::Chg","name": "I_CHG""#,
        r#""kind": "clause","via": "power","decl_kind": "subdesign","decl": "board::Power","clause_kind": "ensures","name": "charge_rate""#,
        r#""kind": "clause","via": "charger","decl_kind": "device","decl": "board::Chg","clause_kind": "requires","name": "iset_range""#,
        r#""kind": "net","net": "VBUS_NET","prop": "voltage""#,
        r#""kind": "port","via": "power","decl": "board::Power","port": "VBUS","prop": "voltage""#,
        r#""kind": "spec","via": "r_iset","decl": "board::Res","field": "resistance""#,
        r#""file": "src/main.cohdl""#,
        r#""path": "Board::power::charger","device": "board::Chg","part": "board::CHG","designator": "U1""#,
        r#""path": "Board::power","definition": "board::Power","parent": null"#,
        // 890mA * 1kohm is a Voltage; dividing by a Resistance is a Current.
        r#""op": "div","unit": "Current","lhs": {"op": "mul","unit": "Voltage""#,
    ] {
        assert!(flat.contains(needle), "missing {needle:?} in:\n{a}");
    }
}

// -- fmt -----------------------------------------------------------------------

#[test]
fn fmt_moves_clauses_into_canonical_order_and_is_idempotent() {
    let messy = r#"design D {
    inst a: X
    // the requirement
    theorem t: a.V.voltage <= 3.6V // trailing
    net N: a.V
    requires r: N.voltage in 4.75V .. 5.25V
}

device X {
    #[source("datasheet p.1")]
    ensures e: V.voltage <= 6V
    pins {
        required V: 1 [power_in]
    }
    requires vr: V.voltage <= 6V
    quantity Q: Voltage = V.voltage * 2
}
"#;
    let want = r#"design D {
    requires r: N.voltage in 4.75V .. 5.25V

    // the requirement
    theorem t: a.V.voltage <= 3.6V // trailing

    inst a: X
    net N: a.V
}

device X {
    pins {
        required V: 1 [power_in]
    }

    quantity Q: Voltage = V.voltage * 2

    requires vr: V.voltage <= 6V

    #[source("datasheet p.1")]
    ensures e: V.voltage <= 6V
}
"#;
    let once = cohdl::fmt::format_source("t.cohdl", messy).unwrap();
    assert_eq!(once, want);
    let twice = cohdl::fmt::format_source("t.cohdl", &once).unwrap();
    assert_eq!(twice, once);
}

#[test]
fn fmt_leaves_clause_free_sources_untouched() {
    let src = source("", "", "");
    let once = cohdl::fmt::format_source("t.cohdl", &src).unwrap();
    let twice = cohdl::fmt::format_source("t.cohdl", &once).unwrap();
    assert_eq!(once, twice);
    // With clauses, the clause-free parts format exactly as without.
    let with = cohdl::fmt::format_source("t.cohdl", &source(DEV_CLAUSES, SUB_CLAUSES, TOP_CLAUSES))
        .unwrap();
    let stripped: String = with
        .lines()
        .filter(|l| {
            let t = l.trim_start();
            !(t.starts_with("quantity ")
                || t.starts_with("requires ")
                || t.starts_with("ensures ")
                || t.starts_with("theorem ")
                || t.starts_with("#[source("))
        })
        .map(|l| format!("{l}\n"))
        .collect();
    let squash = |s: &str| {
        s.split('\n')
            .filter(|l| !l.trim().is_empty())
            .collect::<Vec<_>>()
            .join("\n")
    };
    assert_eq!(squash(&stripped), squash(&once));
}

/// The PoC wedge (formal/poc/rev-b) stays in canonical form. Checking and
/// building it needs its registry dependencies, so that half is a manual
/// step (formal/poc/README.md); formatting needs nothing.
#[test]
fn the_rev_b_wedge_is_canonical() {
    let dir = std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("formal/poc/rev-b/src");
    let mut n = 0;
    let mut clauses = 0;
    let mut entries: Vec<_> = std::fs::read_dir(&dir)
        .unwrap()
        .map(|e| e.unwrap().path())
        .collect();
    entries.sort();
    for p in entries {
        if p.extension().is_some_and(|e| e == "cohdl") {
            let text = std::fs::read_to_string(&p).unwrap();
            let out = cohdl::fmt::format_source(&p.display().to_string(), &text).unwrap();
            assert_eq!(out, text, "{} is not canonical", p.display());
            clauses += text
                .lines()
                .filter(|l| {
                    let t = l.trim_start();
                    ["quantity ", "requires ", "ensures ", "theorem "]
                        .iter()
                        .any(|k| t.starts_with(k))
                })
                .count();
            n += 1;
        }
    }
    assert!(n > 10);
    assert_eq!(clauses, 11, "the wedge's clause count changed");
}
