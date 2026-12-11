#!/usr/bin/env python3
"""Generate the `passive` library (lib/passive/) — chip resistors and MLCCs.

The catalog is DATA, not hand-authored source: thousands of parts whose only
per-part variation is (size, value, tolerance, dielectric, voltage) and the
manufacturer part numbers those fields encode. Generating it keeps every part
consistent with the same rules, and keeps a value-grid change a one-line edit
here instead of a thousand-line hand edit there.

Run from the repository root:

    python3 tools/gen_passive.py && cargo run -- fmt lib/passive --check

The output is already in `cohdl fmt` canonical form — the `--check` above is
the gate that keeps it that way (a generator that needed `fmt` to fix it up
would make regeneration produce a diff against the committed bytes).

Land patterns are split by component class (RFC-035 stage 3, RFC-021 as
amended): resistors land on `RESC_<EIA>`, capacitors on `CAPC_<EIA>`, with the
imperial EIA code. The pad, pitch and courtyard numbers are the owner-ruled
table derived under IPC-7351B density N with F = P = 0.1 mm as the envelope
over every part that can mount; see lib/passive/docs/README.md.
"""

import argparse
import json
import pathlib
import sys

# `python3 -I` does not put the script's directory on sys.path.
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from sourcing.bindings import Bindings, avl_entry

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "lib" / "passive" / "src"

# --------------------------------------------------------------------------
# Land patterns — the owner-ruled RESC/CAPC table (RFC-035 stage 3).
# pad = (length along the pitch axis, width) in mm; pitch = pad-centre
# distance; cy = courtyard; gap and z (outer extent) are the ruled values,
# asserted against pad and pitch below so a transcription slip cannot ship.
# Derivation: IPC-7351B density N, F = P = 0.1 mm, envelope over every part
# that can mount (Yageo + Vishay resistors, every Yageo MLCC dimension code).
# --------------------------------------------------------------------------

METRIC = {
    "0201": "0603", "0402": "1005", "0603": "1608", "0805": "2012",
    "1206": "3216", "1210": "3225", "2010": "5025", "2512": "6332",
}  # fmt: skip

LANDS = {
    "RESC_0201": {"pad": (0.46, 0.42), "pitch": 0.66, "gap": 0.2, "z": 1.12, "cy": (1.42, 0.72)},
    "RESC_0402": {"pad": (0.59, 0.62), "pitch": 0.93, "gap": 0.34, "z": 1.52, "cy": (1.82, 0.92)},
    "RESC_0603": {"pad": (0.875, 1.0), "pitch": 1.575, "gap": 0.7, "z": 2.45, "cy": (2.96, 1.5)},
    "RESC_0805": {"pad": (0.95, 1.45), "pitch": 2.0, "gap": 1.05, "z": 2.95, "cy": (3.46, 1.96)},
    "RESC_1206": {"pad": (1.05, 1.8), "pitch": 3.0, "gap": 1.95, "z": 4.05, "cy": (4.56, 2.3)},
    "RESC_1210": {"pad": (1.1, 2.75), "pitch": 3.0, "gap": 1.9, "z": 4.1, "cy": (4.6, 3.26)},
    "RESC_2010": {"pad": (1.2, 2.7), "pitch": 4.7, "gap": 3.5, "z": 5.9, "cy": (6.4, 3.2)},
    "RESC_2512": {"pad": (1.225, 3.35), "pitch": 5.975, "gap": 4.75, "z": 7.2, "cy": (7.7, 3.86)},
    "CAPC_0201": {"pad": (0.48, 0.42), "pitch": 0.64, "gap": 0.16, "z": 1.12, "cy": (1.42, 0.72)},
    "CAPC_0201_BC": {"pad": (0.53, 0.44), "pitch": 0.61, "gap": 0.08, "z": 1.14, "cy": (1.44, 0.74)},
    "CAPC_0402": {"pad": (0.69, 0.72), "pitch": 0.93, "gap": 0.24, "z": 1.62, "cy": (1.92, 1.02)},
    "CAPC_0603": {"pad": (1.025, 1.0), "pitch": 1.475, "gap": 0.45, "z": 2.5, "cy": (3.0, 1.5)},
    "CAPC_0805": {"pad": (1.15, 1.45), "pitch": 1.75, "gap": 0.6, "z": 2.9, "cy": (3.4, 1.96)},
    "CAPC_1206": {"pad": (1.35, 1.9), "pitch": 2.85, "gap": 1.5, "z": 4.2, "cy": (4.7, 2.4)},
}

for _name, _land in LANDS.items():
    _length = _land["pad"][0]
    assert round(_land["pitch"] - _length, 6) == _land["gap"], _name
    assert round(_land["pitch"] + _length, 6) == _land["z"], _name

# Vendored 3D bodies (RFC-035): land -> package-relative STEP path. Each file
# sits beside a provenance record (`<file>.md`: upstream, commit, sha256,
# licence, datasheet body, the land's max part height) that
# tools/check_models.py holds the body to. KiCad bodies, CC-BY-SA-4.0 with
# the KiCad library exception (../LICENSE.kicad.md); a land absent here
# carries no model.
MODELS = {
    "CAPC_0201": "models/CAPC_0201.step",
    "CAPC_0201_BC": "models/CAPC_0201_BC.step",
    "CAPC_0402": "models/CAPC_0402.step",
    "CAPC_0603": "models/CAPC_0603.step",
    "CAPC_0805": "models/CAPC_0805.step",
    "CAPC_1206": "models/CAPC_1206.step",
    "RESC_0201": "models/RESC_0201.step",
    "RESC_0402": "models/RESC_0402.step",
    "RESC_0603": "models/RESC_0603.step",
    "RESC_0805": "models/RESC_0805.step",
    "RESC_1206": "models/RESC_1206.step",
    "RESC_1210": "models/RESC_1210.step",
    "RESC_2010": "models/RESC_2010.step",
    "RESC_2512": "models/RESC_2512.step",
}

