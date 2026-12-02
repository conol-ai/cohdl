//! RFC-021 as amended by RFC-035: the `RESC`/`CAPC` chip-land families.
//! `RESC_{EIA}` / `CAPC_{EIA}` with a four-digit imperial EIA code and an
//! optional `_` + two-letter upper-case manufacturer dimension code. Every
//! E808 sub-case points at the offending characters of the name.

use cohdl::pipeline::check_files_in;

fn errors_for(name: &str) -> Vec<(String, String)> {
    let src = format!(
        "pub pad P {{ shape: rect, size: (0.5mm, 0.6mm), layer: top_copper, plating: smd }}\n\
         pub footprint {name} {{\n    pad 1: P at (-0.5mm, 0mm)\n    pad 2: P at (0.5mm, 0mm)\n}}\n"
    );
    let files = vec![("main.cohdl".to_string(), src)];
    let mut checked = check_files_in("board", &files, None).expect("selection");
    checked.diags.sort(&checked.sm);
    checked
        .diags
        .iter()
        .filter(|d| d.severity == cohdl::diag::Severity::Error)
        .map(|d| {
            let s = d.primary.span;
            let text = checked.sm.text(s.file);
            (
                d.code.to_string(),
                text[s.start as usize..s.end as usize].to_string(),
            )
        })
        .collect()
}

fn assert_e808(name: &str, at: &str) {
    assert_eq!(
        errors_for(name),
        vec![("E808".to_string(), at.to_string())],
        "for `{name}`"
    );
}

#[test]
fn both_accepted_forms_pass() {
    for name in ["RESC_0402", "CAPC_0402", "CAPC_0201_BC", "RESC_2512"] {
        assert_eq!(errors_for(name), vec![], "`{name}` should pass");
    }
}

#[test]
fn an_unknown_family_is_unchecked_as_before() {
    for name in ["RES_0402", "R_0402_1005Metric", "CHIP_0402", "CHIP_04O2"] {
        assert_eq!(errors_for(name), vec![], "`{name}` is a free-form name");
    }
}

#[test]
fn e808_eia_code_too_short() {
    assert_e808("RESC_040", "040");
}

#[test]
fn e808_eia_code_too_long() {
    assert_e808("RESC_04020", "04020");
}

#[test]
fn e808_non_digit_in_eia_code() {
    assert_e808("RESC_04O2", "O");
}

#[test]
fn e808_dimension_code_too_long() {
    assert_e808("RESC_0201_BCX", "BCX");
}

#[test]
fn e808_dimension_code_lowercase() {
    assert_e808("RESC_0201_bc", "bc");
}

#[test]
fn e808_double_separator() {
    // The span is the extra `_`.
    let errs = errors_for("RESC_0201__BC");
    assert_eq!(errs, vec![("E808".to_string(), "_".to_string())]);
}

#[test]
fn e808_trailing_segment_after_the_dimension_code() {
    assert_e808("RESC_0201_BC_extra", "_extra");
}

#[test]
fn e808_missing_separator_after_the_prefix() {
    assert_e808("CAPC0402", "0");
}

#[test]
fn e808_messages_name_the_rule() {
    let src = "pub pad P { shape: rect, size: (0.5mm, 0.6mm), layer: top_copper, plating: smd }\n\
               pub footprint CAPC_0201_bc {\n    pad 1: P at (-0.5mm, 0mm)\n    pad 2: P at (0.5mm, 0mm)\n}\n";
    let files = vec![("main.cohdl".to_string(), src.to_string())];
    let checked = check_files_in("board", &files, None).unwrap();
    let r = checked.diags.render(&checked.sm);
    assert!(r.contains("the dimension code is upper-case"), "{r}");
}

#[test]
fn a_chip_land_still_needs_two_pads() {
    // E809 keeps checking the 2-pad shape for the new families.
    let src = "pub pad P { shape: rect, size: (0.5mm, 0.6mm), layer: top_copper, plating: smd }\n\
               pub footprint RESC_0402 {\n    pad 1: P at (0mm, 0mm)\n}\n";
    let files = vec![("main.cohdl".to_string(), src.to_string())];
    let checked = check_files_in("board", &files, None).unwrap();
    let codes: Vec<&str> = checked.diags.iter().map(|d| d.code).collect();
    assert!(codes.contains(&"E809"), "{codes:?}");
}
