"""Fail closed on missing proofs, missing device contracts or changes in scope."""
import json
import re
import sys
from collections import Counter
from pathlib import Path


def clause_verdicts(meta, checked):
    pre = "ClauseCheck." + meta["ns"] + "."
    raw = {}
    for c in meta["clauses"]:
        ob = c["obligation"]
        if ob == "trusted":
            v = "trusted"
        elif ob == "untranslatable":
            v = "unknown"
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


# Coverage is a review index. Proof dependencies are taken from the translator.
BRIDGE = "phase_u phase_v phase_w"
CHECKS = {
    1: "input supplies", 2: "input " + BRIDGE, 3: "input " + BRIDGE,
    4: "control supplies " + BRIDGE, 5: "control " + BRIDGE,
    6: "control " + BRIDGE, 7: "control position", 8: "control can",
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
    "Bus.fd": ("5MHz 3V 3.6V", "CAN FD speed grade in Mbit/s and supply endpoints"),
    "Bus.dominant": ("60mA", "Dominant supply current ceiling"),
    "CanGuard.normal": ("24V", "Bus ESD working voltage magnitude"),
    "Cpu.supply": ("1.71V 3.6V", "MCU supply endpoints"),
    "Cpu.released": ("150nA", "PB1 input leakage magnitude in either direction"),
    "Driver.drive": ("10V 17.5V 600V 620V 0.4V 2.4V 0.7V", "VBS minimum, VDD ceiling, VS, VB absolute, MCU output loss / low level, rising and disable thresholds"),
    "Fet.stress": ("10V 100V 20V 150A 0.0027ohm", "Enhancement test VGS, VDS, absolute VGS, package ID, maximum RDS(on) at 25 °C"),
    "HighBuck.timing": ("100kohm 15V 100V 1A", "Example RON and input floor, VIN ceiling and output rating"),
    "HighBuck.reference": ("1.181V 1.218V", "Falling feedback reference endpoints"),
    "LowBuck.supply": ("3V 17V 1A", "VIN endpoints and output rating"),
    "LowBuck.initial": ("3.1845V 3.432V", "Initial output endpoints derived from 3.3 V with −3.5% and +4%"),
    "Rotor.spi": ("10MHz 2.3V 5.5V", "SPI ceiling and supply endpoints"),
    "Sense.input_range": ("0.2V 2.7V 5.5V", "Negative common-mode limit magnitude and supply endpoints"),
    "Surge.standby": ("35A 85C 600nA", "Pulse test current, leakage test ambient and maximum leakage"),
    "Surge.standoff": ("33V", "Reverse stand-off", "TI TVS3300 §7.4"),
    "Surge.clamp": ("40V", "Positive 35 A clamp, 27 °C unbiased", "TI TVS3300 §7.6"),
    "LowSurge.standby": ("35A 85C 220nA", "Pulse test current, leakage test ambient and maximum leakage"),
    "LowSurge.standoff": ("5V", "Reverse stand-off", "TI TVS0500 §7.4"),
    "LowSurge.clamp": ("9.5V", "Positive 35 A clamp, 125 °C prebiased to stand-off", "TI TVS0500 §7.6"),
    "Leg.dissipation": ("9W", "Shunt rating subject to terminal temperature", "Vishay 30176 pp.1–2"),
    "FocDrive.hot_r": ("0.0027ohm", "Cold RDS(on) at VGS 10 V, ID 100 A", "TI SLPS485C §4.1"),
    "FocDrive.R1_bus": ("15V", "12 V buck application input floor", "TI SNVSAU4D fig.7-1"),
    "FocDrive.R5_blanking": ("440ns 210ns", "Maximum turn-off and minimum turn-on propagation", "Infineon 2EDL23 v2.9 table 6, MOSFET rows"),
    "FocDrive.R9_supplies": ("1A", "Gate buck output rating", "TI SNVSAU4D p.1"),
    "FocDrive.R10_protection": ("115V", "Fuse DC voltage rating", "Littelfuse 881 pp.1,3"),
    "FocDrive.R11_thermal": ("0.4C 1C 175C", "FET and single diode junction-to-case rises per watt, both junction maxima",
                            "TI SLPS485C p.1 and §4.2, ST STPS60150C tables 1–2"),
}


def trusted_inputs(meta):
    groups = {}
    for c in meta["clauses"] + meta["quantities"]:
        key = c["declaration"]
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
             "These clauses read fitted values directly. A pin query finds a single fitted resistor to ground.",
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