for _name in MODELS:
    assert _name in LANDS, _name

# The one capacitor whose Yageo dimension code (X5R `BC`, +/-0.09 mm on L/W/T,
# band 0.10-0.25 mm) does not fit CAPC_0201's 0.16 mm gap: every other 0201
# MLCC resolves to `BA`, `BB` or the NP0 0201 row, which CAPC_0201 covers. It
# gets its own land, named for that geometry (RFC-021's dimension-code suffix),
# not for the part.
CAPC_OVERRIDES = {"C_470n_10V_X5R_0201": "CAPC_0201_BC"}


def resc(size):
    return f"RESC_{size}"


def capc(size, part):
    return CAPC_OVERRIDES.get(part, f"CAPC_{size}")

# The reference designator sits above the courtyard, same offset std used.
SILK_GAP = 0.7


def mm(v):
    """A Length literal in canonical form: no trailing zeros, always `mm`."""
    s = f"{v:.4f}".rstrip("0").rstrip(".")
    return f"{s or '0'}mm"


def header(title, note=""):
    out = [f"// {title}"]
    if note:
        out += ["//"] + [f"// {line}".rstrip() for line in note.strip().split("\n")]
    return "\n".join(out) + "\n"


GENERATED = (
    "GENERATED by tools/gen_passive.py — do not hand-edit.\n"
    "Regenerate after changing the value grid or a vendor's part-number rule."
)

R_DOC_YAGEO = "docs/yageo_rc_series_datasheet_en.pdf"
R_DOC_VISHAY_0201 = "docs/vishay_crcw0201_e3_datasheet.pdf"
R_DOC_VISHAY_OTHER = "docs/vishay_d_crcw_e3_datasheet.pdf"
C_DOC = {
    "C0G": "docs/yageo_cc_series_datasheet_en.pdf",
    "X5R": "docs/yageo_x5r_4v_to_50v_datasheet_en.pdf",
    "X7R": "docs/yageo_x7r_6v3_to_250v_datasheet_en.pdf",
}


def pad_name(land):
    family, rest = land.split("_", 1)
    return f"P_{family.capitalize()}_{rest}"


def emit_pads():
    body = [
        header(
            "Chip-passive pads, one per land: RESC_<EIA> resistors, CAPC_<EIA> capacitors.",
            GENERATED
            + "\n\n"
            + "Geometry: the owner-ruled RFC-035 stage-3 land table (IPC-7351B density N,\n"
            + "F = P = 0.1 mm, envelope over every part that can mount). Size is\n"
            + "(length along the pitch axis, width).",
        )
    ]
    for name, land in LANDS.items():
        w, h = land["pad"]
        eia = name.split("_")[1]
        body.append(
            f"// {name} pad ({mm(w)} x {mm(h)}), imperial {eia} = metric {METRIC[eia]}.\n"
            f"pub pad {pad_name(name)} {{\n"
            f"    shape: rect\n"
            f"    size: ({mm(w)}, {mm(h)})\n"
            f"    layer: top_copper\n"
            f"    plating: smd\n"
            f"}}\n"
        )
    return "\n".join(body)


def emit_footprints():
    body = [
        header(
            "Chip-passive lands split by component class (RFC-021 as amended by RFC-035).",
            GENERATED
            + "\n\n"
            + "The footprint's own identifier IS its IPC-7351 name: `RESC_<EIA>` for\n"
            + "resistors, `CAPC_<EIA>` for capacitors, imperial EIA code, and\n"
            + "`CAPC_0201_BC` for the one 0201 MLCC whose Yageo `BC` dimension code\n"
            + "needs its own gap.",
        )
    ]
    for name, land in LANDS.items():
        cw, ch = land["cy"]
        x = land["pitch"] / 2
        body.append(
            f"pub footprint {name} {{\n"
            f"    pad 1: {pad_name(name)} at ({mm(-x)}, 0mm)\n"
            f"    pad 2: {pad_name(name)} at ({mm(x)}, 0mm)\n"
            f"    courtyard {{ shape: rect, at: (0mm, 0mm), size: ({mm(cw)}, {mm(ch)}) }}\n"
            f"    silkscreen_ref {{ at: (0mm, {mm(-(ch / 2 + SILK_GAP))}) }}\n"
            + (f"    model \"{MODELS[name]}\"\n" if name in MODELS else "")
            + "}\n"
        )
    return "\n".join(body)


# --------------------------------------------------------------------------
# Second sources for MLCCs.
#
# Samsung CL and Murata GRM part numbers carry a per-part thickness/electrode
# field that (size, dielectric, voltage, capacitance) does not determine — so
# unlike Yageo's and Vishay's, theirs cannot be derived, and CoHDL requires a
# real `mpn` on every `alt` (E802). Only individually verified numbers appear
# here; a part missing from this table ships with its Yageo primary alone
# rather than with an invented alternate.
# --------------------------------------------------------------------------

def load_verified():
    """MPN -> whether Yageo publishes a specsheet for it.

    Written by tools/verify_passive_mpns.py. Absent file = nothing known yet,
    in which case the datasheet tables alone decide (the pre-verification
    state). A recorded `false` always wins: it means the endpoint that serves
    every real Yageo part has never heard of this one.
    """
    import json

    path = pathlib.Path(__file__).resolve().parent / "passive_data" / "yageo_verified.json"
    if not path.is_file():
        return {}
    return json.loads(path.read_text())["verdicts"]


def load_samsung():
    """(size, volts, dielectric, farads) -> a real Samsung CL part number."""
    import json

    path = pathlib.Path(__file__).resolve().parent / "passive_data" / "samsung_cl.json"
    return json.loads(path.read_text())["parts"]


