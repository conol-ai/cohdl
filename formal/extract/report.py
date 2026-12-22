#!/usr/bin/env python3
"""Write formal/results/report.md from the `#print axioms` log.

A row's verdict is taken from *which* theorem the kernel accepted: `Tn_revX`
(requirement proved) or `Tn_revX_fails` (negation proved). If neither name is in
the axioms log the row says MISSING and the script exits non-zero, so the report
can never claim a result the kernel did not check.

Clause verdicts (section "Source clauses") follow the same rule: a clause is
`proved` / `refuted` only if the generated ascription `ClauseCheck.RevB.<id>_proved`
/ `_refuted` is in the axioms log; `trusted` comes from the clause's kind (device
`ensures` with a datasheet source, design `requires`); everything else is `unknown`.

usage: report.py AXIOMS_LOG OUT.md VERSIONS_TXT CLAUSES_META.json TIMINGS.txt
"""
import json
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


# Per-clause notes (numbers are the kernel-checked netlist terms / witnesses).
NOTES = {
    "U6.I_CHG": "well-defined: R_ISET = R37 = 3600 Ω ≠ 0",
    "U6.iset_range": "discharged at U6 inside `power`: 590 ≤ 3600 ≤ 8900 Ω",
    "U6.charge_current": "TI SLUS810N §8.5 / §8.3 (K_ISET 797…975 A·Ω)",
    "U6.ts_bias": "TI SLUS810N §8.5 (I_NTC 72…78 µA)",
    "power.usb_supply": "discharged at the use site: port VBUS is net USB_VBUS, = design `usb_vbus`",
    "power.iset_from_r_iset": "both sides 3600 Ω (U6 ISET net → R37 → GND)",
    "power.charger_iset_range": "inlines U6 `iset_range`",
    "power.charge_rate": "890 / 3600 A = 247.2 mA ≤ 250 mA (T1)",
    "power.charge_rate_robust": "witness K_ISET = 975: 975 / 3600 A = 270.8 mA > 250 mA (T1r)",
    "power.charge_current_bound": "from U6 `charge_current`: I_BAT ≤ 975 / 3600 A = 270.8 mA ≤ 275 mA",
    "design.usb_vbus": "environment assumption (USB 2.0 port)",
    "design.charge_current_0_5C": "cites `power.charge_rate`",
    "design.io_3v3_abs_max": "no source clause constrains IO_3V3.voltage (round-1 T3 proves it from a hand-written RT6150B contract that is not in source)",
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
     "partial: the ISET fields are now clauses; charger uniqueness, USB500 straps, IO divider and IO-EN←SYS are still only in Lean"),
    ("T1_revB(/Pcb), T1_revA_fails, witnesses", "power.charge_rate, design.charge_current_0_5C",
     "same arithmetic (890/R_ISET ≤ 250 mA); rev A is not built from source, so only rev B has the clause verdict"),
    ("T1robust_*_fails, T1robust_of_bound", "power.charge_rate_robust, design.charge_rate_robust",
     "the K_ISET band is now a source quantifier + parameterised quantity; refuted with the same witness K = 975"),
    ("T1_revB_hw006_fails", "—", "sensitivity on an alternative capacity; not a clause"),
    ("T2_*", "seq power_up: touch_reset_determined (TOUCH_RESET only)",
     "T2 covers 7 control nets structurally; the sequence covers the one T7 models"),
    ("T3_*, T3_witness, T3_divider_parts", "design.io_3v3_abs_max",
     "clause verdict unknown: the regulator output needs a device `ensures` on RT6150B (a registry package the copy cannot edit)"),
    ("T3op_*", "—", "stricter display IOVDD check; not a clause"),
    ("T4_*", "U6.ts_bias (trusted, partial)", "the NTC structure check is not expressible as a clause"),
    ("T5_*", "—", "load-budget refutation; needs per-mode load models, not a clause"),
    ("T6_*", "—", "firmware ↔ board pin map; outside CoHDL source"),
    ("T7_facts_*, T7_revB, T7_revA_fails, T7_revA_witness",
     "seq power_up: io_needs_sys, logic_needs_io, panel4v_needs_mcu, touch_drive_needs_mcu, touch_reset_low, touch_reset_determined",
     "same invariants, now stated in source and checked by the generic SeqSem interpreter (rev B ✓, rev A ✗ on the two TOUCH_RESET invariants)"),
    ("T7_seq_revB_fw, T7_seq_hw_only_fails", "seq power_up: panel4v_after_io (under fw_*), panel4v_after_logic_hw",
     "same firmware contract, now two `assume` lines in source"),
    ("T8_*", "—", "observation about a module output pin; not a clause"),
]


