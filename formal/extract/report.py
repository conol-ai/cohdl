#!/usr/bin/env python3
"""Write formal/results/report.md from the `#print axioms` log.

A row's verdict is taken from *which* theorem the kernel accepted: `Tn_revX`
(requirement proved) or `Tn_revX_fails` (negation proved). If neither name is in
the axioms log the row says MISSING and the script exits non-zero, so the report
can never claim a result the kernel did not check.

Source verdicts require the audited local and composed proofs, the arithmetic
domains and admission of the applicable prerequisites. The board policy also
reviews the charging witnesses and all sequence results.

usage: report.py AXIOMS_LOG OUT.md VERSIONS_TXT CLAUSES_META.json TIMINGS.txt AXIOMS_REQUESTS
"""
import sys
from pathlib import Path

# Both standalone entry points run with python3 -I.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from proof_evidence import automatic_summary, clause_verdicts, require_sequence_scope, sequence_verdict
from selected_parts import checked_json, current_report, path_report, selection_report
from evidence_report import evidence, publish, record_audit
from lean_audit import axioms_table, checked_axioms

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
     "K_ISET = 975 → 382.4 mA", "K_ISET = 975 → 975/3600 = 270.8 mA > 250 mA (actual R_ISET ≥ 3.9 kΩ including tolerance: `T1robust_of_bound`)"),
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


# Per-clause notes (numbers are the kernel-checked netlist terms / witnesses).
NOTES = {
    "U6.I_CHG": "well-defined: R_ISET = R37 = 3600 Ω ≠ 0",
    "U6.R_ISET_MIN": "R37 at −1% gives 3564 Ω",
    "U6.R_ISET_MAX": "R37 at +1% gives 3636 Ω",
    "U6.I_CHG_MAX": "the minimum fitted resistance is nonzero",
    "U6.iset_range": "the fitted range satisfies 590 ≤ 3564 ≤ 3636 ≤ 8900 Ω",
    "U6.charge_current": "USB500 charging scenario, assumes the programmed ceiling applies",
    "U6.ts_bias": "TI SLUS810N §8.5 (I_NTC 72…78 µA)",
    "power.usb_supply": "discharged at the use site: port VBUS is net USB_VBUS, = design `usb_vbus`",
    "power.iset_from_r_iset": "ISET → R37 → VSS matches the selected 3600 Ω and 1% grade",
    "power.charger_iset_range": "inlines U6 `iset_range`",
    "power.charge_rate": "890 / 3600 A = 247.2 mA ≤ 250 mA (T1)",
    "power.charge_rate_robust": "witness K_ISET = 975: 975 / 3600 A = 270.8 mA > 250 mA (T1r)",
    "power.charge_corner": "975 / 3564 A ≈ 273.57 mA > 250 mA (500 mAh)",
    "power.charge_hw006": "975 / 3564 A ≈ 273.57 mA > 225 mA (450 mAh)",
    "power.charge_current_bound": "the U6 guarantee implies −i(BAT) ≤ 975 / 3564 A ≈ 273.57 mA ≤ 275 mA",
    "design.usb_vbus": "environment assumption (USB 2.0 port)",
    "design.charge_current_0_5C": "cites `power.charge_rate`",
    "design.io_3v3_abs_max": "≤ 3.6 V from U7 feedback and the settled ideal divider. This does not establish the 3.3 V operating limit",
    "design.io_3v3_recommended": "At 500 mV feedback the divider permits 5941/1782 V ≈ 3.334 V > 3.3 V (T3-op)",
    "design.charge_rate_robust": "cites `power.charge_rate_robust` (refuted, same witness)",
    "design.charge_current_limit": "cites `power.charge_current_bound`",
}
# The 11 clauses of the round-2 rev-b copy (three were rewritten in round 3 to use
# the parameterised quantity: I_CHG, charge_current, charge_rate).
ROUND2 = {"U6.I_CHG", "U6.iset_range", "U6.charge_current", "U6.ts_bias", "power.usb_supply",
          "power.iset_from_r_iset", "power.charger_iset_range", "power.charge_rate",
          "design.usb_vbus", "design.charge_current_0_5C", "design.io_3v3_abs_max"}