def load_samsung_b1():
    """(size, volts, dielectric, farads) -> the Samsung CL part number JLCPCB stocks
    as Basic or Preferred, decoded from the B1 snapshot by samsung_b1_alternates.py."""
    import json

    path = pathlib.Path(__file__).resolve().parent / "passive_data" / "samsung_b1.json"
    if not path.is_file():
        return {}
    return {key: row["mpn"] for key, row in json.loads(path.read_text())["parts"].items()}


VERIFIED_ALTERNATES = {
    "C_100n_16V_X7R_0402": [
        ("Samsung", "CL05B104KO5NNNC"),
        ("Murata", "GRM155R71C104KA88D"),
    ],
    "C_1u_10V_X5R_0402": [
        ("Samsung", "CL05A105KP5NNNC"),
    ],
    "C_10u_10V_X5R_0603": [
        ("Samsung", "CL10A106KP8NNNC"),
    ],
    "C_4u7_10V_X5R_0603": [("Samsung", "CL10A475KP8NNNC")],
    "C_15p_50V_C0G_0402": [("Murata", "GRM1555C1H150JA01D")],
}

# --------------------------------------------------------------------------
# Devices
# --------------------------------------------------------------------------


def pin_block(variant):
    return (
        f"    pins[{variant}] {{\n"
        f"        required A: 1 [passive]\n"
        f"        required B: 2 [passive]\n"
        f"    }}\n"
    )


def emit_devices(cap_sizes):
    r_variants = [f"R{s}" for s in R_POWER]
    c_variants = [f"C{s}" for s in cap_sizes]
    out = [
        header(
            "The two chip-passive devices, one variant per case size (RFC-008).",
            GENERATED
            + "\n\n"
            + "A variant is not decoration: it carries the size's own rated power, so\n"
            + "`ChipResistor<10kohm, 1%>[R0402]` states 1/16 W and `[R1206]` states\n"
            + "1/4 W from the same declaration. Traits come from std — this library\n"
            + "adds devices and parts, not a second set of trait definitions.",
        ),
        f'#[doc("{R_DOC_YAGEO}")]\n'
        f'#[doc("{R_DOC_VISHAY_0201}")]\n'
        f'#[doc("{R_DOC_VISHAY_OTHER}")]\n'
        f"pub device ChipResistor<R: Resistance, T: Tolerance = 1%> {{\n"
        f"    variants {{ {', '.join(r_variants)} }}\n\n"
        + "\n".join(pin_block(v) for v in r_variants)
        + "\n    spec {\n        resistance: R\n        tolerance: T\n    }\n"
        + "".join(
            f"    spec[R{size}] {{\n        power_rating: {power}\n    }}\n"
            for size, power in R_POWER.items()
        )
        + "}\n",
        "impl TwoTerminal for ChipResistor {}\n\nimpl Resistor for ChipResistor {}\n",
        f'#[doc("{C_DOC["C0G"]}")]\n'
        f'#[doc("{C_DOC["X5R"]}")]\n'
        f'#[doc("{C_DOC["X7R"]}")]\n'
        f"pub device MLCC<C: Capacitance, V: Voltage = 16V, T: Tolerance = 10%> {{\n"
        f"    variants {{ {', '.join(c_variants)} }}\n\n"
        + "\n".join(pin_block(v) for v in c_variants)
        + "\n    spec {\n        capacitance: C\n        voltage_rating: V\n        tolerance: T\n    }\n"
        + "}\n",
        "impl TwoTerminal for MLCC {}\n\nimpl Capacitor for MLCC {}\n",
    ]
    return "\n".join(out)


# --------------------------------------------------------------------------
# Value series (IEC 60063) and the BS 1852 value tokens the part names use
# --------------------------------------------------------------------------

E24 = [
    100, 110, 120, 130, 150, 160, 180, 200, 220, 240, 270, 300,
    330, 360, 390, 430, 470, 510, 560, 620, 680, 750, 820, 910,
]  # fmt: skip

E96 = [
    100, 102, 105, 107, 110, 113, 115, 118, 121, 124, 127, 130,
    133, 137, 140, 143, 147, 150, 154, 158, 162, 165, 169, 174,
    178, 182, 187, 191, 196, 200, 205, 210, 215, 221, 226, 232,
    237, 243, 249, 255, 261, 267, 274, 280, 287, 294, 301, 309,
    316, 324, 332, 340, 348, 357, 365, 374, 383, 392, 402, 412,
    422, 432, 442, 453, 464, 475, 487, 499, 511, 523, 536, 549,
    562, 576, 590, 604, 619, 634, 649, 665, 681, 698, 715, 732,
    750, 768, 787, 806, 825, 845, 866, 887, 909, 931, 953, 976,
]  # fmt: skip

E12 = [100, 120, 150, 180, 220, 270, 330, 390, 470, 560, 680, 820]
E6 = [100, 150, 220, 330, 470, 680]
E3 = [100, 220, 470]


def digits(mantissa):
    """`100` -> "1", `499` -> "4.99", `470` -> "4.7" — significant digits only."""
    s = f"{mantissa / 100:.2f}".rstrip("0").rstrip(".")
    return s


def ohm_token(mantissa, decade):
    """BS 1852: the multiplier letter replaces the decimal point. 4.7k -> 4K7."""
    for exp, letter in ((6, "M"), (3, "K"), (0, "R")):
        if decade >= exp:
            scaled = digits(mantissa)
            shift = decade - exp
            whole, _, frac = scaled.partition(".")
            body = (whole + frac).ljust(len(whole) + shift, "0")
            head, tail = body[: len(whole) + shift], body[len(whole) + shift :]
            return f"{head}{letter}{tail}" if tail else f"{head}{letter}"
    raise ValueError(decade)


def ohm_literal(mantissa, decade):
    """A CoHDL Resistance literal: `4.7kohm`, `100ohm`, `1Mohm`."""
    for exp, suffix in ((6, "Mohm"), (3, "kohm"), (0, "ohm")):
        if decade >= exp:
            value = mantissa / 100 * (10 ** (decade - exp))
            s = f"{value:.6f}".rstrip("0").rstrip(".")
            return f"{s}{suffix}"
    raise ValueError(decade)


