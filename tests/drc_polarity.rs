//! D002 checks each resolved Polarized impl on the grounded device.

use cohdl::pipeline::{check_files_in_with_deps, prepare_build, Checked};

const ROLES: &str = r#"
pub trait Polarized {
    pins { required Anode: pin, required Cathode: pin }
}
"#;

const CLAMP: &str = r#"
pub trait Diode { designator_prefix: "D" }
pub device Clamp {
    pins { Return: 1 [passive], Line: 2 [passive] }
    spec { voltage_rating: 5V }
}
impl Diode for Clamp {}
impl roles::Polarized for Clamp { pins { Anode: Return, Cathode: Line } }
pub footprint Land {}
pub part P: Clamp { primary { mfr: "Example", mpn: "TVS", footprint: Land } }
"#;

const MARKER: &str = "pub trait ReverseBiased: roles::Polarized {}";
const OPT_IN: &str = "impl bias::ReverseBiased for Clamp {}";
const SHUNT: &str = "design B { inst d: parts::P net Rail [5V]: d.Line net Ref [gnd]: d.Return }";
const BACKWARDS: &str =
    "design B { inst d: parts::P net Rail [5V]: d.Return net Ref [gnd]: d.Line }";

fn check(marker: &str, extra: &str, board: &str, expected: &[&str]) -> Checked {
    let files = [
        ("roles/lib.cohdl".into(), ROLES.into()),
        ("bias/lib.cohdl".into(), marker.into()),
        ("parts/lib.cohdl".into(), format!("{CLAMP}\n{extra}")),
        ("src/main.cohdl".into(), board.into()),
    ];
    let deps = ["roles".into(), "bias".into(), "parts".into()];
    check_files(&deps, &files, expected)
}

fn check_files(deps: &[String], files: &[(String, String)], expected: &[&str]) -> Checked {
    let checked = check_files_in_with_deps("board", deps, files, None).unwrap();
    assert_eq!(
        checked.diags.iter().map(|d| d.code).collect::<Vec<_>>(),
        expected,
        "{}",
        checked.diags.render(&checked.sm)
    );
    assert!(checked.ir.is_some());
    checked
}

#[test]
fn reverse_bias_uses_mapped_pins_and_keeps_rating_and_designator() {
    let mut marked = check(MARKER, OPT_IN, SHUNT, &[]);
    let mut ordinary = check(MARKER, "", BACKWARDS, &[]);
    let (marked_lock, _) = prepare_build(&mut marked, &Default::default()).unwrap();
    let (ordinary_lock, _) = prepare_build(&mut ordinary, &Default::default()).unwrap();
    assert_eq!(marked_lock.designators["B::d"], "D1");
    assert_eq!(marked_lock, ordinary_lock);
    check(MARKER, OPT_IN, &SHUNT.replace("5V", "6V"), &["D001"]);

    let reversed = check(MARKER, OPT_IN, BACKWARDS, &["D002"]);
    let diag = reversed.diags.iter().next().unwrap();
    assert!(diag.message.contains("cathode pin `B::d.Line`"));
    assert!(diag.message.contains("bias::ReverseBiased"));
    assert!(diag.message.contains("Ref"));
    assert!(diag.help.join(" ").contains("B::d.Return"));
}

#[test]
fn only_gnd_annotation_triggers_polarity_checks() {
    for (extra, board) in [(OPT_IN, BACKWARDS), ("", SHUNT)] {
        for ground in ["net GND", "net GND [0V]", "#[ground(primary)] net GND"] {
            check(MARKER, extra, &board.replace("net Ref [gnd]", ground), &[]);
        }
    }
}

