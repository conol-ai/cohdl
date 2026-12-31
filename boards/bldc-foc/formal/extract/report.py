"""Fail closed on missing proofs, missing device contracts or changes in scope."""
import re
import sys
from collections import Counter
from pathlib import Path

# Both standalone entry points run with python3 -I.
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "formal"))
from proof_evidence import automatic_summary, clause_verdicts, require_sequence_scope, sequence_verdict
from selected_parts import checked_json, current_report, path_report, selection_report
from evidence_report import evidence, publish, record_audit
from lean_audit import axioms_table, checked_axioms


# Coverage is a review index. Proof dependencies are taken from the translator.
BRIDGE = "phase_u phase_v phase_w"
PATHS = {
    "U1.CANH,U1.CANL": "R2", "U2.PB1,ARM": "R36", "ARM,GND": "R1", "U3.CS,VDD": "R5", "U3.ALERT,VDD": "R6",
    "U4.FB,VDRV": "R12", "U4.FB,GND": "R8", "U4.RON,U4.GND": "R11",
    "U6.INP,U6.INM": "R20", "U8.INP,U8.INM": "R26", "U10.INP,U10.INM": "R32",
    **{f"U{i}.EN,U{i}.VSS": "R1" for i in (7, 9, 11)},
    "LINK,DIV,MON": "R3 R4", "LINK,DIV": "R3", "DIV,MON": "R4", "MON,GND": "R7", "TEMP,VDD": "R14",
    "LINK,STACK_H": "R33", "STACK_H,STACK_L": "R34", "STACK_L,GND": "R35",
}
GRADED = {
    "LINK,DIV", "DIV,MON", "MON,GND", "LINK,STACK_H", "STACK_H,STACK_L", "STACK_L,GND",
    "U4.FB,VDRV", "U4.FB,GND", "ARM,GND", "U2.PB1,ARM",
    "U6.INP,U6.INM", "U8.INP,U8.INM", "U10.INP,U10.INM",
}
CHECKS = {
    1: "input supplies", 2: "input " + BRIDGE, 3: "input " + BRIDGE,
    4: "control supplies " + BRIDGE, 5: "control " + BRIDGE,
    6: "control supplies " + BRIDGE, 7: "control supplies position", 8: "control supplies can",
    9: "control supplies", 10: "input diagnostics control supplies " + BRIDGE,
    11: "input " + BRIDGE,
}
LINKS = {
    "U1": "8 9", "U2": "4 5 6 7 8 9 10", "U3": "7 9", "U4": "1 4 9 10",
    "U5": "9", "D1": "8", "D2": "1 2 3 10 11", "D3": "1 10", "D4": "1 10", "D5": "1 10",
    **{f"Q{i}": "1 2 3 4 5 10 11" for i in range(1, 7)},
    **{f"U{i}": "6 9 11" for i in (6, 8, 10)},
    **{f"U{i}": "1 4 5 9 10" for i in (7, 9, 11)},
}


def require(ok, reason):
    if not ok:
        sys.exit(reason)