# --------------------------------------------------------------------------
# Resistors — Yageo RC_L series (primary), Vishay CRCW e3 (alternate)
#
# Yageo global part number, per the RC_L datasheet (PYU-RC_GROUP_51_ROHS_L,
# Nov 2025 V.14):  RC <size> <tolerance> <packing> <TCR> <reel> <value> L
#   tolerance  F = +/-1%, J = +/-5%      packing  R = paper taping reel
#   TCR        "-" = per spec            reel     07 = 7 inch, standard power
#   value      2-4 digits, R/K/M is the decimal point (the datasheet's own
#              examples: 97R6 = 97.6 ohm, 9K76 = 9760 ohm, 1M = 1 Mohm)
#              and 0R is the zero-ohm jumper code
# so 10 kohm +/-1% in 0402 is RC0402FR-0710KL, and the datasheet's ordering
# example — RC0402JR-07100KL, 100 kohm +/-5% — falls out of the same rule.
#
# Vishay CRCW e3 takes a fixed-width 4-character code (3 significant digits,
# R/K/M the decimal point) and a tolerance-dependent tail: F -> FKED,
# J -> JNED (CRCW040210K0FKED / CRCW040210K0JNED).
# --------------------------------------------------------------------------

# Rated power per size, from the RC_L datasheet's characteristics tables.
R_POWER = {
    "0201": "50mW",  # 1/20 W
    "0402": "62.5mW",  # 1/16 W
    "0603": "100mW",  # 1/10 W
    "0805": "125mW",  # 1/8 W
    "1206": "250mW",  # 1/4 W
    "1210": "500mW",  # 1/2 W
    "2010": "750mW",  # 3/4 W
    "2512": "1W",
}

# Every size in R_POWER offers 1 ohm..10 Mohm at both grades (several offer
# more; this is the range common to all of them, so no size gets a value the
# datasheet does not list for it).
# Packaging type, which the RC_L datasheet couples to the case size — and the
# coupling is real, not cosmetic: RC2512FR-0710KL does not exist, RC2512FK-
# 0710KL does (checked against Yageo's own specsheet endpoint).
R_PACKING = {
    "0201": "R", "0402": "R", "0603": "R", "0805": "R",
    "1206": "R", "1210": "R", "2010": "K", "2512": "K",
}  # fmt: skip

R_DECADES = range(0, 7)
R_TOP = (100, 7)  # exactly 10 Mohm closes the range

TOLERANCES = {"F": "1%", "J": "5%"}


def vishay_code(mantissa, decade):
    """Vishay's fixed 4-character code: 3 significant digits, R/K/M as point."""
    for exp, letter in ((6, "M"), (3, "K"), (0, "R")):
        if decade >= exp:
            shift = decade - exp
            three = f"{mantissa:03d}"  # always 3 significant digits
            head, tail = three[: shift + 1], three[shift + 1 :]
            return f"{head}{letter}{tail}"
    raise ValueError(decade)


def resistor_values(tolerance):
    """(mantissa, decade) pairs, ascending. 1% adds E96 to E24's grid."""
    series = sorted(set(E24) | set(E96)) if tolerance == "F" else E24
    out = [(m, d) for d in R_DECADES for m in series]
    out.append(R_TOP)
    return out


def primary_entry(mfr, mpn, footprint, bindings):
    return avl_entry(bindings, OUT.parent / "cohdl.toml", "primary", mfr, mpn, footprint)


def alternate_entry(mfr, mpn, footprint, bindings):
    return avl_entry(bindings, OUT.parent / "cohdl.toml", "alt", mfr, mpn, footprint, footprint)


def uniroyal_alternates(size):
    """Catalog-confirmed B1 resistors of this size keyed by the library value grid."""
    catalog = ROOT / "tools/sourcing_data/jlc_catalog/2026-10-30/catalog.json"
    alternates = {}
    for page in json.loads(catalog.read_text(encoding="utf-8")):
        if page["mfr"] != "UNI-ROYAL(Uniroyal Elec)" or page["package"] != size:
            continue
        part = uniroyal_decode(page["mpn"])
        if part is None or part["size"] != size:
            continue
        key = (part["tolerance"], part["mantissa"], part["decade"])
        if key in alternates:
            raise ValueError(f"two UNI-ROYAL {size} catalog entries for {key}")
        alternates[key] = page["mpn"]
    return alternates


def emit_resistors(size, verified, bindings):
    candidates = uniroyal_alternates(size) if size in ("0402", "0603", "0805", "1206") else {}

    def uniroyal_entry(tol, mantissa, decade):
        mpn = candidates.get((tol, mantissa, decade))
        return alternate_entry("UNI-ROYAL", mpn, resc(size), bindings) if mpn else ""

    variant = f"R{size}"
    body = [
        header(
            f"Chip resistors, {size} — Yageo RC_L primary, Vishay CRCW e3 alternate.",
            GENERATED
            + "\n\n"
            + f"{len(resistor_values('F'))} values at +/-1% (E24 + E96) and "
            + f"{len(resistor_values('J'))} at +/-5% (E24), plus zero ohms at +/-5%,\n"
            + f"zero ohms to 10 Mohm. Rated power {R_POWER[size]}.",
        )
    ]
    zero_mpn = f"RC{size}J{R_PACKING[size]}-070RL"
    body.append(
        f'#[doc("{R_DOC_YAGEO}")]\n'
        f"pub part R_0R_J_{size}: ChipResistor<0ohm, 5%>[{variant}] {{\n"
        + primary_entry("Yageo", zero_mpn, resc(size), bindings)
        + uniroyal_entry("F", None, None)
        + "}\n"
    )
    for tol, tol_pct in TOLERANCES.items():
        for mantissa, decade in resistor_values(tol):
            token = ohm_token(mantissa, decade)
            mpn = f"RC{size}{tol}{R_PACKING[size]}-07{token}L"
            if verified.get(mpn) is False:
                continue
            literal = ohm_literal(mantissa, decade)
            body.append(
                f'#[doc("{R_DOC_YAGEO}")]\n'
                f"pub part R_{token}_{tol}_{size}: ChipResistor<{literal}, {tol_pct}>[{variant}] {{\n"
                + primary_entry("Yageo", mpn, resc(size), bindings)
                + alternate_entry(
                    "Vishay",
                    f"CRCW{size}{vishay_code(mantissa, decade)}{'FKED' if tol == 'F' else 'JNED'}",
                    resc(size),
                    bindings,
                )
                + uniroyal_entry(tol, mantissa, decade)
                + "}\n"
            )
    return "\n".join(body)