fn check_shared_polarity_pin(marker_impl: &str) {
    let board = format!(
        "pub device Lamp {{ pins {{ P: 1 [passive], M: 2 [passive] }} }}
         impl roles::Polarized for Lamp {{ pins {{ Anode: P, Cathode: P }} }}
         {marker_impl}
         design B {{ inst x: Lamp net Rail [5V]: x.M net Ref [gnd]: x.P }}"
    );
    check(MARKER, "", &board.replace("Ref [gnd]", "Ref"), &[]);
    let other_grounded = board.replace("[5V]: x.M net Ref [gnd]", "[gnd]: x.M net Ref [5V]");
    check(MARKER, "", &other_grounded, &[]);
    let checked = check(MARKER, "", &board, &["D002"]);
    assert_eq!(
        checked
            .world
            .resolved_impls
            .contains_key(&("bias::ReverseBiased".into(), "board::Lamp".into())),
        !marker_impl.is_empty()
    );
    assert_shared_pin(&checked, "roles");
}

fn assert_shared_pin(checked: &Checked, package: &str) {
    let diag = checked.diags.iter().next().unwrap();
    assert_eq!(
        diag.help,
        ["check the role mapping against the device pin table"]
    );
    assert!(diag
        .message
        .contains(&format!("impl {package}::Polarized for board::Lamp")));
    assert!(diag
        .message
        .contains("Anode and Cathode both map to pin `B::x.P`"));
    assert!(diag.message.contains("GND-annotated net `Ref`"));
}

#[test]
fn shared_polarity_pin_forward_bias() {
    check_shared_polarity_pin("");
}

#[test]
fn shared_polarity_pin_reverse_bias() {
    check_shared_polarity_pin("impl bias::ReverseBiased for Lamp {}");
}

#[test]
fn shared_polarity_pin_takes_priority_in_either_qualified_order() {
    let traits = format!("{ROLES}\npub trait ReverseBiased: Polarized {{}}");
    let deps = ["aaa".into(), "zzz".into()];
    for (shared, other) in [("aaa", "zzz"), ("zzz", "aaa")] {
        for marked in [false, true] {
            for other_marked in [false, true] {
                // Both impls reject grounded P, whichever role the other impl checks.
                let (anode, cathode) = if other_marked { ("M", "P") } else { ("P", "M") };
                let mut board = format!(
                    "pub device Lamp {{ pins {{ P: 1 [passive], M: 2 [passive] }} }}
                     impl {shared}::Polarized for Lamp {{ pins {{ Anode: P, Cathode: P }} }}
                     impl {other}::Polarized for Lamp {{ pins {{ Anode: {anode}, Cathode: {cathode} }} }}\n"
                );
                for (pkg, enabled) in [(shared, marked), (other, other_marked)] {
                    if enabled {
                        board += &format!("impl {pkg}::ReverseBiased for Lamp {{}}\n");
                    }
                }
                board += "design B { inst x: Lamp net Rail [5V]: x.M net Ref [gnd]: x.P }";
                let mut files = [
                    ("aaa/lib.cohdl".into(), traits.clone()),
                    ("zzz/lib.cohdl".into(), traits.clone()),
                    ("src/main.cohdl".into(), board),
                ];
                let checked = check_files(&deps, &files, &["D002"]);
                assert_shared_pin(&checked, shared);
                files[2].1 = files[2].1.replace("[gnd]", "");
                check_files(&deps, &files, &[]);
            }
        }
    }
}

#[test]
fn marker_is_explicit_and_device_specific() {
    // The part with MPN TVS has no marker. A different device has the same
    // short name and explicitly implements the marker in the board package.
    let board = format!(
        "pub device Clamp {{ pins {{ Anode: 1 [passive], Cathode: 2 [passive] }} }}
         impl roles::Polarized for Clamp {{}}
         impl bias::ReverseBiased for Clamp {{}}
         {SHUNT}"
    );
    let checked = check(MARKER, "", &board, &["D002"]);
    let diag = checked.diags.iter().next().unwrap();
    assert!(diag.message.contains("anode pin `B::d.Return`"));
    assert!(diag.help.join(" ").contains("forward"));
    assert!(diag.help.join(" ").contains("roles::Polarized"));
    assert!(diag.help.join(" ").contains("B::d.Line"));
}