def main(meta_file, table, requested, compiler, lean, dest):
    meta = json.loads(Path(meta_file).read_text())
    axioms = Path(table).read_text()
    checked = re.findall(r"^\| `([^`]+)`", axioms, re.M)
    want = re.findall(r"^#print axioms (\S+)", Path(requested).read_text(), re.M)
    require(Counter(checked) == Counter(want), "incomplete axioms log")
    checked = set(checked)
    pre = "ClauseCheck.Drive."
    require(pre + "consistent" in checked, "missing consistency proof")
    for key in ["symbols", "unique", "connected", "single_net"]:
        require("Theorems." + key in checked, "missing sanity proof " + key)
    raw, eff = clause_verdicts(meta, checked)
    clauses = meta["clauses"]
    require(len(eff) == len(clauses), "duplicate clause IDs")
    reqs = {}
    devices = meta["semiconductors"]
    require(devices.keys() == LINKS.keys(), "update coverage for fitted semiconductors")
    for c in clauses:
        if c["obligation"] == "trusted":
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
    counts = Counter(eff.values())
    summary = (f"{counts['proved']} proved conditional on cited datasheet inputs and design assumptions, "
               f"{counts['trusted']} trusted observation clauses, {counts['refuted']} refuted, {counts['unknown']} unknown")
    lines = ["# FocDrive verification", "", "Generated by `formal/check.sh` from the kernel axioms log.",
             "", f"{len(clauses)} instantiated propositions. **{summary}**.",
             f"The {len(INPUTS)} trusted input rows below include the observation clauses and the ratings embedded in arithmetic.",
             f"{len(meta['quantities'])} quantity definitions and two startup invariants are counted separately.",
             "", "A device rating proof shows that a design limit satisfies a cited rating. No device voltage rating is compared to a net voltage. The model supplies no measured or simulated voltages.",
             "Resistance is the only numeric electrical property read from the netlist. Voltage and current observations are variables constrained by hypotheses.",
             "", f"{len(checked)} audited theorems. The observation hypotheses have a powered witness at 48 V input and 50 mA CAN load (`ClauseCheck.Drive.consistent`).",
             "", *trusted_inputs(meta), "",
             "## Requirements", "",
             "**R10** uses a selected 35 A positive 8/20 µs pulse. The 89.5 V sum mixes two 40 V maxima at 27 °C unbiased with one 9.5 V maximum at 125 °C prebiased.",
             "The 5 V overshoot allowance is a design assumption. Qualification must confirm it and the combined clamp at operating bias and temperature. The 1 µA installed leakage budget covers the 85 °C maxima of 600 and 220 nA.",
             "**R11** assumes one shared external forced-air sink (0.24 K/W at the hottest site under combined load) and qualified loss and cooling budgets.",
             "See the [trust boundary](../README.md) before using these results.",
             "", "| Requirement | Verdict | Kernel ascription | Additional wiring checks |", "|---|---|---|---|"]
    for i, names in CHECKS.items():
        c = reqs[i]
        for name in names.split():
            require("Theorems." + name in checked, "missing wiring proof " + name)
        lines.append(f"| {c['id']} | {eff[c['id']]} | `{c['check']}_{raw[c['id']]}` | {names} |")

    lines += ["", "## Startup", "", "| Invariant | Verdict | Evidence |", "|---|---|---|"]
    seq_ok = set()
    for seq in meta["sequences"]:
        require(pre + "seq_" + seq["name"] + "_wiring_drive" in checked, "no sequence wiring proof")
        for inv in seq["invariants"]:
            base = pre + inv["check"]
            yes, no = base + "_holds_drive", base + "_fails_drive"
            v, proof = ("proved", yes) if yes in checked else ("refuted", no) if no in checked else ("unknown", "—")
            if v == "proved":
                seq_ok.add(inv["name"])
            lines.append(f"| `{inv['text']}` | {v} | `{proof}` |")

    lines += ["", "## Fitted semiconductors", "",
              "Each device must have a cited, proved rating check referencing a shared limit and reached from a requirement.",
              "The source column follows explicit references through subdesigns. Related requirements are an engineering index.",
              "", "| Ref | MPN | Device clauses and verdicts | Source path from | Related requirements |", "|---|---|---|---|---|"]
    for r in sorted(devices, key=lambda r: (r[0], int(r[1:]))):
        ids = [c["id"] for c in clauses if c["scope_kind"] == "device" and c["id"].startswith(r + ".")]
        ratings = {c["id"] for c in clauses if c["id"] in ids and c["kind"] == "requires"
                   and c["source"] and eff[c["id"]] == "proved" and limits.intersection(c["references"])}
        paths = [f"R{i}" for i in sorted(uses) if ratings.intersection(uses[i])]
        require(paths, "missing design-linked rating check " + r)
        results = ", ".join(f"`{k}` {eff[k]}" for k in ids)
        links = ", ".join("R" + k for k in LINKS[r].split())
        lines.append(f"| {r} | {devices[r]} | {results} | {', '.join(paths)} | {links} |")

    lines += ["", *resistance_reads(meta, checked), "", "## Quantity definitions", "",
              "Inputs and derived values carry no verdict. Nonzero divisors are checked separately.",
              "", "| Name | Definition |", "|---|---|"]
    for q in meta["quantities"]:
        lines.append(f"| {q['id']} | `{q['text']}` {q['where']} |")
    lines += ["", "## Source clauses", "",
              "Proof names omit `ClauseCheck.Drive.`. Dependencies list available hypotheses, including unused ones.",
              "", "| Clause | Source | Verdict | Evidence | Dependencies |", "|---|---|---|---|---|"]
    for c in clauses:
        v = eff[c["id"]]
        ev = c["source"] if v == "trusted" else c["reason"] or "—"
        if v in ("proved", "refuted"):
            ev = f"`{c['check']}_{v}`" + (" " + c["source"] if c["source"] else "")
        src = c["text"].replace("|", "\\|")
        deps = ", ".join(c["deps"]) or "—"
        lines.append(f"| {c['id']} | `{src}` {c['where']} | **{v}** | {ev} | {deps} |")
    lines += ["", "## Tools", "", f"- {compiler}", f"- {lean}", "",
              "## Kernel dependencies", "", axioms.strip(), ""]
    Path(dest).write_text("\n".join(lines))
    print(summary)
    require(seq_ok == {"reset_off", "armed_powered"} and
            sum(len(s["invariants"]) for s in meta["sequences"]) == len(seq_ok), "startup failed")
    require(not counts["unknown"] and not counts["refuted"], "unresolved clauses")


if __name__ == "__main__":
    main(*sys.argv[1:])
