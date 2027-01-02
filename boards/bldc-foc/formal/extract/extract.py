#!/usr/bin/env python3
"""CoHDL formal-verification PoC extractor (standard library only).

Translate a CoHDL build and schema-2 clauses to Lean, then ascribe proofs.
The `cohdl` front end never writes into DIR: it copies the project into
--workdir, runs `cohdl build` and `cohdl docs` there, and reads
  out/<pkg>.net        parts (ref, value, MPN, device) and nets (ref, pad)
  docs JSON            device pin tables (pad number -> pin name)
  assembly.json        DNP population, when the project has one
Determinism: every list is sorted on a total key, numbers are exact rationals
printed in lowest terms, and no timestamps or absolute paths are emitted.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

# Both standalone entry points run with python3 -I.
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "formal"))
from board_model import Design, NetQ, extract_cohdl, write
from clauses import ClauseGenerator, write_checks, write_clauses
from lean_emit import Untranslatable
from proof_evidence import clause_key


def front_cohdl(a):
    return extract_cohdl(a, install=False)


class ClauseGen(ClauseGenerator):
    # Powered bench point, CAN dominant, PB1 released. All values are SI.
    samples = {"FocDrive": {
        ("v", "VIN"): "48", ("v", "LINK"): "47", ("v", "VDRV"): "12",
        ("v", "VDD"): "33/10", ("v", "rails::FB"): "6/5",
        ("i", "U1", "VCC"): "1/20", ("i", "U2", "PB1"): "0",
    }}
    extra_imports = ("import CohdlVerify.Contracts.Board",)
    operating = "Board.operating o design.bus_nom design.gate_min design.gate_max design.logic_min design.logic_max design.can_load"
    pull_of = "d.pullOf Board.rails"
    path_check = "Board.startupWiring"
    quantity_obligations = False


def front_clauses(a):
    write_clauses(a, ClauseGen, semiconductor_list=True)


def front_checks(a):
    write_checks(a, operating=bool(ClauseGen.operating))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("cohdl")
    c.add_argument("--source", required=True)
    c.add_argument("--design", required=True)
    c.add_argument("--out", required=True)
    c.add_argument("--const", required=True)
    c.add_argument("--cohdl", default="cohdl")
    c.add_argument("--cohdl-version", default=None, help="label only")
    c.add_argument("--workdir", required=True)
    c.add_argument("--label", default=None)
    cl = sub.add_parser("clauses")
    cl.add_argument("--contracts", required=True)
    cl.add_argument("--workdir", required=True, help="an already-built cohdl workdir (cohdl front end)")
    cl.add_argument("--design", required=True)
    cl.add_argument("--const", required=True, help="Generated.<const> the clauses are evaluated on")
    cl.add_argument("--ns", required=True)
    cl.add_argument("--out", required=True)
    cl.add_argument("--meta", required=True)
    cl.add_argument("--label", default=None)
    ck = sub.add_parser("checks")
    ck.add_argument("--meta", required=True)
    ck.add_argument("--proofs", required=True)
    ck.add_argument("--sequence-proofs", nargs=2, metavar=("PROOFS", "CHECKS"),
                    help="check sequences separately from the value-only ClauseCheck module")
    ck.add_argument("--designs", required=True)
    ck.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    if a.cmd == "cohdl":
        write(a.out, front_cohdl(a).lean(a.const))
    elif a.cmd == "clauses":
        front_clauses(a)
    elif a.cmd == "checks":
        front_checks(a)


if __name__ == "__main__":
    main()