# --------------------------------------------------------------------------
# Resistors — UNI-ROYAL (UniOhm) thick-film chip resistors
#
# Shared by the B1 alternate generator and the catalog dry-run report.
#
# The rule is transcribed from UNI-ROYAL's datasheet "Thick Film Chip
# Resistors", Chip Series, file SMD-SP-001, V.11 of Mar.17,2026 (12 pages).
# tools/passive_data/uniroyal_chip_series.evidence.md records its URL and
# SHA-256 and quotes the passages; the PDF is not in this repository. Page
# numbers below are that document's.
#
#   <size> <power> <tolerance> <value> T <reel> E       0402WGF1002TCE
#   "Part No. includes 14 codes" (p.2 §2); the document's own example is
#   0805W8J0103T5E = 0805, 1/8 W, +/-5%, 10 kohm, tape/reel of 5,000 (p.2 §3).
#
#   size       codes 1-4 (p.2 §2.1). Decoded: the sizes the library has.
#   power      codes 5-6 (p.2 §2.2): WM = 1/20 W, WG = 1/16 W, WA = 1/10 W,
#              W8 = 1/8 W, W4 = 1/4 W, W2 = 1/2 W, 07 = 3/4 W, 1W = 1 W.
#              W is "Normal Size"; at 1 W or less the 6th code is the
#              divisor ("1~G" = "1~16"). Decoded per size: the one rating
#              the resistance-range table gives the size (p.5 §6) where it
#              equals R_POWER. 0805 at 1/4 W and 1206 at 1/3 W (0.01 ohm to
#              under 0.1 ohm only) are other ratings and are not decoded.
#   tolerance  code 7 (p.2 §2.2 [sic], §3): D = +/-0.5%, F = +/-1%,
#              G = +/-2%, J = +/-5%. Decoded: F and J, the library's grades.
#   value      codes 8-11 (p.2 §2.4, §3). The 11th is the power of ten:
#              0..6, J = 10^-1, K = 10^-2, L = 10^-3, M = 10^-4, N = 10^-5,
#              P = 10^-6 (§2.4.3).
#              "<=1% (E-96 series)": three significant digits, then the
#              power of ten (§3; 1002 = 10 kohm, 220J = 22 ohm).
#              "5% (E-24 series)": a 0, two significant digits, then the
#              power of ten (§3; 0103 = 10 kohm).
#              §2.4.1 words the split by value series, not tolerance ("if
#              value belongs to standard value of E-24 series, the 8th code
#              is zero"), which read alone would put a 1% E-24 value in the
#              zero-led form. §3 and all 289 catalog rows (1%, E-24 values
#              included, e.g. 1002) use three digits at 1%, so F takes the
#              three-digit form only, J the zero-led form only, and the
#              other pairing is refused.
#              The value must lie in the size's range at that rating and
#              tolerance (p.5 §6): never above 10 Mohm, and from 1 ohm
#              (0201), 0.1 ohm (0402, 0805, 1206) or 0.01 ohm (the others).
#   T          code 12 (p.2 §2.5.1): T = Tape/Reel, the only code defined.
#   reel       code 13 (p.2 §2.5.2, §3; p.11 §12.3): the quantity for the
#              size. E = 15,000 (0201), C = 10,000 (0402), 5 = 5,000 (0603,
#              0805, 1206, 1210), 4 = 4,000 (2010, 2512).
#   E          code 14 (p.2 §2.5.3): "Special features. E = standard".
#
# STILL INFERRED: the zero-ohm jumper's part number. The document rates the
# jumper (p.5 §7: under 50 mohm, a rated and a maximum overload current per
# size) but gives no part number, value code or tolerance letter for it.
# `0000` after F is what the four jumper rows of the B1 snapshot
# (tools/sourcing_data/jlc_catalog/2026-10-30/) carry and what JLCPCB's pages
# for them state; only that spelling is decoded.
#
# The catalog check stands beside the document: of the snapshot's 295
# UNI-ROYAL rows the rule decodes 289, and all 289 agree with JLCPCB's own
# page on resistance, tolerance, rated power and package
# (`uniroyal_alternates.py --validate-pages`). The other 6 are refused: 5
# resistor arrays (4D02/4D03; the document does not cover arrays) and 1 part
# number with a suffix. Sizes 0201, 1210, 2010 and 2512 and the J letter
# rest on the document alone: the snapshot has no such row.
#
# Fail closed: only what the document defines AND the library has a resistor
# kind for is decoded. Refused: sizes 01005 and 1812, D and G, the
# low-resistance ratings, any other packing, and every value outside the
# stated range.
# --------------------------------------------------------------------------