# Review index by source declaration. Match against schema-2 literals so that
# a rating change needs a new review even when the inequality still holds.
# Device clauses supply their own citations. Other entries cite the source here.
INPUTS = {
    "Block.blocking": ("150V 60A 135C 1.05V", "VRRM, package IF(AV) at case temperature under half-duty test, pulsed VF"),
    "Bus.fd": ("5MHz", "CAN FD speed grade in Mbit/s"),
    "Bus.supply": ("3V 3.6V", "Common supply window used on VCC and VIO"),
    "Bus.dominant": ("60mA", "Dominant supply current ceiling"),
    "CanGuard.normal": ("24V", "Bus ESD working voltage magnitude"),
    "Cpu.supply": ("1.71V 3.6V", "MCU supply endpoints"),
    "Cpu.released": ("150nA", "PB1 input leakage magnitude in either direction"),
    "Driver.drive": ("10V 17.5V 600V 620V 0.4V 2.4V 0.7V", "VBS minimum, VDD ceiling, VS, VB absolute, MCU output loss / low level, rising and disable thresholds"),
    "Driver.supply": ("10V 17.5V", "Gate driver VDD endpoints"),
    "Fet.stress": ("10V 100V 20V 150A 0.0027ohm", "Enhancement test VGS, VDS, absolute VGS, package ID, maximum RDS(on) at 25 °C"),
    "HighBuck.timing": ("100kohm 15V 100V", "Example RON and input floor, VIN ceiling"),
    "HighBuck.installed": ("15V 100V 1A", "Installed input, transient and output current limits"),
    "HighBuck.reference": ("1.181V 1.218V", "Falling feedback reference endpoints"),
    "LowBuck.supply": ("3V 17V", "VIN endpoints"),
    "LowBuck.installed": ("1A", "Output current rating"),
    "LowBuck.initial": ("3.1845V 3.432V", "Initial output endpoints derived from 3.3 V with −3.5% and +4%"),
    "Rotor.spi": ("10MHz", "SPI ceiling"),
    "HV.grade": ("2.2uF 10%", "HV bypass nominal capacitance and tolerance"),
    "LV.grade": ("22uF 10%", "LV bypass nominal capacitance and tolerance"),
    "LinkCap.grade": ("470uF 20%", "Polarized DC link capacitance and tolerance"),
    "passive::C_10u_25V_X5R_0805.grade": ("10uF 10%", "U5 input capacitor nominal capacitance and tolerance"),
    "passive::C_1n_50V_C0G_0603.grade": ("1nF 5%", "ARM and analog filters"),
    "passive::C_100n_10V_X5R_0402.grade": ("100nF 10%", "Logic decoupling, reset and temperature filters"),
    "passive::C_2n2_50V_X7R_0603.grade": ("2.2nF 10%", "Buck bootstrap"),
    "passive::C_3n3_50V_X7R_0603.grade": ("3.3nF 10%", "Buck ripple injection"),
    "passive::C_56p_50V_C0G_0603.grade": ("56pF 5%", "Buck feedback filtering"),
    "passive::C_1u_10V_X5R_0603.grade": ("1uF 10%", "Logic bypass"),
    "passive::C_4u7_10V_X5R_0603.grade": ("4.7uF 10%", "Logic bulk bypass"),
    "passive::C_15p_25V_C0G_0402.grade": ("15pF 5%", "Crystal load"),
    "passive::C_1n_50V_X7R_0603.grade": ("1nF 10%", "Driver bootstrap bypass"),
    "passive::C_1n_50V_X7R_0402.grade": ("1nF 10%", "Driver supply bypass"),
    "Rotor.supply": ("2.3V 5.5V", "Hall sensor supply endpoints"),
    "Sense.supply": ("2.7V 5.5V", "Current sense supply endpoints"),
    "Leg.shunt_budget": ("0.2V", "Negative common-mode limit magnitude", "TI SBOS793H §§6.3, 7.3.5"),
    "Surge.standby": ("35A 85C 600nA", "Pulse test current, leakage test ambient and maximum leakage"),
    "Surge.standoff": ("33V", "Reverse stand-off", "TI TVS3300 §7.4"),
    "Surge.clamp": ("40V", "Positive 35 A clamp, 27 °C unbiased", "TI TVS3300 §7.6"),
    "LowSurge.standby": ("35A 85C 220nA", "Pulse test current, leakage test ambient and maximum leakage"),
    "LowSurge.standoff": ("5V", "Reverse stand-off", "TI TVS0500 §7.4"),
    "LowSurge.clamp": ("9.5V", "Positive 35 A clamp, 125 °C prebiased to stand-off", "TI TVS0500 §7.6"),
    "Leg.dissipation": ("9W", "Shunt rating subject to terminal temperature", "Vishay 30176 pp.1–2"),
    "FocDrive.hot_r": ("0.0027ohm", "Cold RDS(on) at VGS 10 V, ID 100 A", "TI SLPS485C §4.1"),
    "FocDrive.R1_bus": ("15V", "12 V buck application input floor", "TI SNVSAU4D fig.7-1"),
    "FocDrive.arm_release": ("0.7V", "EN falling threshold at the stated test conditions", "Infineon 2EDL23 v2.9 table 5"),
    "FocDrive.arm_drive": ("100uA", "Assumed load per EN input, three drivers", "Board specification, ARM load model"),
    "FocDrive.arm_fault": ("8mA 70ohm 0.7V", "GPIO test current, assumed fault resistance and EN threshold", "ST DS12589 table 54, board fault model, Infineon 2EDL23 v2.9 table 5"),
    "FocDrive.R5_blanking": ("440ns 210ns", "Maximum turn-off and minimum turn-on propagation", "Infineon 2EDL23 v2.9 table 6, MOSFET rows"),
    "FocDrive.R9_supplies": ("1A", "Gate buck output rating", "TI SNVSAU4D p.1"),
    "FocDrive.R10_protection": ("115V", "Fuse DC voltage rating", "Littelfuse 881 pp.1,3"),
    "FocDrive.fet_junction": ("0.4C", "FET junction-to-case rise per watt", "TI SLPS485C §4.2"),
    "FocDrive.diode_junction": ("1C", "Diode junction-to-case rise per watt", "ST STPS60150C table 2"),
    "FocDrive.R11_thermal": ("175C", "Both junction maxima",
                            "TI SLPS485C p.1 and §4.2, ST STPS60150C tables 1–2"),
}