#[test]
fn only_the_device_package_can_opt_in_across_modules() {
    let deps = [
        "roles".into(),
        "bias".into(),
        "@vendor/parts".into(),
        "other".into(),
    ];
    let opt_in = "impl bias::ReverseBiased for vendor_parts::diodes::types::Clamp {}";
    for (source, reverse) in [
        ("@vendor/parts/setup/biasing.cohdl", true),
        ("other/setup/biasing.cohdl", false),
        ("bias/setup/biasing.cohdl", false),
        ("src/setup/biasing.cohdl", false),
    ] {
        for (board, grounded_anode) in [(SHUNT, true), (BACKWARDS, false)] {
            let files = [
                ("roles/lib.cohdl".into(), ROLES.into()),
                ("bias/lib.cohdl".into(), MARKER.into()),
                ("@vendor/parts/diodes/types.cohdl".into(), CLAMP.into()),
                (source.into(), opt_in.into()),
                (
                    "src/main.cohdl".into(),
                    board.replace("parts::P", "vendor_parts::diodes::types::P"),
                ),
            ];
            let expected: &[&str] = if reverse == grounded_anode {
                &[]
            } else {
                &["D002"]
            };
            let checked = check_files(&deps, &files, expected);
            // A foreign impl still satisfies RFC-003.
            assert!(checked.world.resolved_impls.contains_key(&(
                "bias::ReverseBiased".into(),
                "vendor_parts::diodes::types::Clamp".into(),
            )));
        }
    }
}

#[test]
fn missing_impl_origin_keeps_the_forward_check() {
    let mut checked = check(MARKER, OPT_IN, SHUNT, &[]);
    checked.world.source_packages.clear();
    let mut diags = cohdl::diag::Diagnostics::new();
    cohdl::drc::run_drc(&checked.world, checked.ir.as_ref().unwrap(), &mut diags);
    let diag = diags.iter().next().unwrap();
    assert_eq!(diag.code, "D002");
    assert!(diag.message.contains("anode pin `B::d.Return`"));
}

#[test]
fn marker_with_two_direct_parents_leaves_both_forward() {
    let marker =
        format!("{ROLES}\npub trait ReverseBiased: roles::Polarized + bias::Polarized {{}}");
    let extra = format!(
        "impl bias::Polarized for Clamp {{ pins {{ Anode: Return, Cathode: Line }} }}
         {OPT_IN}"
    );
    check(&marker, &extra, SHUNT, &["D002"]);
    check(&marker, &extra, BACKWARDS, &[]);
}

#[test]
fn unrelated_and_indirect_markers_do_not_reverse_polarity() {
    // The exact marker exists in bias, but only its namesake is implemented.
    check(
        MARKER,
        "pub trait ReverseBiased {} impl ReverseBiased for Clamp {}",
        SHUNT,
        &["D002"],
    );
    check(
        "pub trait ReverseBiased: roles::Polarized { pins { required Line: pin } }",
        OPT_IN,
        SHUNT,
        &["D002"],
    );
    check(
        "pub trait Mid: roles::Polarized {} pub trait ReverseBiased: Mid {}",
        &format!("impl bias::Mid for Clamp {{}} {OPT_IN}"),
        SHUNT,
        &["D002"],
    );
}

#[test]
fn invalid_marker_impl_cannot_disable_the_forward_check() {
    check(
        MARKER,
        "impl bias::ReverseBiased for Clamp { pins { Anode: Return } }",
        SHUNT,
        &["E304", "D002"],
    );
}