# size -> (power code, rated power, reel code, lowest resistance in ohms)
UNIROYAL_SIZE = {
    "0201": ("WM", "50mW", "E", "1"),
    "0402": ("WG", "62.5mW", "C", "0.1"),
    "0603": ("WA", "100mW", "5", "0.01"),
    "0805": ("W8", "125mW", "5", "0.1"),
    "1206": ("W4", "250mW", "5", "0.1"),
    "1210": ("W2", "500mW", "5", "0.01"),
    "2010": ("07", "750mW", "4", "0.01"),
    "2512": ("1W", "1W", "4", "0.01"),
}
UNIROYAL_MAX_OHMS = 10_000_000
# tolerance letter -> (percent, significant digits in the value code)
UNIROYAL_TOLERANCE = {"F": ("1%", 3), "J": ("5%", 2)}
# The 11th code -> power of ten applied to the significant digits.
UNIROYAL_EXPONENT = {"P": -6, "N": -5, "M": -4, "L": -3, "K": -2, "J": -1,
                     "0": 0, "1": 1, "2": 2, "3": 3, "4": 4, "5": 5, "6": 6}
# Inferred from the catalog, not in the document: the jumper, seen after F only.
UNIROYAL_ZERO = ("F", "0000")


def _uniroyal_in_range(size, ohms):
    from decimal import Decimal

    return Decimal(UNIROYAL_SIZE[size][3]) <= ohms <= UNIROYAL_MAX_OHMS


def uniroyal_decode(mpn):
    """A UNI-ROYAL chip-resistor part number's fields, or None when unsure.

    Returns `size`, `tolerance` (the letter), `power` (rated power), `ohms`
    (a Decimal) and the library's own `mantissa` and `decade` (ohms =
    mantissa / 100 * 10**decade; both None for the zero-ohm jumper).
    """
    from decimal import Decimal

    if not isinstance(mpn, str) or len(mpn) != 14 or not mpn.isascii():
        return None
    size, power, tol, code, tail = mpn[:4], mpn[4:6], mpn[6], mpn[7:11], mpn[11:]
    known = UNIROYAL_SIZE.get(size)
    if known is None or power != known[0] or tail != f"T{known[2]}E" or tol not in UNIROYAL_TOLERANCE:
        return None
    fields = {"size": size, "tolerance": tol, "power": known[1]}
    if (tol, code) == UNIROYAL_ZERO:
        return {**fields, "ohms": Decimal(0), "mantissa": None, "decade": None}
    figures = UNIROYAL_TOLERANCE[tol][1]
    lead, digits, exponent = code[: 3 - figures], code[3 - figures:3], UNIROYAL_EXPONENT.get(code[3])
    # The significant digits start with a non-zero digit; the 5% form has one 0 before them.
    if exponent is None or lead != "0" * (3 - figures) or digits[0] not in "123456789" or not digits.isdigit():
        return None
    ohms = Decimal(int(digits)).scaleb(exponent)
    if not _uniroyal_in_range(size, ohms):
        return None
    # The library's mantissa has three digits whatever the part number spells.
    return {**fields, "ohms": ohms, "mantissa": int(digits) * 10 ** (3 - figures), "decade": exponent + figures - 1}


def uniroyal_mpn(size, tol, mantissa, decade):
    """The part number `uniroyal_decode` reads back; `mantissa` None is zero ohms."""
    from decimal import Decimal

    power, _, reel, _ = UNIROYAL_SIZE[size]
    if tol not in UNIROYAL_TOLERANCE:
        raise ValueError(tol)
    if mantissa is None:
        if tol != UNIROYAL_ZERO[0]:
            raise ValueError(tol)
        return f"{size}{power}{tol}{UNIROYAL_ZERO[1]}T{reel}E"
    figures = UNIROYAL_TOLERANCE[tol][1]
    codes = {exponent: char for char, exponent in UNIROYAL_EXPONENT.items()}
    digits, rest = divmod(mantissa, 10 ** (3 - figures))
    exponent = decade - figures + 1
    if not 100 <= mantissa <= 999 or rest or exponent not in codes:
        raise ValueError((mantissa, decade))
    if not _uniroyal_in_range(size, Decimal(digits).scaleb(exponent)):
        raise ValueError((size, mantissa, decade))
    return f"{size}{power}{tol}{'0' * (3 - figures)}{digits:0{figures}d}{codes[exponent]}T{reel}E"


# --------------------------------------------------------------------------
# Capacitors — Yageo CC series
#
# CC <size> <tolerance> <packing> <dielectric> <voltage> <process> <value>
#   tolerance J = +/-5% (C0G), K = +/-10% (X7R/X5R)
#   packing   R = paper/PE taping reel, 7 inch
#   voltage   4=4V 5=6.3V 6=10V 7=16V 8=25V 9=50V 0=100V A=200V Y=250V
#   process   BN for NP0, BB for class 2 (X7R/X5R)
#   value     EIA 3-digit code; R is the decimal point below 10 pF
# Verified against distributor listings: CC0402KRX7R7BB104 (100 nF 16 V X7R),
# CC0402JRNPO9BN101 (100 pF 50 V C0G), CC0603KRX5R6BB105 (1 uF 10 V X5R).
#
# WHICH parts exist is not derivable — it comes from the datasheets' own
# capacitance/voltage tables, frozen in tools/passive_data/yageo_mlcc.json. A
# combination absent from that file is not offered and is never emitted.
# --------------------------------------------------------------------------

C_VOLT_CODE = {
    4: "4", 6.3: "5", 10: "6", 16: "7", 25: "8", 50: "9", 100: "0", 200: "A", 250: "Y",
}  # fmt: skip

C_DIELECTRIC = {
    # name in the part number, process code, tolerance letter, tolerance spec
    "C0G": ("NPO", "BN", "J", "5%"),
    "X7R": ("X7R", "BB", "K", "10%"),
    "X5R": ("X5R", "BB", "K", "10%"),
}


def farad_token(farads):
    """`100n`, `4u7`, `15p`, `0p22` — the decimal point becomes the prefix."""
    for scale, letter in ((1e-6, "u"), (1e-9, "n"), (1e-12, "p")):
        if farads >= scale - 1e-18:
            v = farads / scale
            s = f"{v:.10g}"
            whole, _, frac = s.partition(".")
            return f"{whole}{letter}{frac}" if frac else f"{whole}{letter}"
    v = farads / 1e-12
    s = f"{v:.10g}".replace("0.", "")
    return f"0p{s}"