def trusted_inputs(meta):
    groups = {}
    for c in meta["clauses"] + meta["quantities"]:
        key = c["declaration"]
        if c.get("external"):
            # A single catalog device can have a different grade for
            # each ordering code, even with a common clause name.
            key = c["attachment"] + "." + c["id"].rsplit(".", 1)[-1]
        # Board quantities set the operating envelope. The cold resistance
        # inside hot_r is a component datum. Unit factors and zeros are math.
        if c["kind"] == "quantity" and c["scope_kind"] == "design" and key != "FocDrive.hot_r":
            continue
        literals = set(c["literals"]) - {"100%", "0V", "0A", "1W"}
        if not literals and not c["source"]:
            continue
        require(key in INPUTS, "unclassified trusted input " + key)
        require(literals == set(INPUTS[key][0].split()), "review changed datasheet inputs for " + key)
        groups.setdefault(key, []).append(c)
    require(groups.keys() == INPUTS.keys(), "missing trusted inputs " + str(INPUTS.keys() - groups.keys()))
    lines = ["## Trusted inputs", "",
             "Each row groups one source declaration across its instances. A row can contain several constants.",
             "The four observation hypotheses also appear here. The remaining transcriptions enter expressions directly.",
             "The kernel checks neither datasheet accuracy nor applicability of the test conditions.",
             "See the [specification](../../docs/spec.md) for datasheet links, operating assumptions and qualification targets.",
             "", "| Used in | Cited values | Meaning | Source |", "|---|---|---|---|"]
    for key, (values, meaning, *citation) in INPUTS.items():
        group = groups[key]
        source = group[0]["source"] or next(iter(citation), None)
        require(source, "missing citation for " + key)
        names = ", ".join(c["id"] for c in group)
        lines.append(f"| {names} | {', '.join(values.split())} | {meaning} | {source} |")
    return lines