# How the round-1 hand-stated theorems align with source clauses.
ALIGN = [
    ("symbols_*, sym_macro_ok, S_*", "—", "extraction sanity; not a design property, stays hand-stated"),
    ("Power_revA/revB/revBPcb", "power.iset_from_r_iset, power.charger_iset_range",
     "source clauses cover ISET and the ideal divider. Lean checks charger uniqueness, USB500 straps, IO divider wiring and IO-EN←SYS"),
    ("T1_revB(/Pcb), T1_revA_fails, witnesses", "power.charge_rate, design.charge_current_0_5C",
     "same arithmetic (890/R_ISET ≤ 250 mA); rev A is not built from source, so only rev B has the clause verdict"),
    ("T1robust_*_fails, T1robust_of_bound", "power.charge_rate_robust, design.charge_rate_robust",
     "the K_ISET band is now a source quantifier + parameterised quantity; refuted with the same witness K = 975"),
    ("T1_revB_hw006_fails", "power.charge_hw006",
     "the source case uses the same 225 mA target and includes both the IC and resistor corners"),
    ("T2_*", "seq power_up: touch_reset_determined (TOUCH_RESET only)",
     "T2 covers 7 control nets structurally; the sequence covers the one T7 models"),
    ("T3_*, T3_witness, T3_divider_parts", "design.io_3v3_abs_max",
     "the local RT6150BGQW guarantee and R42/R43 specifications give a conditional upper bound. Round 1 separately checks topology"),
    ("T3op_*", "design.io_3v3_recommended", "the settled model permits a violation of the stricter display IOVDD limit even at nominal feedback"),
    ("T4_*", "U6.ts_bias (trusted, partial)", "the NTC structure check is not expressible as a clause"),
    ("T5_*", "—", "load-budget refutation; needs per-mode load models, not a clause"),
    ("T6_*", "—", "firmware ↔ board pin map; outside CoHDL source"),
    ("T7_facts_*, T7_revB, T7_revA_fails, T7_revA_witness",
     "seq power_up: io_needs_sys, logic_needs_io, panel4v_needs_mcu, touch_drive_needs_mcu, touch_reset_low, touch_reset_determined",
     "same invariants, now stated in source and checked by SequenceCore (rev B ✓, rev A ✗ on the two TOUCH_RESET invariants)"),
    ("T7_seq_revB_fw, T7_seq_hw_only_fails", "seq power_up: panel4v_after_io (under fw_*), panel4v_after_logic_hw",
     "same firmware contract, now two `assume` lines in source"),
    ("T8_*", "—", "observation about a module output pin; not a clause"),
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


def check_charge_witnesses(data):
    """The review notes describe a particular ceiling, part and failing endpoint."""
    name = "path(U6.ISET,U6.VSS).resistance"
    selected = data["resistance_paths"].get(name)
    if selected != dict(nets=["power::CHG_ISET", "GND"], refs=["R37"], ohms="3600", tolerance_spec="R37.tolerance"):
        sys.exit("report: review the R37 programming path")
    grade = data["selected_specs"].get("R37.tolerance")
    if grade != dict(mpn="RC0402FR-073K6L", unit="Tolerance", value="1"):
        sys.exit("report: review the R37 selected grade")
    child, parent = "power.charge_rate_robust", "design.charge_rate_robust"
    rows = {c["id"]: c for c in data["clauses"]}
    for key, leaf, limit in ((child, child, "1/4"), (parent, child, "1/4"),
                             ("power.charge_corner", "power.charge_corner", "1/4"),
                             ("power.charge_hw006", "power.charge_hw006", "9/40")):
        fitted = leaf != child
        path = [key, leaf] if key != leaf else [key]
        expected = dict(conjunct=[], endpoints=["975"], lhs="325/1188" if fitted else "13/48",
                        op="le", rhs=limit)
        row = rows.get(key, {})
        origin = row.get("witness_source", {})
        binding = dict(clause=leaf, name="k", unit="Voltage", lo="797", hi="975", value="975")
        if (row.get("witness") != expected or set(row.get("guards", [])) != {"power.usb_supply", "power.io_divider"}
                or origin.get("clauses") != path
                or origin.get("quantities") != (["U6.I_CHG_MAX", "U6.R_ISET_MIN"] if fitted else ["U6.I_CHG"])
                or origin.get("specs") != (["R37.tolerance"] if fitted else [])
                or origin.get("span") != rows[leaf]["span"] or origin.get("bindings") != [binding]
                or origin.get("resistances") != [name] or origin.get("unit") != "Current"):
            sys.exit(f"report: review changed charging witness for {key}")


def check_display_witness(data):
    """Keep the regulated DC counterexample separate from the absolute maximum."""
    key = "design.io_3v3_recommended"
    row = next(c for c in data["clauses"] if c["id"] == key)
    origin = row.get("witness_source", {})
    if (row.get("witness") != dict(lhs="5941/1782", op="le", rhs="33/10", conjunct=[], endpoints=[])
            or row.get("sample_proof") != "ClauseCheck.RevB.auto.design_io_3v3_recommended_at_sample"
            or origin.get("span") != row["span"] or origin.get("clauses") != [key]
            or origin.get("unit") != "Voltage"
            or origin.get("readings") != [dict(unit="Voltage", net="IO_3V3", pins=[], value="5941/1782")]
            or origin.get("variation") != dict(field=["v", "IO_3V3"], original="33/10",
                                               proposed_by="design.regulated", rechecked=["design.regulated"],
                                               witnesses={})):
        sys.exit("report: review changed display operating witness")


def check_baseline(data):
    """Keep the reviewed claims and known failures visible across extraction changes."""
    required = {
        "U6.R_ISET_MIN", "U6.R_ISET_MAX", "U6.I_CHG_MAX",
        "U6.I_CHG", "U6.iset_range", "power.usb_supply", "power.io_divider",
        "power.iset_from_r_iset", "power.charger_iset_range", "power.charge_rate",
        "power.charge_current_bound", "power.io_parts", "power.io_upper",
        "design.charge_current_0_5C", "design.io_3v3_abs_max", "design.charge_current_limit",
    }
    trusted = {"U6.charge_current", "U6.ts_bias", "U7.reference", "U8.reference",
               "design.usb_vbus", "design.regulated"}
    refuted = {"design.charge_rate_robust", "power.charge_rate_robust", "power.charge_corner",
               "power.charge_hw006", "design.io_3v3_recommended"}
    verdicts = {c["id"]: c["verdict"] for c in data["clauses"]}
    if (not required <= verdicts.keys() or "unknown" in verdicts.values()
            or {k for k, v in verdicts.items() if v == "trusted"} != trusted
            or {k for k, v in verdicts.items() if v == "refuted"} != refuted):
        sys.exit("report: review changed source claims, assumptions or counterexamples")
    check_charge_witnesses(data)
    check_display_witness(data)
    for row in data["sequences"]:
        fails = row["id"] == "seq.power_up.panel4v_after_logic_hw" or (
            row["design"] == "revA" and row["id"] in
            {"seq.power_up.touch_reset_low", "seq.power_up.touch_reset_determined"})
        if row["verdict"] != ("refuted" if fails else "proved"):
            sys.exit(f"report: review changed sequence result {row['id']} on {row['design']}")


def main():
    log, out, versions, metaf, timings, requests = sys.argv[1:]
    meta = checked_json(Path(metaf).read_bytes(), metaf)
    axrows = checked_axioms(log, requests)
    checked = {name for name, _ in axrows}
    missing = False
    lines = ["# Results — Lean 4 formal verification of OpenWalkieTalkie, with CoHDL source clauses", "",
             "Generated by `formal/check.sh`; do not edit by hand. ✓ = the requirement is a theorem; "
             "✗ = its *negation* is a theorem (a kernel-checked counterexample). "
             "Rev A = released r6 PCB; rev B = CoHDL 0.9.0 build of `rev-b/source/main` "
             "(second mark: the released rev B PCB, as a cross-check).", "",
             "## Tool versions", "", "```", Path(versions).read_text().rstrip(), "```", "",
             "## Timing and counts", "", "```", Path(timings).read_text().rstrip(), "```", ""]
    nthm = len(set(n for n in checked if n.startswith("Theorems.")))
    ncl = len(set(n for n in checked if n.startswith("ClauseCheck.")))
    nseq = sum(n.startswith(("CohdlVerify.Seq.", "SequenceTests.", "WiringTests.")) for n in checked)
    lines += [f"Public theorems with source locations: **{len(checked)}** — {nthm} round-1 theorems (`Theorems.*`) "
              f"+ {ncl} clause-backend checks (`ClauseCheck.*`, including generated arithmetic domain proofs "
              "and type ascriptions for the hand proofs in `ClauseProofs.lean`) "
              f"+ {len(checked) - nthm - ncl - nseq} manual, model and binding checks "
              f"+ {nseq} shared sequence proofs and regression checks.", ""]
    data = {}
    lines += record_audit(data, meta, requests, [name for name, _ in axrows]) + [""]
    raw, eff = clause_verdicts(meta, checked)
    data.update(evidence(meta, checked, raw, eff, ("revB", "revBPcb", "revA")))
    publish(out, data)
    if "Feedback.programming_path" not in checked:
        sys.exit("report: missing fitted R37 programming range check")
    refs = {c["id"] for c in meta["clauses"] if c.get("attachment") and c["mpn"] == "RT6150BGQW"}
    feedback = {"Feedback.divider_parts", "Feedback.divider_model", "Feedback.reference_model",
                "Feedback.above_recommended", "Feedback.io_from_feedback", "Feedback.generated_corner",
                "Feedback.charge_limit_exceeded", "Feedback.device_limit_exceeded"}
    if (not {"U7.reference", "U8.reference"} <= refs or
            not feedback <= checked or eff.get("design.io_3v3_abs_max") != "proved"):
        sys.exit("report: missing RT6150BGQW feedback evidence")
    lines += selection_report(meta, checked, ("R42", "R43")) + [""]
    lines += current_report(meta, {"U6.charge_current": ("U6.BAT", "CELL"),
                                   "U6.ts_bias": ("U6.TS", "power::CELL_TEMPERATURE"),
                                   "power.charge_current_bound": ("U6.BAT", "CELL")}) + [""]
    paths = {
        "U6.ISET,U6.VSS": "R37", "U7.FB,GND": "R43", "U7.FB,IO_3V3": "R42",
    }
    lines += path_report(meta, checked, paths, graded=paths) + [""]
    lines += ["The U7 reference and ideal R42/R43 divider imply IO_3V3 ≤ 3.6 V. "
              "At 500 mV feedback, the generated point satisfies every trusted clause and the absolute "
              "limit but exceeds the recommended 3.3 V (`Feedback.generated_corner`). A second point "
              "at 505 mV feedback reaches 3.36 V (`Feedback.above_recommended`).", ""]
    counts = {}
    for c in meta["clauses"]:
        counts[eff[c["id"]]] = counts.get(eff[c["id"]], 0) + 1
    lines += ["## Source clauses (formal/poc/rev-b → contracts.json → Lean)", "",
              "Statements are generated from the clauses in CoHDL source (`Generated/ClausesRevB.lean`); "
              "proofs come from `ClauseProofs.lean` or are generated directly in `ClauseCheck.lean`. "
              "Verdicts: **proved** = the generated `Proved` "
              "(or `Defined`) obligation is a theorem and every clause it assumes is proved or trusted; "
              "**refuted** = a witness satisfies every admitted trusted clause and the enclosing input "
              "requirements while violating the claim. The trusted inputs must mention every observable "
              "in a refuted claim. **trusted** = a device `ensures` with a datasheet `#[source]`, or a "
              "design `requires` (environment); **unknown** = none of these. "
              "R = one of the 11 clauses of the round-2 copy.", "",
              "Totals: " + ", ".join(f"{k} {counts[k]}" for k in ("proved", "refuted", "trusted", "unknown") if k in counts)
              + f" (of {len(meta['clauses'])}).", "",
              automatic_summary(meta, eff), "",
              "The corresponding `composed.*` theorems apply the local proofs under `Flat` and check "
              "the inputs at each counterexample. The machine-readable results are in `results/evidence.json`.", "",
              "Four refutations concern one programming resistor. At 975 A·Ω the nominal subdesign "
              "and design claims share the witness 13/48 A > 1/4 A. With R37 at its −1% corner "
              "(3564 Ω), the checked 325/1188 A exceeds both 1/4 A and 9/40 A. The "
              "`witness_source` records link the comparisons to the graded ISET–VSS path.", "",
              "| clause | R | source | verdict | evidence | note |", "|---|---|---|---|---|---|"]
    pre = "ClauseCheck." + meta["ns"] + "."
    for c in meta["clauses"]:
        v = eff[c["id"]]
        if v == "trusted":
            ev = f"`#[source(\"{c['source']}\")]`" if c["source"] else "environment"
        elif v == "unknown":
            ev = c.get("reason") or ("blocked by " + ", ".join(c["blocked"]) if c.get("blocked") else "no theorem")
        else:
            suf = {"proved": "_defined" if c["obligation"] == "defined" else "_proved", "refuted": "_refuted"}[v]
            ev = f"`{pre}{'auto.' if c.get('automatic') else ''}{c['check']}{suf}`"
        lines.append(f"| `{c['id']}` ({c['kind']}) | {'R' if c['id'] in ROUND2 else ''} | `{c['text']}` · {c['where']} "
                     f"| **{v}** | {ev} | {NOTES.get(c['id'], '')} |")
    lines += ["", "Proof hypotheses and prerequisites for admitting device guarantees: " + "; ".join(
        f"`{c['id']}` ← " + (", ".join(f"`{d}`" for d in c["deps"]) or "—")
        for c in meta["clauses"] if c["deps"] or c["obligation"] == "proof"), ""]
    power_up = dict.fromkeys(("io_needs_sys", "logic_needs_io", "panel4v_needs_mcu",
                              "touch_drive_needs_mcu", "touch_reset_low", "touch_reset_determined",
                              "panel4v_after_logic_hw"), ())
    power_up["panel4v_after_io"] = ("fw_logic_first", "fw_hold_vci")
    require_sequence_scope(meta, "power_up", power_up)
    for sq in meta["sequences"]:
        designs = [("revB", "rev B (source)"), ("revBPcb", "rev B PCB"), ("revA", "rev A r6 PCB")]
        lines += [f"## Sequence `{sq['name']}` ({sq['where']})", "",
                  "The shared interpreter `SequenceCore.lean` checks each invariant over the generated model. "
                  "Undriven nets take their pull from each design's netlist. "
                  "✓ = holds in every reachable state (kernel-computed sparse certificate, "
                  "`Seq.closed_sound`). ✗ = an explicit trace of allowed events reaches a violating state "
                  "(`Seq.refute_of_trace`). The rev B (source) column is the clause verdict; the PCB columns "
                  "re-instantiate the same source model on the released boards.", "",
                  "| invariant | under | " + " | ".join(d[1] for d in designs) + " |",
                  "|---|---|" + "---|" * len(designs)]
        for inv in sq["invariants"]:
            cells = []
            for dsg, _ in designs:
                status, _ = sequence_verdict(checked, pre, sq, inv, dsg)
                missing |= status == "unknown"
                cells.append({"proved": "✓ proved", "refuted": "✗ refuted", "unknown": "unknown"}[status])
            lines.append(f"| `{inv['text']}` · {inv['where']} | {', '.join(inv['under']) or '—'} | " + " | ".join(cells) + " |")
        wc = []
        for dsg, label in designs:
            w = f"{pre}{('seq_' + sq['name'])}_wiring_{dsg}"
            wc.append(f"{label} {'✓' if w in checked else '—'}")
        lines += ["", "Pin-role check for the modeled supplies, active-high enables, outputs and GPIOs — "
                  + ", ".join(wc) + ". The role map checks U6 IN/BAT/OUT, U7 and U8 VIN/EN/VOUT, "
                  "U10 pads 1/3/6 and U5 VCC/PA10/PA11/PA44. "
                  "Electrical behavior and timing remain model assumptions.", ""]
    cons = pre + "consistent"
    lines += [f"Trusted clauses jointly satisfiable (`Consistent`): {'✓' if cons in checked else 'MISSING'}.", ""]
    missing |= cons not in checked
    lines += ["## Round-1 theorems ↔ source clauses", "",
              "| round-1 theorems | source clause(s) | relation |", "|---|---|---|"]
    for a, b, c in ALIGN:
        lines.append(f"| {a} | {b} | {c} |")
    lines += ["", "## Round-1 results (hand-stated requirements, unchanged)", "",
             "| # | Requirement | rev A | rev B | Method | rev A detail | rev B detail |",
             "|---|---|---|---|---|---|---|"]
    for rid, req, ra, rb, meth, da, db in ROWS:
        va, vb = verdict(ra, checked), verdict(rb, checked)
        missing |= "MISSING" in va or "MISSING" in vb
        lines.append(f"| {rid} | {req} | {va} | {vb} | {meth} | {da} | {db} |")
    lines += ["", "Theorem names per row: " + "; ".join(
        f"{rid}: " + ", ".join(f"`{n}`" for n in ra + rb) for rid, _, ra, rb, *_ in ROWS), ""]
    lines += ["## `#print axioms` for public theorem declarations with source locations", "",
              "Whitelist: `propext`, `Classical.choice`, `Quot.sound` (Lean's standard axioms; "
              "they enter through core `Rat` lemmas used by `decide` instances). "
              "No `sorryAx`, no `Lean.ofReduceBool` (i.e. no `native_decide`).", "",
              axioms_table(axrows), ""]
    Path(out).write_text("\n".join(lines), encoding="utf-8")
    if missing:
        sys.exit("report: some theorems were not checked")
    check_baseline(data)
    publish(out, data, passed=True)
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