#[test]
fn partial_polarized_without_cathode_keeps_its_anode_check() {
    let board = r#"
pub trait Polarized { pins { required Anode: pin } }
pub trait ReverseBiased: Polarized {}
pub device Local { pins { Anode: 1 [passive] } }
impl Polarized for Local {}
impl ReverseBiased for Local {}
design B { inst d: Local net Ref [gnd]: d.Anode }
"#;
    let checked = check(MARKER, "", board, &["D002"]);
    let help = checked.diags.iter().next().unwrap().help.join(" ");
    assert!(help.contains("B::d.Anode"));
    assert!(!help.contains("cathode"));
}

#[test]
fn marker_reverses_only_its_own_qualified_parent() {
    let marker = format!("{ROLES}\npub trait ReverseBiased: bias::Polarized {{}}");
    let extra = format!(
        "impl bias::Polarized for Clamp {{ pins {{ Anode: Return, Cathode: Line }} }}
         {OPT_IN}"
    );
    // The ordinary roles::Polarized still rejects Return on ground.
    for (board, role, parent) in [
        (SHUNT, "anode pin", "roles::Polarized"),
        (BACKWARDS, "cathode pin", "bias::Polarized"),
    ] {
        let checked = check(&marker, &extra, board, &["D002"]);
        let diag = checked.diags.iter().next().unwrap();
        assert!(diag.message.contains(role), "{}", diag.message);
        assert!(diag.message.contains(parent), "{}", diag.message);
        // Moving ground to the other pin would violate the other impl.
        assert_eq!(
            diag.help,
            ["check the role mappings and bias of each Polarized impl against the device pin table"]
        );
    }
}

#[test]
fn ordinary_led_and_diode_stay_forward_and_bidirectional_part_is_ignored() {
    let board = r#"
pub device Led { pins { Anode: 1 [passive], Cathode: 2 [passive] } }
pub device Diode { pins { Anode: 1 [passive], Cathode: 2 [passive] } }
pub device Bidirectional { pins { Anode: 1 [passive], Cathode: 2 [passive] } }
impl roles::Polarized for Led {}
impl roles::Polarized for Diode {}
design B {
    inst led: Led
    inst d: Diode
    inst clamp: Bidirectional
    net Ref [gnd]: led.Anode, d.Anode, clamp.Anode
    net Rail [5V]: led.Cathode, d.Cathode, clamp.Cathode
}
"#;
    let checked = check(MARKER, OPT_IN, board, &["D002", "D002"]);
    let rendered = checked.diags.render(&checked.sm);
    assert!(rendered.contains("anode pin `B::led.Anode`"));
    assert!(rendered.contains("anode pin `B::d.Anode`"));
    check(
        MARKER,
        OPT_IN,
        &board
            .replace("Ref [gnd]", "Ref")
            .replace("Rail [5V]", "Rail [gnd]"),
        &[],
    );
}

fn check_origin(
    project: &str,
    deps: &[String],
    files: &[(String, String)],
    root: &str,
    reverse: bool,
    grounded_anode: bool,
) {
    let checked = check_files_in_with_deps(project, deps, files, None).unwrap();
    let diag = checked.diags.iter().collect::<Vec<_>>();
    let expected = if reverse == grounded_anode {
        None
    } else if reverse {
        Some("cathode pin `B::d.Line`")
    } else {
        Some("anode pin `B::d.Return`")
    };
    assert!(
        checked.ir.is_some()
            && checked
                .world
                .resolved_impls
                .contains_key(&("bias::ReverseBiased".into(), format!("{root}::Clamp"),))
            && match (expected, diag.as_slice()) {
                (None, []) => true,
                (Some(pin), [d]) => d.code == "D002" && d.message.contains(pin),
                _ => false,
            },
        "{project} {deps:?} expected {expected:?} for {:?}\n{}",
        files.iter().map(|(name, _)| name).collect::<Vec<_>>(),
        checked.diags.render(&checked.sm)
    );
}