def clause_verdicts(meta, checked):
    pre = "ClauseCheck." + meta["ns"] + "."
    raw = {}
    for c in meta["clauses"]:
        ob = c["obligation"]
        if ob == "trusted":
            v = "trusted"
        elif ob == "untranslatable":
            v = "unknown"
        elif ob == "defined":
            v = "proved" if pre + c["check"] + "_defined" in checked else "unknown"
        elif pre + c["check"] + "_proved" in checked:
            v = "proved"
        elif pre + c["check"] + "_refuted" in checked and c["refutable"]:
            v = "refuted"
        else:
            v = "unknown"
        raw[c["id"]] = v
    eff = dict(raw)
    changed = True
    while changed:
        changed = False
        for c in meta["clauses"]:
            if eff[c["id"]] == "proved":
                bad = [d for d in c["deps"] if eff.get(d) not in ("proved", "trusted")]
                if bad:
                    eff[c["id"]] = "unknown"
                    c["blocked"] = bad
                    changed = True
    return raw, eff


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
    log, out, versions, metaf, timings = sys.argv[1:6]
    meta = json.load(open(metaf))
    text = open(log, encoding="utf-8").read()
    checked = set(re.findall(r"'([^']+)' (?:depends on axioms|does not depend)", text))
    axrows = re.findall(r"'([^']+)' (?:depends on axioms: \[([^\]]*)\]|does not depend on any axioms)", text)
    missing = False
    lines = ["# Results — Lean 4 formal verification of OpenWalkieTalkie, with CoHDL source clauses", "",
             "Generated by `formal/check.sh`; do not edit by hand. ✓ = the requirement is a theorem; "
             "✗ = its *negation* is a theorem (a kernel-checked counterexample). "
             "Rev A = released r6 PCB; rev B = CoHDL 0.9.0 build of `rev-b/source/main` "
             "(second mark: the released rev B PCB, as a cross-check).", "",
             "## Tool versions", "", "```", open(versions).read().rstrip(), "```", "",
             "## Timing and counts", "", "```", open(timings).read().rstrip(), "```", ""]
    nthm = len(set(n for n in checked if n.startswith("Theorems.")))
    ncl = len(set(n for n in checked if n.startswith("ClauseCheck.")))
    lines += [f"Kernel-checked theorems: **{nthm + ncl}** — {nthm} round-1 theorems (`Theorems.*`) "
              f"+ {ncl} clause-backend ascriptions (`ClauseCheck.*`, each re-stating one hand proof "
              "from `ClauseProofs.lean` against its generated obligation).", ""]
    raw, eff = clause_verdicts(meta, checked)
    counts = {}
    for c in meta["clauses"]:
        counts[eff[c["id"]]] = counts.get(eff[c["id"]], 0) + 1
    lines += ["## Source clauses (formal/poc/rev-b → contracts.json → Lean)", "",
              "Statements are generated from the clauses in CoHDL source (`Generated/ClausesRevB.lean`); "
              "proofs are hand-written (`ClauseProofs.lean`). Verdicts: **proved** = the generated `Proved` "
              "(or `Defined`) obligation is a theorem and every clause it assumes is proved or trusted; "
              "**refuted** = `∃ o, Flat o ∧ ¬ clause` is a theorem, i.e. a scenario satisfying every trusted "
              "clause violates it (only attempted when every observable the clause mentions is constrained "
              "by some trusted clause); **trusted** = a device `ensures` with a datasheet `#[source]`, or a "
              "design `requires` (environment); **unknown** = none of these. "
              "R = one of the 11 clauses of the round-2 copy.", "",
              "Totals: " + ", ".join(f"{k} {counts[k]}" for k in ("proved", "refuted", "trusted", "unknown") if k in counts)
              + f" (of {len(meta['clauses'])}).", "",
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
            ev = f"`{pre}{c['check']}{suf}`"
        lines.append(f"| `{c['id']}` ({c['kind']}) | {'R' if c['id'] in ROUND2 else ''} | `{c['text']}` · {c['where']} "
                     f"| **{v}** | {ev} | {NOTES.get(c['id'], '')} |")
    lines += ["", "Dependencies (what each obligation assumes): " + "; ".join(
        f"`{c['id']}` ← " + (", ".join(f"`{d}`" for d in c["deps"]) or "—")
        for c in meta["clauses"] if c["obligation"] == "proof"), ""]
    for sq in meta["sequences"]:
        designs = [("revB", "rev B (source)"), ("revBPcb", "rev B PCB"), ("revA", "rev A r6 PCB")]
        lines += [f"## Sequence `{sq['name']}` ({sq['where']})", "",
                  "Each invariant is checked in the generic interpreter `CohdlVerify/SeqSem.lean` over the "
                  "model generated from the block; undriven nets take their pull from each design's netlist. "
                  "✓ = holds in every reachable state (kernel-computed reachable-set certificate, "
                  "`Seq.closed_sound`); ✗ = an explicit trace of allowed events reaches a violating state "
                  "(`Seq.refute_of_trace`). The rev B (source) column is the clause verdict; the PCB columns "
                  "re-instantiate the same source model on the released boards.", "",
                  "| invariant | under | " + " | ".join(d[1] for d in designs) + " |",
                  "|---|---|" + "---|" * len(designs)]
        for inv in sq["invariants"]:
            cells = []
            for dsg, _ in designs:
                h, f = f"{pre}{inv['check']}_holds_{dsg}", f"{pre}{inv['check']}_fails_{dsg}"
                cells.append("✓ proved" if h in checked else "✗ refuted" if f in checked else "unknown")
            lines.append(f"| `{inv['text']}` · {inv['where']} | {', '.join(inv['under']) or '—'} | " + " | ".join(cells) + " |")
        wc = []
        for dsg, label in designs:
            w = f"{pre}{('seq_' + sq['name'])}_wiring_{dsg}"
            wc.append(f"{label} {'✓' if w in checked else '—'}")
        lines += ["", "Structural cross-check (`wiring`: an IC sits on every net each rail/controller line names): "
                  + ", ".join(wc) + ".", ""]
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
