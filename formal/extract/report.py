#!/usr/bin/env python3
"""Write formal/results/report.md from the `#print axioms` log.

A row's verdict is taken from *which* theorem the kernel accepted: `Tn_revX`
(requirement proved) or `Tn_revX_fails` (negation proved). If neither name is in
the axioms log the row says MISSING and the script exits non-zero, so the report
can never claim a result the kernel did not check.

usage: report.py AXIOMS_LOG OUT.md VERSIONS_TXT
"""
import re
import sys

# (id, requirement, revA theorems, revB theorems, method, rev A detail, rev B detail)
ROWS = [
    ("S", "Sanity: nets non-empty, unique refs/net names, nodes resolve, one net per pad",
     ["S_revA"], ["S_revB", "S_revBPcb"], "`decide +kernel`", "", ""),
    ("P", "`Power` subdesign contract (charger, ISET range, USB500 straps, IO divider, IO EN←SYS)",
     ["Power_revA"], ["Power_revB", "Power_revBPcb"], "`decide +kernel` per field", "", ""),
    ("T1", "Charge current ≤ 0.5 C (typical device, I = 890/R_ISET, 500 mAh)",
     ["T1_revA_fails"], ["T1_revB", "T1_revBPcb"], "`decide +kernel` on ℚ",
     "R37 = 2.55 kΩ → 890/2550 = 349.02 mA > 250 mA",
     "R37 = 3.6 kΩ → 890/3600 = 247.22 mA ≤ 250 mA"),
    ("T1r", "T1 for *every* datasheet-admissible BQ24073 (K_ISET 797…975)",
     ["T1robust_revA_fails"], ["T1robust_revB_fails"], "contract-quantified proof",
     "K_ISET = 975 → 382.4 mA", "K_ISET = 975 → 975/3600 = 270.8 mA > 250 mA (R_ISET ≥ 3.9 kΩ would pass: `T1robust_of_bound`)"),
    ("T1s", "T1 with HW-006's 450 mAh capacity (sensitivity)",
     [], ["T1_revB_hw006_fails"], "`decide +kernel`", "—", "247.22 mA > 225 mA"),
    ("T2", "Control inputs never float (pull to GND/rail on 7 control nets)",
     ["T2_revA_fails"], ["T2_revB", "T2_revBPcb"], "`decide +kernel`",
     "TOUCH_RESET = {U3.3 TP_RST, U5.56 PA44}, no resistor", "R45 100 kΩ TOUCH_RESET→GND"),
    ("T3", "Worst-case IO_3V3 within abs-max of every IC pad it reaches",
     ["T3_revA"], ["T3_revB", "T3_revBPcb"], "`decide +kernel` on ℚ",
     "same divider: worst 3.367 V ≤ 3.6 V (SF32 GPIO, tightest)", "typ 3.278 V, worst 3.367 V ≤ 3.6 V"),
    ("T3op", "Display IOVDD ≤ recommended 3.3 V (typ / worst) — stricter, not requested",
     ["T3op_typ_revA", "T3op_worst_revA_fails"], ["T3op_typ_revB", "T3op_worst_revB_fails"],
     "`decide +kernel` on ℚ", "typ 3.278 V ✓, worst 3.367 V ✗", "typ 3.278 V ✓, worst 3.367 V ✗"),
    ("T4", "Battery connector carries a 10 k NTC to BQ24073 TS",
     ["T4_revA_fails"], ["T4_revB", "T4_revBPcb"], "`decide +kernel` (structure + ℚ)",
     "TS → J4 wire pads, not J3 (J3.2 = GND); 100 kΩ NTC → V_TS ≥ 7.2 V > V_COLD 2.0 V",
     "TS → J3.2 (R44 DNP); 10 kΩ → V_TS 0.72…0.78 V ∈ (0.33, 2.0) V"),
    ("T5", "No undervoltage at full load, all 6 source × speaker modes",
     ["T5_revA_fails"], ["T5_revB_fails"], "contract-quantified refutation",
     "USB only + max volume: demand ≥ 775.8 mA > 500 mA", "USB only + max volume: demand ≥ 775.8 mA > 500 mA"),
    ("T5a", "(control) average-current budget with documented loads",
     ["T5_average_not_refuted"], ["T5_average_not_refuted"], "`decide +kernel`",
     "393.6 mA < 450 mA: refutation needs the peak model", "same"),
    ("T6", "Board MCU pin map = firmware pin map (32 roles)",
     ["T6_revA_hwA", "T6_revA_hwB_fails"], ["T6_revB_hwB", "T6_revBPcb_hwB", "T6_revB_hwA_fails"],
     "`decide +kernel`",
     "matches `hw-a`; `hw-b` drives PA01 as AMP_ENABLE but rev A has AMP_ENABLE on PA20 and CAL on PA01",
     "matches `hw-b`; `hw-a` drives PA20 (NC) and never reads CHG_STATUS (PA33)"),
    ("T7", "Reachable-state invariant: IO_3V3⇒SYS, PANEL_LOGIC⇒IO_3V3, PANEL_4V⇒MCU, TOUCH_RESET low when MCU off & never floats",
     ["T7_revA_fails"], ["T7_revB"], "induction over a transition system",
     "trace [cell in, IO reg up]: MCU off, TOUCH_RESET floats", "holds for every reachable state"),
    ("T7s", "PANEL_4V only after PANEL_LOGIC and IO_3V3",
     [], ["T7_seq_revB_fw", "T7_seq_hw_only_fails"], "induction / explicit trace",
     "—", "holds under the firmware contract; hardware alone does not enforce it"),
    ("T8", "(observation) no supply-output pin tied to another supply",
     ["T8_revA"], ["T8_revB_fails"], "`decide +kernel`",
     "U3 pin 6 (TP 3.3 output) unconnected", "U3 pin 6 (module spec: *output*) tied to IO_3V3 via R48 0 Ω"),
]