def resistance_reads(meta, checked):
    lines = ["## Netlist resistance reads", "",
             "These clauses read fitted values by part or by an explicit path through pins, ports and nets.",
             "R10 reads grading and monitor dividers and the temperature pull. The leg checks read gate and shunt resistances. Other reads include RON, the feedback divider, CAN termination, pull-ups and the ARM pull-down and series limiter. Wiring checks separately verify selected MPNs and pads.",
             "", "| Clause | Fitted part or pin and resistance in Ω |", "|---|---|"]
    for c in meta["clauses"] + meta["quantities"]:
        terms = []
        for name, ohms in c["resistances"].items():
            require(f"Clauses.Drive.t.«{name}».eq" in checked, "missing resistance audit " + name)
            terms.append(f"{name.removesuffix('.resistance')} = {ohms}")
        if terms:
            lines.append(f"| {c['id']} | {', '.join(terms)} |")
    return lines


def power_path(clauses, checked):
    for theorem in ("divider_model", "gate_path", "logic_path", "consumers", "release_corner", "capacitor_ratings",
                    "missing_rail", "excessive_rail", "missing_logic", "excessive_logic"):
        require("PowerPath." + theorem in checked, "missing power-path proof " + theorem)
    by_id = {c["id"]: c for c in clauses}
    expected = {
        "U4.timing": ("rails.feedback_path", {"U4.VIN": "LINK", "U4.EN": "LINK"}),
        "U4.reference": ("U4.timing", {"U4.FB": "rails::FB"}),
        "U5.supply": ("rails.gate", {"U5.VIN": "VDRV", "U5.EN": "VDRV"}),
        "U5.initial": ("U5.supply", {"U5.VOS": "VDD"}),
        "U2.supply": ("rails.logic", {"U2.VDD": "VDD", "U2.VDDA": "VDD"}),
        "U1.supply": ("comm.powered", {"U1.VCC": "VDD", "U1.VIO": "VDD"}),
        "U3.supply": ("encoder.powered", {"U3.VCC": "VDD"}),
        "U6.supply": ("u.logic_powered", {"U6.VS": "VDD"}),
        "U8.supply": ("v.logic_powered", {"U8.VS": "VDD"}),
        "U10.supply": ("w.logic_powered", {"U10.VS": "VDD"}),
        "U7.supply": ("u.powered", {"U7.VDD": "VDRV"}),
        "U9.supply": ("v.powered", {"U9.VDD": "VDRV"}),
        "U11.supply": ("w.powered", {"U11.VDD": "VDRV"}),
    }
    lines = ["## Regulated supply path", "",
             "The environment assumption `design.regulated` supplies the LINK range and an ideal DC divider relation.",
             "`PowerPath.divider_model` checks its exact form with 453 kΩ, 49.9 kΩ and ±1% tolerance.",
             "With U4 feedback in range, `PowerPath.gate_path` proves VDRV in 11.5–12.7 V, U5 input compliance and R4.",
             "Adding U5 initial accuracy, `PowerPath.logic_path` proves VDD in 3.15–3.45 V, U2 supply compliance and R9.",
             "`PowerPath.consumers` propagates VDD to all three amplifiers, the encoder and CAN. R6 and R7 follow, and R8 additionally assumes the CAN load bound.",
             "These proofs do not assume the powered sample or the target voltage windows.",
             "At 0 V and 12 V on VDD the logic regulator guarantee and all six logic consumer supply checks fail.",
             "At 0 V and 18 V on VDRV, the same sample feedback still meets U4's range while U5 and all three drivers fail.",
             "These are negative controls outside regulated operation. Ripple, bias, transient response and startup need separate checks.",
             "", "| Clause | Pin bindings | Required input |", "|---|---|---|"]
    for name, (dep, pins) in expected.items():
        c = by_id.get(name)
        require(c and c["voltage_pins"] == pins and dep in c["deps"], "changed power path " + name)
        nets = ", ".join(f"{p} → {n}" for p, n in pins.items())
        lines.append(f"| {name} | {nets} | {dep} |")
    for phase in ("u", "v", "w"):
        require("rails.gate" in by_id[phase + ".powered"]["deps"], "missing provider for " + phase)
    for load in ("comm.powered", "encoder.powered", "u.logic_powered", "v.logic_powered", "w.logic_powered"):
        require(by_id[load]["deps"] == ["rails.logic"], "missing logic provider for " + load)
    return lines