def farad_literal(farads):
    for scale, suffix in ((1e-6, "uF"), (1e-9, "nF"), (1e-12, "pF")):
        if farads >= scale - 1e-18:
            v = farads / scale
            return f"{v:.10g}{suffix}"
    return f"{farads / 1e-12:.10g}pF"


def eia_cap_code(farads):
    """EIA 3-digit: two significant digits + decade count; R is the point."""
    pf = farads / 1e-12
    if pf < 10:
        s = f"{pf:.10g}"
        whole, _, frac = s.partition(".")
        return f"{whole or '0'}R{frac}".ljust(3, "0")[:3] if frac else f"{whole}R0"
    digits_str = f"{pf:.10g}".replace(".", "")
    significant = digits_str.lstrip("0")[:2].ljust(2, "0")
    zeros = len(f"{int(round(pf))}") - 2
    return f"{significant}{zeros}"


def volt_token(volts):
    s = f"{volts:g}".replace(".", "V")
    return f"{s}V" if "V" not in s else s


def volt_literal(volts):
    return f"{volts:g}V"


def load_mlcc():
    import json

    path = pathlib.Path(__file__).resolve().parent / "passive_data" / "yageo_mlcc.json"
    return json.loads(path.read_text())["available"]


CAP_TOLERANCE_LETTER = {5: "J", 10: "K", 20: "M"}


def load_confirmed():
    """Part numbers Yageo's specsheet endpoint publishes, in combinations the
    datasheet tables have no row for.

    The tables say what a series covers; the endpoint says what exists. A row
    here was fetched, its first page printed the same capacitance, tolerance,
    voltage, dielectric and size that the number decodes to, and only then was
    it recorded — so these are additions to the tables, never a replacement
    for a table cell (a cell the endpoint 404s is still dropped upstream).
    """
    import json

    path = pathlib.Path(__file__).resolve().parent / "passive_data" / "yageo_confirmed.json"
    if not path.is_file():
        return []
    return json.loads(path.read_text())["parts"]


def emit_capacitors(size, available, alternates, samsung, verified, bindings, stocked=None, confirmed=()):
    variant = f"C{size}"
    rows, count = [], 0
    for key in sorted(available):
        sz, volts, diel = key.split("|")
        if sz != size:
            continue
        volts = float(volts)
        name, process, tol_letter, tol_spec = C_DIELECTRIC[diel]
        for farads in available[key]:
            mpn = (
                f"CC{size}{tol_letter}R{name}{C_VOLT_CODE[volts]}{process}{eia_cap_code(farads)}"
            )
            # The datasheet tables say what the series covers; the specsheet
            # endpoint says what actually exists. Disagreements go the safe
            # way: a part Yageo will not confirm is not a part we ship.
            if verified.get(mpn) is False:
                continue
            token = farad_token(farads)
            part = f"C_{token}_{volt_token(volts)}_{diel}_{size}"
            entries = list(alternates.get(part, []))
            key = f"{size}|{volts:g}|{diel}|{farads:.6g}"
            samsung_mpn = samsung.get(key)
            if samsung_mpn and not any(m == "Samsung" for m, _ in entries):
                entries.append(("Samsung", samsung_mpn))
            # The part number JLCPCB stocks as Basic or Preferred, when it is
            # another Samsung number for the same combination.
            stocked_mpn = (stocked or {}).get(key)
            if stocked_mpn and ("Samsung", stocked_mpn) not in entries:
                entries.append(("Samsung", stocked_mpn))
            land = capc(size, part)
            alts = "".join(alternate_entry(mfr, mpn, land, bindings) for mfr, mpn in entries)
            rows.append(
                f'#[doc("{C_DOC[diel]}")]\n'
                f"pub part {part}: MLCC<{farad_literal(farads)}, {volt_literal(volts)}, {tol_spec}>[{variant}] {{\n"
                + primary_entry("Yageo", mpn, land, bindings)
                + f"{alts}"
                f"}}\n"
            )
            count += 1
    # Combinations the tables have no row for but Yageo's own endpoint
    # publishes. Primary only: the Samsung/Murata alternates keyed by
    # (size, volts, dielectric, capacitance) carry the tolerance of the part
    # they were verified for, so attaching one here would claim a second
    # source at a tolerance nobody checked. A name that clashed with a table
    # part would be a duplicate `pub part` in this very file, which fails the
    # build — nothing silent about it.
    seen = set()
    for row in confirmed:
        if row.get("blocked") or row.get("size") != size or row.get("status") != 200:
            continue
        pct = row["tolerance_pct"]
        if pct not in CAP_TOLERANCE_LETTER:
            raise SystemExit(
                f"yageo_confirmed.json: {row['mpn']} has tolerance {pct}%, and only "
                f"{sorted(CAP_TOLERANCE_LETTER)} have a part-number letter"
            )
        name, process, _, _ = C_DIELECTRIC[row["dielectric"]]
        packing = row.get("packing", "R")
        if packing not in ("R", "K"):
            raise SystemExit(
                f"yageo_confirmed.json: {row['mpn']} has packing {packing!r}; "
                "only R (paper tape) and K (plastic tape) are known"
            )
        decodes = (
            f"CC{size}{CAP_TOLERANCE_LETTER[pct]}{packing}{name}"
            f"{C_VOLT_CODE[row['volts']]}{process}{eia_cap_code(row['farads'])}"
        )
        if decodes != row["mpn"]:
            raise SystemExit(
                f"yageo_confirmed.json: {row['mpn']} decodes to {decodes}; "
                "fix the row's fields, not the rule"
            )
        if row["mpn"] in seen:
            continue
        seen.add(row["mpn"])
        part = (
            f"C_{farad_token(row['farads'])}_{volt_token(row['volts'])}"
            f"_{row['dielectric']}_{size}"
        )
        if CAP_TOLERANCE_LETTER[pct] != C_DIELECTRIC[row["dielectric"]][2]:
            part += f"_{CAP_TOLERANCE_LETTER[pct]}"
        land = capc(size, part)
        rows.append(
            f'#[doc("{C_DOC[row["dielectric"]]}")]\n'
            f"pub part {part}: MLCC<{farad_literal(row['farads'])}, "
            f"{volt_literal(row['volts'])}, {pct:g}%>[{variant}] {{\n"
            + primary_entry("Yageo", row["mpn"], land, bindings)
            + "}\n"
        )
        count += 1
    extra = sum(
        1
        for r in confirmed
        if r.get("size") == size and not r.get("blocked") and r.get("status") == 200
    )
    note = (
        f"\n\nThe {extra} parts after them are combinations the tables omit but Yageo's own"
        "\nspecsheet endpoint publishes, each one printed on its first page in the same"
        "\nfields the number decodes to; they carry the packing letter that page prints,"
        "\nwhich is why some end in `K` (plastic tape) rather than `R` (paper tape)."
        if extra
        else ""
    )
    body = [
        header(
            f"MLCC capacitors, {size} — Yageo CC series.",
            GENERATED
            + "\n\n"
            + f"{count} parts: every (dielectric, rated voltage, capacitance) Yageo's"
            + "\nown datasheet tables list for this size, and no combination they do not."
            + note,
        )
    ]
    return "\n".join(body + rows)