#[test]
fn raw_package_identity_survives_module_projection() {
    for (project, owner, origin, reverse) in [
        ("board", "lamp-io", "lamp_io", false),
        ("board", "lamp-io", "@lamp/io", false),
        ("board", "@contrib/lamp-io", "@contrib/lamp_io", false),
        ("board", "@a-b/lamp", "@a/b-lamp", false),
        ("board", "@lamp/io", "lamp_io", false),
        ("lamp_io", "lamp-io", "src", false),
        ("lamp-io", "src", "@lamp/io", false),
        ("lamp-io", "src", "src", true),
        ("src", "src", "src", true),
        ("board", "@lamp/io", "@lamp/io", true),
    ] {
        let root = cohdl::pipeline::package_root(if owner == "src" { project } else { owner });
        let mut deps = vec!["roles".to_string(), "bias".to_string()];
        for name in [owner, origin, "lamp_io"] {
            if name != "src" && name != project && !deps.iter().any(|d| d == name) {
                deps.push(name.into());
            }
        }
        for (board, grounded_anode) in [(SHUNT, true), (BACKWARDS, false)] {
            let files = [
                (
                    format!("{origin}/setup/biasing.cohdl"),
                    format!("impl bias::ReverseBiased for {root}::Clamp {{}}"),
                ),
                ("roles/lib.cohdl".into(), ROLES.into()),
                ("bias/lib.cohdl".into(), MARKER.into()),
                (format!("{owner}/lib.cohdl"), CLAMP.into()),
                (
                    "src/main.cohdl".into(),
                    board.replace("parts::P", &format!("{root}::P")),
                ),
            ];
            for sep in ["/", "\\"] {
                let files = files
                    .each_ref()
                    .map(|(name, body)| (name.replace('/', sep), body.clone()));
                check_origin(project, &deps, &files, &root, reverse, grounded_anode);
            }
        }
    }
}

#[test]
fn loader_preserves_package_identity_across_colliding_roots() {
    use std::fs;
    let base = std::env::temp_dir().join(format!("cohdl-d002-{}", std::process::id()));
    fs::create_dir(&base).unwrap();
    for (case, (owner, origin)) in [
        ("lamp-io", "lamp_io"),
        ("lamp-io", "@lamp/io"),
        ("lamp-io", "lamp-io"),
        // Both the dependency and the board display files under src/.
        ("src", "board"),
    ]
    .into_iter()
    .enumerate()
    {
        let root = cohdl::pipeline::package_root(owner);
        let dir = base.join(case.to_string());
        let mut deps = Vec::new();
        let mut names = Vec::new();
        for name in ["board", "roles", "bias", owner, "lamp_io", "@lamp/io"] {
            cohdl::registry::name_tier(name).unwrap();
            let pkg = dir.join(name);
            fs::create_dir_all(pkg.join("src")).unwrap();
            fs::write(
                pkg.join("cohdl.toml"),
                format!("[package]\nname = \"{name}\"\n"),
            )
            .unwrap();
            if name != "board" {
                let body = match name {
                    "roles" => ROLES,
                    "bias" => MARKER,
                    _ if name == owner => CLAMP,
                    _ => "",
                };
                fs::write(pkg.join("src/lib.cohdl"), body).unwrap();
                deps.push((name.to_string(), pkg));
                names.push(name.to_string());
            }
        }
        let setup = dir.join(origin).join("src/setup");
        fs::create_dir(&setup).unwrap();
        fs::write(
            setup.join("biasing.cohdl"),
            format!("impl bias::ReverseBiased for {root}::Clamp {{}}"),
        )
        .unwrap();
        let board = dir.join("board");
        for (source, grounded_anode) in [(SHUNT, true), (BACKWARDS, false)] {
            fs::write(
                board.join("src/main.cohdl"),
                source.replace("parts::P", &format!("{root}::P")),
            )
            .unwrap();
            let p = cohdl::project::load_project_with_deps(&board, &deps).unwrap();
            check_origin(
                &p.name,
                &names,
                &p.files,
                &root,
                origin == owner,
                grounded_anode,
            );
        }
    }
    fs::remove_dir_all(base).unwrap();
}