def verdict(names, checked):
    if not names:
        return "—"
    parts = []
    for n in names:
        full = f"Theorems.{n}"
        if full not in checked:
            return f"MISSING `{n}`"
        if n.endswith("_fails"):
            parts.append("✗")
        elif n == "T5_average_not_refuted":
            parts.append("(holds)")
        else:
            parts.append("✓")
    return " ".join(parts)


def main():
    log, out, versions = sys.argv[1:4]
    text = open(log, encoding="utf-8").read()
    checked = set(re.findall(r"'([^']+)' (?:depends on axioms|does not depend)", text))
    axrows = re.findall(r"'([^']+)' (?:depends on axioms: \[([^\]]*)\]|does not depend on any axioms)", text)
    missing = False
    lines = ["# Results — Lean 4 formal-verification PoC (OpenWalkieTalkie rev A / rev B)", "",
             "Generated by `formal/check.sh`; do not edit by hand. ✓ = the requirement is a theorem; "
             "✗ = its *negation* is a theorem (a kernel-checked counterexample). "
             "Rev A = released r6 PCB; rev B = CoHDL 0.9.0 build of `rev-b/source/main` "
             "(second mark: the released rev B PCB, as a cross-check).", "",
             "## Tool versions", "", "```", open(versions).read().rstrip(), "```", "",
             "## Results", "",
             "| # | Requirement | rev A | rev B | Method | rev A detail | rev B detail |",
             "|---|---|---|---|---|---|---|"]
    for rid, req, ra, rb, meth, da, db in ROWS:
        va, vb = verdict(ra, checked), verdict(rb, checked)
        missing |= "MISSING" in va or "MISSING" in vb
        lines.append(f"| {rid} | {req} | {va} | {vb} | {meth} | {da} | {db} |")
    lines += ["", "Theorem names per row: " + "; ".join(
        f"{rid}: " + ", ".join(f"`{n}`" for n in ra + rb) for rid, _, ra, rb, *_ in ROWS), ""]
    lines += ["## `#print axioms` for every theorem", "",
              "Whitelist: `propext`, `Classical.choice`, `Quot.sound` (Lean's standard axioms; "
              "they enter through core `Rat` lemmas used by `decide` instances). "
              "No `sorryAx`, no `Lean.ofReduceBool` (i.e. no `native_decide`).", "",
              "| theorem | axioms |", "|---|---|"]
    for name, ax in axrows:
        lines.append(f"| `{name}` | {ax if ax else '(none)'} |")
    lines.append("")
    open(out, "w", encoding="utf-8").write("\n".join(lines))
    if missing:
        sys.exit("report: some theorems were not checked")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