FAB_PROFILE = pathlib.Path(__file__).resolve().parent / "passive_data" / "fab_profile.json"
TIGHT_GAP_MM = 0.10  # the size of the open question: lands this close are reported even without a profile


def fab_check(lands=None, profile_path=None):
    """(ok, message): every land's inter-pad gap against the committed fabrication profile.
    With no minimum committed (the value null, status "unknown") it passes and says so, never
    guessing a number, and counts the lands that sit under TIGHT_GAP_MM so the size of the
    question is visible. A minimum is either "decided" (an owner decision; its source says so) or
    "measured" (read from a committed fabrication rule; its source names that file); the status is
    printed with the number, so a decision is never read as a measurement. With a minimum, every
    land whose gap is at or under it is listed and the check fails; every land under TIGHT_GAP_MM
    is listed with its margin above the minimum in micrometres, not as a bare pass."""
    lands = LANDS if lands is None else lands
    profile = json.loads((profile_path or FAB_PROFILE).read_text(encoding="utf-8"))
    tight = sorted((name, land["gap"]) for name, land in lands.items() if land["gap"] < TIGHT_GAP_MM)
    minimum = profile["min_copper_spacing_mm"]
    if minimum is None:
        if profile["status"] != "unknown" or profile["source"] is not None:
            return False, "fab profile: a minimum is null, so status must be \"unknown\" and source null"
        return True, ("fab profile: no minimum copper spacing committed (tools/passive_data/fab_profile.json, "
                      "status unknown); %d land(s) under %.2f mm: %s" % (
                          len(tight), TIGHT_GAP_MM, ", ".join("%s (%g mm)" % t for t in tight) or "none"))
    if (isinstance(minimum, bool) or not isinstance(minimum, (int, float)) or minimum <= 0
            or profile["status"] not in ("decided", "measured")
            or not (isinstance(profile["source"], str) and profile["source"].strip())):
        return False, ("fab profile: a minimum needs a positive number in mm, status \"decided\" or "
                       "\"measured\", and a non-empty source")
    head = "fab profile: minimum copper spacing %g mm, %s (%s)" % (minimum, profile["status"], profile["source"])
    under = sorted((name, land["gap"]) for name, land in lands.items() if land["gap"] <= minimum + 1e-9)
    if under:
        return False, "%s; %d land(s) at or under it: %s" % (
            head, len(under), ", ".join("%s (%g mm)" % u for u in under))
    margins = ", ".join("%s %g mm, %d um above" % (name, gap, round((gap - minimum) * 1000)) for name, gap in tight)
    return True, "%s; every land's gap is above it; %d land(s) under %.2f mm: %s" % (
        head, len(tight), TIGHT_GAP_MM, margins or "none")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="fail if generated bytes differ")
    args = parser.parse_args()
    if not OUT.parent.parent.is_dir():
        sys.exit("run from the repository root")
    fab_ok, fab_message = fab_check()
    print(fab_message)
    if not fab_ok:
        sys.exit(fab_message)
    bindings = Bindings(ROOT)
    outputs = {OUT / "pads.cohdl": emit_pads(), OUT / "footprints.cohdl": emit_footprints()}
    verified = load_verified()
    for size in R_POWER:
        outputs[OUT / f"resistors_{size}.cohdl"] = emit_resistors(size, verified, bindings)
    available = load_mlcc()
    confirmed = load_confirmed()
    for row in confirmed:
        if row.get("blocked"):
            print(f"yageo_confirmed: {row['mpn']} not emitted — {row['blocked']}", file=sys.stderr)
    samsung = load_samsung()
    stocked = load_samsung_b1()
    cap_sizes = sorted({k.split("|")[0] for k in available} | {r["size"] for r in confirmed})
    outputs[OUT / "devices.cohdl"] = emit_devices(cap_sizes)
    for size in cap_sizes:
        outputs[OUT / f"capacitors_{size}.cohdl"] = emit_capacitors(
            size, available, VERIFIED_ALTERNATES, samsung, verified, bindings, stocked, confirmed
        )
    stale = [path for path, content in outputs.items() if not path.is_file() or path.read_text() != content]
    if args.check:
        if stale:
            sys.exit("generated passive sources are stale:\n  " + "\n  ".join(map(str, stale)))
    else:
        OUT.mkdir(parents=True, exist_ok=True)
        for path, content in outputs.items():
            path.write_text(content)
    print(f"{'checked' if args.check else 'wrote'} {len(outputs)} files under {OUT}")


if __name__ == "__main__":
    main()