def main(meta_file, log, requested, compiler, lean, dest):
    meta = checked_json(Path(meta_file).read_bytes(), meta_file)
    rows = checked_axioms(log, requested)
    axioms = axioms_table(rows)
    audit_rows = [name for name, _ in rows]
    checked = set(audit_rows)
    pre = "ClauseCheck.Drive."
    require(pre + "consistent" in checked, "missing consistency proof")
    for key in ["symbols", "unique", "connected", "single_net"]:
        require("Theorems." + key in checked, "missing sanity proof " + key)
    data = {}
    audit = record_audit(data, meta, requested, audit_rows)
    raw, eff = clause_verdicts(meta, checked)
    data.update(evidence(meta, checked, raw, eff, ("drive",)))
    publish(dest, data)
    clauses = meta["clauses"]
    require(len(eff) == len(clauses), "duplicate clause IDs")
    reqs = {}
    devices = meta["semiconductors"]
    require(devices.keys() == LINKS.keys(), "update coverage for fitted semiconductors")
    environment = [c for c in clauses if c["scope_kind"] == "design" and c["kind"] == "requires"]
    require(len(environment) == 1 and environment[0]["id"] == "design.regulated"
            and environment[0]["references"] == ["rails.feedback_path"]
            and eff["design.regulated"] == "trusted", "review the operating assumptions")
    for c in clauses:
        if c["obligation"] == "trusted" and c["scope_kind"] != "design":
            require(c["scope_kind"] == "device" and c["kind"] == "ensures" and c["source"],
                    "missing datasheet " + c["id"])
        if c["kind"] == "theorem":
            i = int(re.match(r"design.R(\d+)_", c["id"])[1])
            require(i not in reqs, "duplicate requirement")
            reqs[i] = c
    require(reqs.keys() == CHECKS.keys(), "missing requirement")
    limits = {q["id"] for q in meta["quantities"] if q["scope_kind"] == "design"}
    # Follow explicit source references, independently of available hypotheses.
    refs = {c["id"]: c["references"] for c in clauses}
    def reachable(key):
        found = set()
        pending = [key]
        while pending:
            name = pending.pop()
            if name not in found:
                found.add(name)
                pending.extend(refs.get(name, []))
        return found
    uses = {i: reachable(c["id"]) for i, c in reqs.items()}
    require({"design.arm_path", "design.arm_drive"} <= uses[4], "R4 must check the ARM drive path")
    require({"design.arm_path", "design.arm_drive", "design.arm_release", "design.arm_fault"} <= uses[5],
            "R5 must check the released, driven and faulted ARM cases")
    require(all(f"{r}.{field}" in meta["selected_specs"] for r in ("R1", "R36")
                for field in ("tolerance", "power_rating")), "missing ARM resistor specifications")
    counts = Counter(eff.values())
    summary = (f"{counts['proved']} proved conditional on cited datasheet inputs and design assumptions, "
               f"{counts['trusted']} trusted inputs ({counts['trusted'] - 1} device guarantees and one environment assumption), "
               f"{counts['refuted']} refuted, {counts['unknown']} unknown")
    lines = ["# FocDrive verification", "", "Generated by `formal/check.sh` from the kernel axioms log.",
             "", f"{len(clauses)} instantiated propositions. **{summary}**.",
             f"The {len(INPUTS)} trusted input rows below include the observation clauses and the ratings embedded in arithmetic.",
             f"{len(meta['quantities'])} quantity definitions and two startup invariants are counted separately.",
             "", automatic_summary(meta, eff),
             "", "The kernel checks each application of local hypotheses under `Flat` in the `composed.*` theorems. "
             "The machine-readable results are in `results/evidence.json`.",
             "", "All eleven ICs have pin voltage checks. Selected part contracts carry board-specific operating budgets. The model supplies no measured or simulated voltages.",
             "The netlist supplies nominal resistances and capacitances. Tolerances and voltage ratings come from the selected parts. Voltage and current observations are variables constrained by hypotheses.",
             "", f"{len(checked)} public theorems with source locations. The observation hypotheses have a powered witness at 48 V input and 50 mA CAN load (`ClauseCheck.Drive.consistent`).",
             "", *audit,
             "", *power_path(clauses, checked), "",
             *current_report(meta, {"U1.dominant": ("U1.VCC", "VDD"), "comm.end_node": ("U1.VCC", "VDD"),
                                    "U2.released": ("U2.PB1", "ARM_CMD"), "design.arm_release": ("U2.PB1", "ARM_CMD")}),
             "", *trusted_inputs(meta), "",
             "## Requirements", "",
             "**R5** checks separate DC cases. At 150 nA sourced by PB1 the nominal 10 kΩ pull gives 1.5 mV.",
             "`PowerPath.release_corner` proves 1.515 mV at +1%, above the nominal budget and below 0.7 V.",
             "This isolates PB1 leakage. The driven case assumes three 100 µA loads. The fault case checks a hard short and a 70 Ω clamp.",
             "The model omits transients, other leakage sources and restart behavior.", "",
             "**R10** uses a selected 35 A positive 8/20 µs pulse. The 89.5 V sum mixes two 40 V maxima at 27 °C unbiased with one 9.5 V maximum at 125 °C prebiased.",
             "The 5 V overshoot allowance is a design assumption. Qualification must confirm it and the combined clamp at operating bias and temperature. The 1 µA installed leakage budget covers the 85 °C maxima of 600 and 220 nA.",
             "**R11** assumes one shared external forced-air sink (0.24 K/W at the hottest site under combined load) and qualified loss and cooling budgets.",
             "See the [trust boundary](../README.md) before using these results.",
             "", "| Requirement | Verdict | Kernel ascription | Additional wiring checks |", "|---|---|---|---|"]
    for i, names in CHECKS.items():
        c = reqs[i]
        for name in names.split():
            require("Theorems." + name in checked, "missing wiring proof " + name)
        prefix = "auto." if c.get("automatic") else ""
        lines.append(f"| {c['id']} | {eff[c['id']]} | `{prefix}{c['check']}_{raw[c['id']]}` | {names} |")

    lines += ["", "## Startup", "",
              "The wiring proof checks both bucks at VIN, EN and SW, their fitted inductors, U5 VOS, "
              "the MCU supply pads and PB1 through R36. The exact ARM node check excludes hidden pulls. "
              "Both invariants use hardware only.", "",
              "| Invariant | Verdict | Evidence |", "|---|---|---|"]
    seq_ok = set()
    require_sequence_scope(meta, "startup", {"reset_off": (), "armed_powered": ()})
    for seq in meta["sequences"]:
        require(pre + "seq_" + seq["name"] + "_wiring_drive" in checked, "no sequence wiring proof")
        for inv in seq["invariants"]:
            v, proof = sequence_verdict(checked, pre, seq, inv, "drive")
            if v == "proved":
                seq_ok.add(inv["name"])
            lines.append(f"| `{inv['text']}` | {v} | `{proof}` |")

    lines += ["", "## Fitted semiconductors", "",
              "Each device must have a cited, proved rating check reached from a requirement. The supply checks use the shared limits through the port or regulator on the same net.",
              "The source column follows explicit references through subdesigns. Related requirements are an engineering index.",
              "", "| Ref | MPN | Device clauses and verdicts | Source path from | Related requirements |", "|---|---|---|---|---|"]
    def linked(c):
        if set(c["voltage_pins"].values()) == {"VDD"}:
            return any({"design.logic_min", "design.logic_max"} <= set(refs[k]) for k in c["deps"])
        return limits.intersection(c["references"])

    for r in sorted(devices, key=lambda r: (r[0], int(r[1:]))):
        ids = [c["id"] for c in clauses if c["scope_kind"] == "device" and c["id"].startswith(r + ".")]
        ratings = {c["id"] for c in clauses if c["id"] in ids and c["kind"] == "requires"
                   and c["source"] and eff[c["id"]] == "proved" and linked(c)}
        paths = [f"R{i}" for i in sorted(uses) if ratings.intersection(uses[i])]
        require(paths, "missing design-linked rating check " + r)
        results = ", ".join(f"`{k}` {eff[k]}" for k in ids)
        links = ", ".join("R" + k for k in LINKS[r].split())
        lines.append(f"| {r} | {devices[r]} | {results} | {', '.join(paths)} | {links} |")

    caps = {c["id"].split(".")[0] for c in clauses
            if c["declaration"] in ("HV.grade", "LV.grade", "MLCC.grade", "LinkCap.grade")}
    require(caps == {f"C{i}" for i in range(1, 52)}, "review capacitor grade coverage")
    require({"rails.capacitors", "C17.grade", "C18.grade"} <= uses[9], "R9 must check U5 capacitors")
    require(all(f"{cap}.{field}" in meta["selected_specs"] for cap in caps
                for field in ("capacitance", "voltage_rating", "tolerance")), "missing capacitor specification")
    lines += ["", "## Capacitor ratings", "",
              "All 51 fitted capacitors have grade clauses. `PowerPath.capacitor_ratings` checks the voltage rating against the budget for the actual terminal pair.",
              "The differential budgets are 95 V on LINK, 12.7 V across the driver, bootstrap and ripple networks and 3.45 V on logic and signal networks.",
              "Unrecognized pairs fail. C2–C5 also have a polarity check. Dynamic voltage, bias derating, ripple current and effective capacitance remain engineering inputs."]
    lines += ["", *selection_report(meta, checked, ("R3", "R4", "R7", "R8", "R12",
                                                   "R20", "R26", "R32", "R33", "R34", "R35")),
              "", *path_report(meta, checked, PATHS, graded=GRADED), "", *resistance_reads(meta, checked), "", "## Quantity definitions", "",
              "Inputs and derived values carry no verdict. Nonzero divisors are checked separately.",
              "", "| Name | Definition |", "|---|---|"]
    for q in meta["quantities"]:
        lines.append(f"| {q['id']} | `{q['text']}` {q['where']} |")
    lines += ["", "## Source clauses", "",
              "Proof names omit `ClauseCheck.Drive.`. Dependencies list available hypotheses, including unused ones.",
              "", "| Clause | Source | Verdict | Evidence | Dependencies |", "|---|---|---|---|---|"]
    for c in clauses:
        v = eff[c["id"]]
        ev = (c["source"] or "operating assumption") if v == "trusted" else c["reason"] or "—"
        if c.get("blocked"):
            ev = "blocked by " + ", ".join(c["blocked"])
        if v in ("proved", "refuted"):
            ev = f"`{'auto.' if c.get('automatic') else ''}{c['check']}_{v}`" + (" " + c["source"] if c["source"] else "")
        src = c["text"].replace("|", "\\|")
        deps = ", ".join(c["deps"]) or "—"
        lines.append(f"| {c['id']} | `{src}` {c['where']} | **{v}** | {ev} | {deps} |")
    lines += ["", "## Tools", "", f"- {compiler}", f"- {lean}", "",
              "## Kernel dependencies", "", axioms, ""]
    Path(dest).write_text("\n".join(lines))
    print(summary)
    require(seq_ok == {"reset_off", "armed_powered"} and
            sum(len(s["invariants"]) for s in meta["sequences"]) == len(seq_ok), "startup failed")
    require(not counts["unknown"] and not counts["refuted"], "unresolved clauses")
    publish(dest, data, passed=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
