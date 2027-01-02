"""Regression tests for both schema-2 backends. No Lean install required."""
import contextlib
import io
import json
from pathlib import Path
import runpy
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest


ROOT = Path(__file__).resolve().parents[2]
FORMAL = ROOT / "formal"


def load_backends(entry="extract.py"):
    old_path = sys.path[:]
    try:
        return [runpy.run_path(str(folder / "extract" / entry))
                for folder in (FORMAL, ROOT / "boards/bldc-foc/formal")]
    finally:
        sys.path[:] = old_path


BACKENDS = load_backends()
REPORTS = load_backends("report.py")
RULES = runpy.run_path(str(FORMAL / "proof_evidence.py"))
AUTO = runpy.run_path(str(FORMAL / "automatic.py"))
AUDIT = runpy.run_path(str(FORMAL / "lean_audit.py"))
EMIT = runpy.run_path(str(FORMAL / "lean_emit.py"))
MODEL = runpy.run_path(str(FORMAL / "board_model.py"))
verdicts = RULES["clause_verdicts"]


def composed(*names):
    return {"ClauseCheck.Drive.composed." + name for name in names}


CHIP_EVIDENCE = composed("U1_power_proved", "U1_output_trusted")


def clause(name, kind, value=True):
    return dict(name=name, kind=kind, text=name, span=dict(file="test", line=1),
                expr=dict(op="bool", value=value), source="datasheet" if kind == "ensures" else None)


def fixture(backend):
    design = backend["Design"]("D", "test")
    inst = dict(path="D::chip", designator="U1", device="Chip", pins={})
    design.parts["U1"] = dict(fitted=True, pins={}, value="IC")
    chip = dict(kind="device", path="Chip", clauses=[clause("power", "requires", False),
                                                   clause("output", "ensures")])
    top = dict(kind="design", path="D", clauses=[clause("safe", "theorem")])
    top["clauses"][0]["expr"] = dict(op="ref", target=dict(kind="clause", decl_kind="device",
                                                           via="chip", name="output"))
    doc = dict(schema_version=2, design="D", declarations=[chip, top], instances=[inst],
               bindings=[dict(node="D", kind="design", instances=dict(chip=inst))])
    return doc, design


class FormalEvidence(unittest.TestCase):
    def test_nested_counterexamples_use_ancestor_inputs(self):
        for backend in BACKENDS:
            doc, design = fixture(backend)
            doc["declarations"], doc["instances"] = [], []
            doc["bindings"][0]["instances"].clear()
            for name, path in (("outer", "D::outer"), ("inner", "D::outer::inner")):
                doc["bindings"].append(dict(node=path, kind="subdesign", definition=name, instances={}))
                doc["declarations"].append(dict(kind="subdesign", path=name, clauses=[
                    clause("ready", "requires"), clause("ok", "ensures", False)]))
            text, meta = backend["ClauseGen"](doc, design, "drive", "Drive").lean("test")
            rows = {c["id"]: c for c in meta["clauses"]}
            self.assertEqual(rows["outer.ready"]["guards"], [])
            self.assertEqual(rows["outer.inner.ready"]["guards"], ["outer.ready"])
            goal = rows["outer.inner.ok"]
            self.assertEqual(goal["guards"], ["outer.inner.ready", "outer.ready"])
            self.assertIn("def «outer.inner».«ok».Refuted", text)
            prefix = "ClauseCheck.Drive."
            proof = goal["check"] + "_refuted"
            checked = {prefix + proof}
            self.assertEqual(verdicts(meta, checked)[1][goal["id"]], "unknown")
            self.assertEqual(goal["blocked"], goal["guards"])
            for req in goal["guards"]:
                name = rows[req]["check"] + "_proved"
                checked |= {prefix + name} | composed(name)
            checked |= composed(proof)
            self.assertEqual(verdicts(meta, checked)[1][goal["id"]], "refuted")
            lines = "\n".join(RULES["compose"](meta, checked, lambda s: "«" + s + "»"))
            self.assertIn("«outer.inner».«ready» o ∧ Clauses.Drive.«outer».«ready» o", lines)
            self.assertIn("obtain ⟨o, h, bad⟩", lines)
            goal["guards"] = ["outer.ok"]
            with self.assertRaisesRegex(SystemExit, "counterexample guard"):
                verdicts(meta, checked)

    def test_outer_refutation_cannot_bypass_a_child_input_through_an_alias(self):
        for backend in BACKENDS:
            doc, design = fixture(backend)
            doc["instances"] = []
            doc["bindings"][0]["instances"].clear()
            doc["bindings"].append(dict(node="D::stage", kind="subdesign", definition="Stage",
                                        instances={}, ports={}))
            ready, out = clause("input", "requires"), clause("output", "ensures", False)
            alias, goal = clause("alias", "ensures"), clause("goal", "theorem")
            alias["expr"] = dict(op="ref", target=dict(kind="clause", decl_kind="subdesign",
                                                       via="stage", name="output"))
            goal["expr"] = dict(op="ref", target=dict(kind="clause", decl_kind="design",
                                                      via=None, name="alias"))
            doc["declarations"] = [dict(kind="subdesign", path="Stage", clauses=[ready, out]),
                                   dict(kind="design", path="D", clauses=[alias, goal])]
            _, meta = backend["ClauseGen"](doc, design, "drive", "Drive").lean("test")
            rows = {c["id"]: c for c in meta["clauses"]}
            for k in ("stage.output", "design.alias", "design.goal"):
                self.assertEqual(rows[k]["guards"], ["stage.input"])
            checked = {"ClauseCheck.Drive.design_goal_refuted"}
            self.assertEqual(verdicts(meta, checked)[1]["design.goal"], "unknown")
            self.assertEqual(rows["design.goal"]["blocked"], ["stage.input"])
            checked |= {"ClauseCheck.Drive.stage_input_proved"} | composed("stage_input_proved", "design_goal_refuted")
            self.assertEqual(verdicts(meta, checked)[1]["design.goal"], "refuted")

            # An observation can satisfy the sample while falsifying the
            # child output at an allowed endpoint. A local projection of
            # that output into its aliases is conditional on the very fact
            # under test. The point must inherit the child's input guard.
            doc["bindings"][0]["nets"] = {"V": "LINE"}
            doc["bindings"][1]["ports"] = {"X": "LINE"}
            design.nets["LINE"] = {("U1", "1")}
            env = clause("environment", "requires")
            env["expr"] = dict(op="in", value=dict(op="ref", unit="Voltage",
                target=dict(kind="net", net="V", prop="voltage")),
                lo=dict(op="num", value="0"), hi=dict(op="num", value="5"))
            doc["declarations"][1]["clauses"].insert(0, env)
            out["expr"] = dict(op="le", lhs=dict(op="ref", unit="Voltage",
                target=dict(kind="port", via=None, port="X", prop="voltage")),
                rhs=dict(op="num", value="3.3"))
            gen = backend["ClauseGen"](doc, design, "drive", "Drive")
            gen.sample = {("v", "LINE"): "3"}
            _, meta = gen.lean("test")
            rows = {c["id"]: c for c in meta["clauses"]}
            chain = ["design.goal", "design.alias", "stage.output"]
            for i, k in enumerate(chain):
                self.assertEqual(rows[k]["guards"], ["stage.input"])
                origin = rows[k]["auto"]["origin"]
                self.assertEqual(origin["clauses"], chain[i:])
                self.assertEqual(origin["readings"][0]["value"], "5")
                self.assertEqual(origin["variation"]["proposed_by"], "design.environment")

    def test_definition_order_and_unavailable_queries(self):
        for backend in BACKENDS:
            doc, design = fixture(backend)
            chip, top = doc["declarations"]
            doc["bindings"][0]["nets"] = {}
            goal, middle, source = top["clauses"][0], clause("middle", "theorem"), clause("source", "theorem")
            top["clauses"] = [goal, middle, source]
            def cite(name):
                return dict(op="ref", target=dict(kind="clause", decl_kind="design", via=None, name=name))
            goal["expr"], middle["expr"] = cite("middle"), cite("source")
            def generate():
                return backend["ClauseGen"](doc, design, "drive", "Drive").lean("test")
            text, _ = generate()
            self.assertLess(text.index("def «design».«source»"), text.index("def «design».«middle»"))
            source["expr"] = cite("middle")
            with self.assertRaisesRegex(SystemExit, "cycle in clause definitions"):
                generate()
            source["expr"] = cite("missing")
            with self.assertRaisesRegex(SystemExit, "missing clause binding"):
                generate()
            source["expr"] = dict(op="ref", target=dict(kind="net", prop="voltage", net="OPEN"))
            text, meta = generate()
            self.assertNotIn("def «design».«safe»", text)
            self.assertTrue(all(c["obligation"] == "untranslatable" for c in meta["clauses"][-3:]))
            self.assertIn("design.middle", meta["clauses"][-3]["reason"])
            source["kind"] = "requires"
            with self.assertRaisesRegex(SystemExit, "unavailable trusted input"):
                generate()
            source["kind"] = "theorem"
            chip["clauses"][1]["expr"] = cite("middle")
            with self.assertRaisesRegex(SystemExit, "unavailable trusted input"):
                generate()

    def test_observed_quantities_propagate_observations_and_domain_inputs(self):
        one = dict(op="num", value="1")
        def quantity(name, via=None):
            return dict(op="ref", target=dict(kind="quantity", decl="Chip", via=via, name=name))

        for backend in BACKENDS:
            doc, design = fixture(backend)
            inst = doc["instances"][0]
            inst["pins"] = dict(VDD="V3")
            design.parts["U1"]["pins"] = {"1": "VDD"}
            design.nets = {"V3": {("U1", "1")}}
            chip, top = doc["declarations"]
            actual, scaled = clause("sense", "quantity"), clause("scaled", "quantity")
            actual["expr"] = dict(op="ref", target=dict(kind="pin", pin="VDD", prop="voltage", via=None))
            scaled["params"] = [dict(name="o")]
            scaled["expr"] = dict(op="div", lhs=dict(op="ref", target=dict(kind="bound", name="o")),
                                  rhs=quantity("sense"))
            power, derived = clause("power", "requires"), clause("derived", "requires")
            power["expr"] = dict(op="in", value=actual["expr"], lo=one, hi=dict(op="num", value="4"))
            derived["expr"] = dict(op="le", lhs=dict(quantity("scaled"), op="call", args=[one]), rhs=one)
            chip["clauses"] = [scaled, actual, power, derived]
            top["clauses"][0]["expr"] = dict(op="le", lhs=dict(quantity("scaled", "chip"), op="call",
                                                               args=[one]), rhs=one)

            def generate():
                return backend["ClauseGen"](doc, design, "drive", "Drive").lean("test")

            text, meta = generate()
            rows = {r["id"]: r for r in meta["clauses"] + meta["quantities"]}
            self.assertIn('def «U1».«sense» (o : Obs) : Rat := o.v "V3"', text)
            self.assertIn('def «U1».«scaled» (o : Obs) (arg0 : Rat) : Rat := (arg0 / («U1».«sense» o))', text)
            self.assertIn('((«U1».«scaled» o) ((1 : Rat)))', text)
            for key in ("U1.scaled", "U1.derived", "design.safe"):
                self.assertEqual(rows[key]["domain_deps"], ["U1.power"])
            domains = "\n".join(RULES["domain_checks"](meta))
            self.assertIn("∀ o : Obs, («U1».«power» o) → ((«U1».«sense» o) ≠", domains)
            self.assertNotIn("«derived»", domains)
            if rows["U1.scaled"]["obligation"] == "defined":
                self.assertIn("def «U1».«scaled».Defined : Prop := (∀ o : Obs,", text)
                declaration, = AUTO["automatic_check"](rows["U1.scaled"], "Clauses.Drive",
                                                        "U1.scaled", str, consistent=False, operating=False)
                self.assertTrue(declaration.endswith("U1.scaled.Defined := U1_scaled_domain_0"))
            self.assertFalse(rows["design.safe"]["refutable"])
            power["expr"]["value"] = quantity("sense")
            self.assertIn("ne (Within.mk h.1 h.2)", "\n".join(RULES["domain_checks"](generate()[1])))
            power["expr"]["lo"] = dict(op="num", value="0")
            with self.assertRaisesRegex(SystemExit, "cannot establish scoped"):
                list(RULES["domain_checks"](generate()[1]))
            chip["clauses"].remove(power)
            with self.assertRaisesRegex(SystemExit, "unsupported scoped"):
                generate()

    def test_current_binding_requires_all_fitted_pads_and_reviewed_net(self):
        for backend, report in zip(BACKENDS, REPORTS):
            doc, design = fixture(backend)
            inst = doc["instances"][0]
            inst["pins"] = {"BAT": "CELL"}
            design.parts["U1"]["pins"] = {"1": "BAT", "2": "BAT"}
            design.nets = {"CELL": {("U1", "1"), ("U1", "2")}}
            current = dict(op="ref", target=dict(kind="pin", via=None, pin="BAT", prop="current"))
            doc["declarations"][0]["clauses"][1]["expr"] = dict(op="le", lhs=current,
                                                                rhs=dict(op="num", value="1"))

            def generate():
                return backend["ClauseGen"](doc, design, "drive", "Drive").lean("test")

            text, meta = generate()
            self.assertIn('theorem current_pin_0 : Generated.drive.terminalNet? (.pin (sym! "U1")', text)
            self.assertIn('o.i "U1" "BAT"', text)
            with self.assertRaisesRegex(SystemExit, "missing physical binding audit"):
                verdicts(meta, set())
            verdicts(meta, {"Clauses.Drive.current_pin_0"})
            path = {"U1.output": ("U1.BAT", "CELL")}
            self.assertIn("| U1.output | U1.BAT | CELL |", report["current_report"](meta, path))
            design.nets["OTHER"] = design.nets.pop("CELL")
            inst["pins"]["BAT"] = "OTHER"
            with self.assertRaisesRegex(SystemExit, "changed current path"):
                report["current_report"](generate()[1], path)
            design.nets["OTHER"].remove(("U1", "2"))
            with self.assertRaisesRegex(SystemExit, "current binding disagrees"):
                generate()
            design.nets["CELL"] = {("U1", "2")}
            with self.assertRaisesRegex(SystemExit, "current binding disagrees"):
                generate()
            inst["pins"].clear()
            with self.assertRaisesRegex(SystemExit, "unavailable trusted input"):
                generate()
            design.parts["U1"]["fitted"] = False
            with self.assertRaisesRegex(SystemExit, "absent or DNP"):
                generate()

    def test_selected_pads_cover_referenced_foreign_instance(self):
        for backend in BACKENDS:
            doc, design = fixture(backend)
            doc["instances"] = []
            top = doc["declarations"].pop()
            doc["declarations"] = [top]
            inst = doc["bindings"][0]["instances"]["chip"]
            inst.update(device="vendor::Chip", mpn="IC01", specs={}, pins=dict(VDD="V3"),
                        pin_pads=dict(VDD=["1", "3"]))
            design.parts["U1"].update(device="Chip", mpn="IC01")
            design.nets = {"V3": {("U1", "1"), ("U1", "3")}}
            doc["required_features"] = ["selected_specs", "selected_pads"]
            target = dict(kind="pin", decl="vendor::Chip", via="chip", pin="VDD", prop="voltage")
            pin = dict(op="ref", target=target)
            top["clauses"][0]["expr"] = dict(op="eq", lhs=pin, rhs=pin)
            def generate():
                return backend["ClauseGen"](doc, design, "drive", "Drive").lean("test")
            text, meta = generate()
            self.assertIn("theorem voltage_pin_0", text)
            self.assertEqual(meta["clauses"][0]["voltage_pins"], {"U1.VDD": "V3"})
            inst["pin_pads"]["VDD"] = ["1", "1"]
            with self.assertRaisesRegex(SystemExit, "ambiguous pad"):
                generate()
            inst["pin_pads"]["VDD"] = ["1"]
            with self.assertRaisesRegex(SystemExit, "connections disagree"):
                generate()
            inst.pop("pin_pads")
            with self.assertRaisesRegex(SystemExit, "missing selected pin"):
                generate()

    def test_observations_use_only_projectable_hypotheses(self):
        def net(name):
            return dict(op="ref", target=dict(kind="net", prop="voltage", net=name))

        def window(name, lo, hi):
            return dict(op="in", value=net(name), lo=dict(op="num", value=lo), hi=dict(op="num", value=hi))

        for backend in BACKENDS:
            doc, design = fixture(backend)
            doc["bindings"][0]["nets"] = dict(IN="BUS", ALIAS="BUS", OTHER="AUX")
            design.nets = {"BUS": set(), "AUX": set()}
            req, goal = clause("mode", "requires"), clause("load", "theorem")
            doc["declarations"][1]["clauses"] = [req, goal]
            goal["expr"] = window("ALIAS", "2", "5")

            def plan(hyp):
                req["expr"] = hyp
                _, meta = backend["ClauseGen"](doc, design, "drive", "Drive").lean("test")
                return next(c for c in meta["clauses"] if c["id"] == "design.load").get("auto")

            valid = window("IN", "3", "4")
            inferred = plan(valid)
            self.assertTrue(inferred["observed"])
            self.assertIn("Within.mk h.1 h.2", AUTO["certificate"](inferred["tree"]))
            self.assertIsNone(plan(window("OTHER", "3", "4")))
            for op in ("or", "implies"):
                self.assertIsNone(plan(dict(op=op, lhs=valid, rhs=valid)))
            # Overlap is inconclusive. A rail satisfying the admitted window
            # need not attain either outside endpoint in the complete model.
            overlap = plan(window("IN", "1", "4"))
            with self.assertRaises(AUTO["Unsupported"]):
                AUTO["certificate"](overlap["tree"])
            goal["expr"] = dict(op="eq", lhs=net("IN"), rhs=net("ALIAS"))
            self.assertEqual(AUTO["certificate"](plan(valid)["tree"]), "rfl")
            goal["expr"]["rhs"] = net("OTHER")
            self.assertIsNone(plan(valid))

    def test_interval_transfers_need_independent_inputs(self):
        num = lambda n: dict(op="num", value=str(n))
        net = lambda n: dict(op="ref", target=dict(kind="net", net=n, prop="voltage"))
        window = lambda n, lo, hi: dict(op="in", value=net(n), lo=lo, hi=hi)
        link = window("OUT", net("MID"), dict(op="mul", lhs=net("MID"), rhs=num(2)))
        source = window("IN", num(2), num(3))
        middle = window("MID", net("IN"), net("IN"))
        for backend in BACKENDS:
            doc, design = fixture(backend)
            doc["bindings"][0]["nets"] = dict(IN="A", MID="B", OUT="C")
            design.nets = {n: set() for n in "ABC"}
            req, goal = clause("operating", "requires"), clause("regulated", "theorem")
            doc["declarations"][1]["clauses"] = [req, goal]
            goal["expr"] = window("OUT", num(2), num(6))

            def proposed(start):
                req["expr"] = dict(op="and", lhs=link, rhs=dict(op="and", lhs=middle, rhs=start))
                _, meta = backend["ClauseGen"](doc, design, "drive", "Drive").lean("test")
                return next(c for c in meta["clauses"] if c["id"] == "design.regulated").get("auto")

            proof = AUTO["certificate"](proposed(source)["tree"])
            self.assertIn("transfer (transfer", proof)
            self.assertIn("Within.mk h.2.2.1 h.2.2.2", proof)
            wider = dict(op="le", lhs=net("IN"), rhs=num(9))
            projected = proposed(dict(op="and", lhs=wider, rhs=source))
            self.assertIn("Within.mk h.2.2.2.1 h.2.2.2.2", AUTO["certificate"](projected["tree"]))
            self.assertIsNone(proposed(window("IN", net("OUT"), net("OUT"))))
            self.assertIsNone(proposed(window("IN", num(3), num(2))))
            goal["expr"]["hi"] = num(5)
            with self.assertRaises(AUTO["Unsupported"]):
                AUTO["certificate"](proposed(source)["tree"])

    def test_existential_upper_bound_must_hold_for_every_witness(self):
        num = lambda n: dict(op="num", value=str(n))
        limit = dict(op="ref", target=dict(kind="bound", name="k"))
        voltage = dict(op="ref", target=dict(kind="net", prop="voltage", net="OUT"))
        relation = dict(op="in", value=voltage, lo=num(0),
                        hi=dict(op="mul", lhs=limit, rhs=num(2)))
        for backend in BACKENDS:
            doc, design = fixture(backend)
            doc["bindings"][0]["nets"] = dict(OUT="BUS")
            design.nets = {"BUS": set()}
            req, goal = clause("regulator", "requires"), clause("limit", "theorem")
            doc["declarations"][1]["clauses"] = [req, goal]

            def proposed(maximum, connective="and"):
                body = dict(op=connective, lhs=dict(op="bool", value=True), rhs=relation)
                req["expr"] = dict(op="exists", var="k", lo=num(1), hi=num(4), body=body)
                goal["expr"] = dict(op="le", lhs=voltage, rhs=num(maximum))
                _, meta = backend["ClauseGen"](doc, design, "drive", "Drive").lean("test")
                return next(c for c in meta["clauses"] if c["id"] == "design.limit").get("auto")

            proof = AUTO["certificate"](proposed(8)["tree"])
            self.assertIn("forWitness h", proof)
            self.assertIn("Rat.le_trans body.2.2", proof)
            with self.assertRaises(AUTO["Unsupported"]):
                AUTO["certificate"](proposed(7)["tree"])
            self.assertIsNone(proposed(8, "or"))
            self.assertIsNone(proposed(8, "implies"))

    def test_certificate_limit_counts_repeated_subtrees(self):
        tree = ["range", "0", "1", [1]]
        for _ in range(20):
            tree = ["transfer", tree, tree, [2]]
        with self.assertRaises(AUTO["Unsupported"]):
            AUTO["check_size"](tree)

    def test_projection_is_data_and_cannot_inject_tactics(self):
        for path in ([True], [3], [-1], "h", ["1\n  sorry"]):
            with self.assertRaises(AUTO["Unsupported"]):
                AUTO["certificate"](["given", path])
        self.assertEqual(AUTO["certificate"](["given", [2, 1]]), "h.2.1")

    def test_required_features_and_supplier_primary_binding(self):
        for backend in BACKENDS:
            doc, design = fixture(backend)
            inst = doc["instances"][0]
            inst.update(part="Adj", mpn="A", mfr="M", specs={})
            design.parts["U1"]["mpn"] = "A"
            row = dict(path=inst["path"], part="Adj", mpn="A", mfr="M", entry="primary", designator="U1")
            supplier = dict(supplier="stock", instances=[row])
            doc.update(required_features=["selected_specs", "supplier_selections"], supplier_selections=[supplier])

            def run():
                return backend["ClauseGen"](doc, design, "drive", "Drive").lean("test")

            run()
            for key, value in (("entry", "alt"), ("entry", "unselected"), ("mpn", "B"), ("mfr", "N"),
                               ("part", "Other"), ("designator", "U8")):
                supplier["instances"] = [dict(row, **{key: value})]
                with self.assertRaisesRegex(SystemExit, "primary"):
                    run()
            for rows in ([], [row, row]):
                supplier["instances"] = rows
                with self.assertRaisesRegex(SystemExit, "supplier instance"):
                    run()
            supplier["instances"] = [row]
            doc["required_features"].append("unrecognized")
            with self.assertRaisesRegex(SystemExit, "unsupported contract features"):
                run()
            doc["required_features"] = ["selected_specs"]
            with self.assertRaisesRegex(SystemExit, "supplier_selections"):
                run()

    def test_external_mpn_guard_and_expanded_call_scope(self):
        for backend in BACKENDS:
            doc, design = fixture(backend)
            inst = doc["instances"][0]
            inst.update(part="Adj", mpn="A", specs={}, path="D::call::chip_0")
            doc["bindings"][0]["instances"] = {"call::chip_0": inst}
            design.parts["U1"]["mpn"] = "A"
            doc["declarations"][1]["clauses"] = []
            guard = dict(clauses=["feedback"], mpn="A")
            doc["required_features"] = ["selected_specs", "part_contracts", "external_part_contracts"]
            doc["declarations"].append(dict(kind="part", path="Adj", device="Chip", mpn="A",
                                            clauses=[clause("feedback", "ensures")], contract_for=guard))
            gen = backend["ClauseGen"](doc, design, "drive", "Drive")
            _, meta = gen.lean("test")
            self.assertEqual(gen.by_lean["U1"]["node"], "D")
            self.assertTrue(next(c for c in meta["clauses"] if c["id"] == "U1.feedback")["external"])
            for invalid in (dict(mpn="X"), dict(clauses=["unreviewed"])):
                doc["declarations"][-1]["contract_for"] = dict(guard, **invalid)
                with self.assertRaisesRegex(SystemExit, "external contract"):
                    backend["ClauseGen"](doc, design, "drive", "Drive").lean("test")

    def test_sequence_assumption_reads_later_item(self):
        vin = dict(op="ref", target=dict(kind="seq_item", item="input", name="VIN"))
        span = dict(file="test", line=1)
        invariant = dict(item="invariant", name="safe", under=["fw"], expr=vin, text="safe", span=span)
        seq = dict(name="up", span=span, items=[
            invariant, dict(item="assume", name="fw", net="EN", values=["high"], when=vin),
            dict(item="input", net="VIN"),
            dict(item="controller", inst="chip", path="D::chip", designator="U1",
                 drives=["EN"], supply=vin, text="controller chip"),
        ])
        for backend in BACKENDS:
            doc, design = fixture(backend)
            doc["bindings"][0]["nets"] = {"VIN": "VIN", "EN": "EN"}
            doc["bindings"][0]["instances"]["chip"]["mpn"] = "CHIP"
            gen = backend["ClauseGen"](doc, design, "drive", "Drive")
            lines = []
            meta = gen.sequence(seq, lines)
            self.assertEqual(meta["assumes"], ["fw"])
            self.assertIn("  assumes := [⟨0, [Seq.high], (.item 0)⟩]", lines)
            self.assertIn("def seq.«up».«safe».under : List Nat := [0]", lines)
            signals = dict(seq, items=[seq["items"][2], dict(invariant, under=[])])
            lines = []
            gen.sequence(signals, lines)
            self.assertIn('  seq.«up».bindings.check d (seq.«up».model []) [.input "VIN"]', lines)

    def test_malformed_scalar_and_drive_values_cannot_change_the_claim(self):
        for backend in BACKENDS:
            doc, design = fixture(backend)
            expr = doc["declarations"][0]["clauses"][0]["expr"]
            for wrong in ("false", 0, 1, None):
                expr["value"] = wrong
                with self.assertRaisesRegex(SystemExit, "Boolean"):
                    backend["ClauseGen"](doc, design, "drive", "Drive").lean("test")
            for wrong in (True, 1, 0.25, "1e9", "nan", "1/3"):
                expr.update(op="num", value=wrong)
                with self.assertRaisesRegex(SystemExit, "decimal"):
                    backend["ClauseGen"](doc, design, "drive", "Drive").lean("test")

            doc, design = fixture(backend)
            root = doc["bindings"][0]
            root["nets"] = {"VIN": "VIN", "EN": "EN"}
            root["instances"]["chip"]["mpn"] = "CHIP"
            gen = backend["ClauseGen"](doc, design, "drive", "Drive")
            vin = dict(op="ref", target=dict(kind="seq_item", item="input", name="VIN"))
            ctrl = dict(item="controller", inst="chip", path="D::chip", designator="U1",
                        supply=vin, drives=["EN"], text="controller chip")
            span = dict(file="test", line=1)
            assume = dict(item="assume", name="fw", net="EN", when=vin, values=["high"])
            inv = dict(item="invariant", name="ok", under=["fw"], expr=vin, text="ok", span=span)
            seq = dict(name="up", span=span, items=[dict(item="input", net="VIN"), ctrl, assume, inv])
            for values in (["invalid"], ["low", "low"], [], "high"):
                assume["values"] = values
                with self.assertRaisesRegex(backend["Untranslatable"], "level"):
                    gen.sequence(seq, [])
            assume["values"] = ["float", "low", "high"]
            gen.sequence(seq, [])
            for under in (["fw", "fw"], ["missing"], "fw"):
                inv["under"] = under
                with self.assertRaisesRegex(backend["Untranslatable"], "invalid assumptions"):
                    gen.sequence(seq, [])

    def test_controller_identity_and_physical_nets(self):
        span = dict(file="test", line=1)
        vin = dict(op="ref", target=dict(kind="seq_item", item="input", name="VIN"))
        ctrl = dict(item="controller", inst="chip", path="D::chip", designator="U1",
                    supply=vin, drives=["EN"], text="controller chip")
        for backend in BACKENDS:
            doc, design = fixture(backend)
            binding = doc["bindings"][0]
            binding["instances"]["chip"]["mpn"] = "CHIP"
            binding["nets"] = {"VIN": "VBUS", "EN": "ACTUAL_EN"}
            gen = backend["ClauseGen"](doc, design, "drive", "Drive")

            def emit(controller):
                lines = []
                gen.sequence(dict(name="up", span=span, items=[dict(item="input", net="VIN"), controller]), lines)
                return "\n".join(lines)

            text = emit(ctrl)
            self.assertIn('(.net (sym! "VBUS")), (.controller (sym! "U1") (sym! "CHIP"))', text)
            self.assertIn('drives := [(sym! "ACTUAL_EN")]', text)
            self.assertIn("bindings.drives.map", text)
            for change in (dict(designator="U2"), dict(path="D::other"), dict(inst="other")):
                with self.assertRaisesRegex(backend["Untranslatable"], "controller binding"):
                    emit(dict(ctrl, **change))
            binding["nets"]["EN"] = "VBUS"
            with self.assertRaisesRegex(backend["Untranslatable"], "aliased"):
                emit(ctrl)
            del binding["nets"]["EN"]
            with self.assertRaisesRegex(backend["Untranslatable"], "missing IR net"):
                emit(ctrl)

    def test_value_module_can_be_checked_without_importing_sequence_proofs(self):
        vin = dict(op="ref", target=dict(kind="seq_item", item="input", name="VIN"))
        span = dict(file="test", line=1)
        with TemporaryDirectory() as tmp:
            values = Path(tmp) / "ClauseProofs.lean"
            sequences = Path(tmp) / "SequenceProofs.lean"
            checks = Path(tmp) / "SequenceCheck.lean"
            args = SimpleNamespace(meta=Path(tmp)/"meta", proofs=values, designs="drive",
                                   out=Path(tmp)/"ClauseCheck.lean", sequence_proofs=(sequences, checks))
            values.write_text("namespace Clauses.Drive\ntheorem consistent : Consistent := witness\n")
            sequences.write_text("namespace Clauses.Drive.seq.«up»\ntheorem wiring_drive : P := w\n"
                                 "theorem «safe».holds_drive : S := s\n")
            for backend in BACKENDS:
                doc, design = fixture(backend)
                doc["bindings"][0]["nets"] = {"VIN": "VIN"}
                doc["sequences"] = [dict(name="up", span=span, items=[
                    dict(item="input", net="VIN"),
                    dict(item="invariant", name="safe", under=[], expr=vin, text="safe", span=span)])]
                _, meta = backend["ClauseGen"](doc, design, "drive", "Drive").lean("test")
                args.meta.write_text(json.dumps(meta))
                backend["front_checks"](args)
                self.assertIn("theorem consistent", args.out.read_text())
                self.assertIn(AUDIT["proof_input_digest"](meta), args.out.read_text())
                self.assertNotIn("SequenceProofs", args.out.read_text())
                self.assertNotIn("seq_up_wiring_drive", args.out.read_text())
                self.assertIn("import ClauseCheck\nimport SequenceProofs", checks.read_text())
                self.assertIn("theorem seq_up_wiring_drive", checks.read_text())
                self.assertIn("theorem seq_up_safe_holds_drive", checks.read_text())
                with self.assertRaisesRegex(SystemExit, "different output"):
                    backend["front_checks"](SimpleNamespace(**dict(vars(args), sequence_proofs=(sequences, args.out))))

    def test_diagnostics_cannot_omit_specification_or_attachment_checks(self):
        for backend in BACKENDS:
            doc, design = fixture(backend)
            _, meta = backend["ClauseGen"](doc, design, "drive", "Drive").lean("test")
            meta["selected_specs"] = {"R1.tolerance": {}}
            meta["resistance_paths"] = {"path(VDD,GND).resistance": {}}
            meta["clauses"][0]["attachment"] = "ChipPN"
            checked = {"Clauses.Drive.t.«R1.tolerance».eq",
                       "Clauses.Drive.t.«path(VDD,GND).resistance».eq", "Clauses.Drive.attached_part_0"}
            verdicts(meta, checked)
            for name in checked:
                with self.assertRaisesRegex(SystemExit, "missing .* audit"):
                    verdicts(meta, checked - {name})

    def test_sequence_evidence_is_design_specific(self):
        verdict = RULES["sequence_verdict"]
        prefix = "ClauseCheck.RevB."
        seq, inv = dict(name="boot"), dict(check="seq_boot_reset")
        wire = prefix + "seq_boot_wiring_revA"
        yes, no = (prefix + "seq_boot_reset_" + suffix for suffix in ("holds_revA", "fails_revA"))
        def result(checked):
            return verdict(checked, prefix, seq, inv, "revA")

        self.assertEqual(result({wire, yes}), ("proved", yes))
        self.assertEqual(result({wire, no}), ("refuted", no))
        for checked in ({wire}, {yes}, {no}, {wire, yes.replace("revA", "revB")}):
            self.assertEqual(result(checked)[0], "unknown")
        with self.assertRaisesRegex(SystemExit, "conflicting"):
            result({wire, yes, no})

    def test_sequence_scope_preserves_hardware_only_claims(self):
        check = RULES["require_sequence_scope"]
        expected = {"reset": (), "delay": ("enable", "hold")}
        seq = dict(name="boot", assumes=["enable", "hold"],
                   invariants=[dict(name="reset", under=[]), dict(name="delay", under=["hold", "enable"])])
        meta = dict(sequences=[seq])
        check(meta, "boot", expected)
        with self.assertRaisesRegex(SystemExit, "missing sequence"):
            check(dict(sequences=[]), "boot", expected)
        seq["invariants"][0]["under"] = ["enable"]
        with self.assertRaisesRegex(SystemExit, "firmware assumptions"):
            check(meta, "boot", expected)
        seq["invariants"].pop(0)
        with self.assertRaisesRegex(SystemExit, "missing invariant"):
            check(meta, "boot", expected)

    def test_only_audited_automatic_proofs_earn_credit(self):
        for backend in BACKENDS:
            doc, design = fixture(backend)
            doc["declarations"][0]["clauses"][0]["expr"] = dict(
                op="lt", lhs=dict(op="num", value="1"), rhs=dict(op="num", value="2"))
            _, meta = backend["ClauseGen"](doc, design, "drive", "Drive").lean("test")
            req, guarantee, goal = meta["clauses"]
            self.assertIn("auto", req)
            self.assertNotIn("auto", guarantee)
            checked = {"ClauseCheck.Drive.design_safe_proved"}
            self.assertEqual(verdicts(meta, checked)[1][goal["id"]], "unknown")
            checked.add("ClauseCheck.Drive.auto.U1_power_proved")
            with self.assertRaisesRegex(SystemExit, "missing composed"):
                verdicts(meta, checked)
            audited = checked | CHIP_EVIDENCE | composed("design_safe_proved")
            self.assertEqual(verdicts(meta, audited)[1][goal["id"]], "proved")
            self.assertTrue(req["automatic"])
            with self.assertRaisesRegex(SystemExit, "conflicting"):
                verdicts(meta, checked | {"ClauseCheck.Drive.U1_power_refuted"})
            with self.assertRaisesRegex(SystemExit, "unexpected automatic"):
                verdicts(meta, checked | {"ClauseCheck.Drive.auto.U1_output_proved"})
            req["deps"] = ["U1.output"]
            self.assertEqual(set(verdicts(meta, checked)[1].values()), {"unknown"})
            with self.assertRaisesRegex(SystemExit, "unexpected composed"):
                verdicts(meta, audited)

    def test_automatic_endpoints_require_flat_witness_and_valid_domain(self):
        for backend in BACKENDS:
            with self.subTest(backend=backend["__file__"]), TemporaryDirectory() as tmp:
                doc, design = fixture(backend)
                one, two = dict(op="num", value="1"), dict(op="num", value="2")
                x = dict(op="ref", target=dict(kind="bound", name="x"))
                expr = dict(op="forall", var="x", lo=one, hi=two,
                            body=dict(op="lt", lhs=x, rhs=two))
                doc["declarations"][1]["clauses"][0]["expr"] = expr
                args = SimpleNamespace(meta=Path(tmp)/"meta", proofs=Path(tmp)/"proofs",
                                       out=Path(tmp)/"out", designs="drive")

                def generate(proofs=""):
                    _, meta = backend["ClauseGen"](doc, design, "drive", "Drive").lean("test")
                    args.meta.write_text(json.dumps(meta))
                    args.proofs.write_text("namespace Clauses.Drive\n" + proofs + "\nend Clauses.Drive\n")
                    backend["front_checks"](args)
                    return meta, args.out.read_text()

                self.assertNotIn("auto.design_safe_refuted", generate()[1])
                consistent = "theorem consistent : Consistent := witness"
                meta, text = generate(consistent)
                self.assertIn("theorem auto.design_safe_refuted", text)
                self.assertIn("bad (2 : Rat)", text)
                checked = {"ClauseCheck.Drive.auto.design_safe_refuted"}
                with self.assertRaisesRegex(SystemExit, "missing arithmetic domain"):
                    verdicts(meta, checked)
                checked.update({"ClauseCheck.Drive.design_safe_domain", "ClauseCheck.Drive.U1_power_proved"})
                checked |= CHIP_EVIDENCE | composed("design_safe_refuted")
                self.assertEqual(verdicts(meta, checked)[1]["design.safe"], "refuted")
                manual = consistent + "\ntheorem «design».«safe».refuted : design.safe.Refuted := witness"
                self.assertNotIn("theorem auto.design_safe_", generate(manual)[1])
                expr["body"]["op"] = "le"
                self.assertIn("theorem auto.design_safe_proved", generate()[1])
                expr["body"]["lhs"] = dict(op="mul", lhs=x, rhs=x)
                self.assertIn("theorem auto.design_safe_refuted", generate(consistent)[1])
                expr["body"]["rhs"] = dict(op="num", value="4")
                self.assertIn("theorem auto.design_safe_proved", generate(consistent)[1])
                expr["body"] = dict(op="le", lhs=dict(op="sub", lhs=x, rhs=x),
                                    rhs=dict(op="num", value="0"))
                self.assertIn("theorem auto.design_safe_proved", generate(consistent)[1])
                expr["body"]["lhs"] = dict(op="sub", lhs=dict(op="add", lhs=x, rhs=one), rhs=x)
                expr["body"]["rhs"] = one
                self.assertIn("Affine.le", generate(consistent)[1])

    def test_observed_refutation_needs_readings_and_a_flat_point(self):
        for backend, reporter in zip(BACKENDS, REPORTS):
            doc, design = fixture(backend)
            doc["instances"][0]["pins"] = dict(VDD="V12")
            design.parts["U1"]["pins"] = {"1": "VDD"}
            design.nets = {"V12": {("U1", "1")}}
            chip, top = doc["declarations"]
            req, guarantee = chip["clauses"]
            chip["clauses"] = [req]
            supply = dict(kind="pin", pin="VDD", prop="voltage", via=None)
            req["expr"] = dict(op="le", lhs=dict(op="ref", unit="Voltage", target=supply),
                               rhs=dict(op="num", value="3.6"))
            env = clause("input", "requires")
            env["expr"] = dict(op="in", value=dict(op="ref", target=dict(supply, via="chip")),
                               lo=dict(op="num", value="0"), hi=dict(op="num", value="12"))
            top["clauses"] = [env]

            def generate(readings):
                gen = backend["ClauseGen"](doc, design, "drive", "Drive")
                gen.sample = readings
                _, meta = gen.lean("test")
                return meta, next(r for r in meta["clauses"] if r["id"] == "U1.power")

            def check(r, flat=True, consistent=True):
                return "\n".join(AUTO["automatic_check"](r, "Clauses.Drive", "U1.power", str,
                    consistent=consistent, operating=False, flat_sample=flat))

            for sample in ({}, {("v", "V3"): "12"}):
                self.assertFalse(check(generate(sample)[1]))
            nominal = {("v", "V12"): "33/10"}
            varied, endpoint = generate(nominal)
            self.assertEqual(endpoint["auto"]["origin"]["variation"], dict(
                field=["v", "V12"], original="33/10", proposed_by="design.input",
                rechecked=["design.input"], witnesses={}))
            self.assertIn('auto.U1_power_observation.v "V12" = (12 : Rat)', check(endpoint))
            self.assertIn('sample.v "V12" = (33/10 : Rat)', check(endpoint))
            self.assertFalse(check(endpoint, flat=False))
            self.assertEqual(nominal, {("v", "V12"): "33/10"})
            # A second assumption excludes 12 V. Neither a good sample nor
            # an infeasible failure may receive refutation credit.
            limit = clause("limit", "requires")
            limit["expr"] = dict(op="lt", lhs=env["expr"]["value"], rhs=dict(op="num", value="3.5"))
            top["clauses"].append(limit)
            self.assertNotIn("refuted", check(generate(nominal)[1]))
            # Now both assumptions admit 5 V. The second constraint is
            # active and the first must be checked again as well.
            limit["expr"].update(op="le", rhs=dict(op="num", value="5"))
            smaller = generate(nominal)[1]["auto"]["origin"]
            self.assertEqual(smaller["readings"][0]["value"], "5")
            self.assertEqual(smaller["variation"]["rechecked"], ["design.input", "design.limit"])
            top["clauses"].pop()
            point = {("v", "V12"): "12"}
            meta, power = generate(point)
            self.assertFalse(check(power, flat=False))
            self.assertFalse(check(power, consistent=False))
            self.assertIn('sample.v "V12" = (12 : Rat)', check(power))
            self.assertIn("Clauses.Drive.flat_sample", check(power))
            self.assertIn("refute bad (12 : Rat) (18/5 : Rat)", check(power))
            prefix = "ClauseCheck.Drive.auto.U1_power"
            checked = {prefix + "_refuted", "ClauseCheck.Drive.consistent", "Clauses.Drive.voltage_pin_0"}
            with self.assertRaisesRegex(SystemExit, "unpaired sample"):
                verdicts(meta, checked)
            checked.add(prefix + "_at_sample")
            with self.assertRaisesRegex(SystemExit, "unpaired sample"):
                verdicts(meta, checked - {prefix + "_refuted"})
            admitted = checked | composed("design_input_trusted", "U1_power_refuted")

            def report(meta, audited):
                raw, eff = verdicts(meta, audited)
                data = reporter["evidence"](meta, audited, raw, eff, ("drive",))
                return next(r for r in data["clauses"] if r["id"] == "U1.power")

            row = report(meta, admitted)
            self.assertEqual(row["verdict"], "refuted")
            self.assertEqual(report(varied, admitted)["witness_source"], endpoint["auto"]["origin"])
            plan = endpoint["auto"]
            change = plan["origin"]["variation"]
            for obj, field, invalid in (
                (plan, "flat_inputs", []), (plan["flat_inputs"][0], "clause", "design.other"),
                (change, "field", ["v", "V3"]), (change, "original", "12"),
                (change, "witnesses", {"design.input": {"value": "5"}}),
                (change, "proposed_by", "U1.output"), (change, "rechecked", []),
            ):
                old, obj[field] = obj[field], invalid
                with self.assertRaisesRegex(SystemExit, "inconsistent observation change"):
                    verdicts(varied, admitted)
                obj[field] = old
            self.assertIn(row["sample_proof"], admitted)
            self.assertEqual(row["witness_source"]["readings"],
                             [dict(net="V12", unit="Voltage", value="12", pins=["U1.VDD"])])
            # The very supply being refuted is a prerequisite of this output.
            chip["clauses"].append(guarantee)
            blocked = report(generate(point)[0], checked | composed("design_input_trusted"))
            self.assertEqual(blocked["verdict"], "unknown")
            self.assertEqual(blocked["blocked"], ["U1.output"])
            self.assertNotIn("witness", blocked)
            self.assertEqual(blocked["local_example"]["witness"], row["witness"])
            self.assertNotIn("composed", blocked)
            # A named reading does not by itself provide trusted coverage.
            top["clauses"] = []
            uncovered = generate(point)[1]
            self.assertFalse(uncovered["refutable"])
            self.assertFalse(check(uncovered))

    def test_reject_unknown_unbound_or_mislabeled_contracts(self):
        for backend in BACKENDS:
            doc, design = fixture(backend)

            def generate():
                return backend["ClauseGen"](doc, design, "drive", "Drive").lean("test")

            for kind in ("device", "part", "subdesign", "design", "unexpected"):
                doc["declarations"].append(dict(kind=kind, path="Unused", clauses=[clause("x", "requires")]))
                with self.subTest(kind=kind), self.assertRaisesRegex(SystemExit, "contract declaration"):
                    generate()
                doc["declarations"].pop()
            c = doc["declarations"][0]["clauses"][0]
            c["kind"] = "unsupported"
            with self.assertRaisesRegex(SystemExit, "unsupported clause kind"):
                generate()
            c.update(kind="requires", decl_kind="device", decl="NotChip")
            with self.assertRaisesRegex(SystemExit, "mismatched clause owner"):
                generate()
            c["decl"] = "Chip"
            design.name = "WrongBoard"
            with self.assertRaisesRegex(SystemExit, "does not match board"):
                generate()

    def test_contract_and_board_inputs_cannot_overwrite_earlier_values(self):
        reader = MODEL["checked_json"]
        with self.assertRaisesRegex(SystemExit, "duplicate JSON key"):
            reader('{"bindings":[{"instances":{"u":{}, "u":{}}}]}', "contracts")
        with self.assertRaisesRegex(SystemExit, "invalid JSON number"):
            reader('{"rating":NaN}', "contracts")
        for src in ('(export) (export)', '(export', '(export))', '(comp "open)', '(node "closed\\'):
            with self.subTest(src=src), self.assertRaisesRegex(SystemExit, "S-expression"):
                MODEL["parse_sexpr"](src)
        with TemporaryDirectory() as tmp:
            work = Path(tmp)
            (work / "cohdl.toml").write_text('[package]\nname = "example"\n')
            (work / "out-docs.json").write_text('{}')
            (work / "out").mkdir()
            net = work / "out/example.net"
            comp = '(comp (ref "R1") (value "100ohm") (libsource (part "R")))'
            for parts, nets, error in ((comp + comp, "", "component"), (comp, "(net (name V))" * 2, "net V")):
                net.write_text(f"(export (components {parts}) (nets {nets}))")
                with self.assertRaisesRegex(SystemExit, "duplicate netlist " + error):
                    MODEL["parse_built"](work, "Test", "fixture")
            (work / "out/example-contracts.json").write_text('{"design":"Test"}')
            with self.assertRaisesRegex(SystemExit, "does not match the artifact"):
                MODEL["parse_built"](work, "Test", "fixture", contracts=b'{"design":"Old"}')

    def test_duplicate_kicad_references_and_conflicting_bom_are_rejected(self):
        with TemporaryDirectory() as tmp:
            args = SimpleNamespace(pcb=Path(tmp)/"board", bom=Path(tmp)/"bom",
                                   pins_from=None, design="D", label=None)
            fp = '(footprint "F" (property "Reference" "R1") (property "Value" "100ohm"))'
            args.pcb.write_text(f"(kicad_pcb {fp} {fp})")
            args.bom.write_text("Designator,Comment\nR1,First\nR1,Other\n")
            with self.assertRaisesRegex(SystemExit, "conflicting BOM"):
                BACKENDS[0]["front_kicad"](args)
            args.bom.write_text("Designator,Comment\nR1,First\n")
            with self.assertRaisesRegex(SystemExit, "duplicate KiCad"):
                BACKENDS[0]["front_kicad"](args)

    def test_no_aliases_in_selected_bindings(self):
        for backend in BACKENDS:
            doc, design = fixture(backend)
            binding = doc["bindings"][0]
            doc["bindings"].append(binding)
            with self.assertRaisesRegex(SystemExit, "duplicate contract scope"):
                backend["ClauseGen"](doc, design, "drive", "Drive")
            doc["bindings"].pop()
            peer = dict(doc["instances"][0])
            binding["instances"]["peer"] = peer
            with self.assertRaisesRegex(SystemExit, "mismatched instance path"):
                backend["ClauseGen"](doc, design, "drive", "Drive")
            peer["path"] = "D::peer"
            with self.assertRaisesRegex(SystemExit, "ambiguous designator"):
                backend["ClauseGen"](doc, design, "drive", "Drive")

    def test_part_guarantee_is_scoped_to_the_selected_instance(self):
        for backend in BACKENDS:
            doc, design = fixture(backend)
            inst = doc["instances"][0]
            inst.update(part="Adj", mpn="A")
            design.parts["U1"]["mpn"] = "A"
            peer = dict(inst, path="D::fixed", designator="U2", part="Fixed", mpn="B")
            doc["bindings"][0]["instances"]["fixed"] = peer
            doc["instances"].append(peer)
            design.parts["U2"] = dict(design.parts["U1"], mpn="B")
            doc["declarations"].append(dict(kind="part", path="Adj", device="Chip",
                                            mpn="A", clauses=[clause("feedback", "ensures")]))
            lean, meta = backend["ClauseGen"](doc, design, "drive", "Drive").lean("test")
            rows = {c["id"]: c for c in meta["clauses"]}
            self.assertEqual(rows["U1.feedback"]["attachment"], "Adj")
            self.assertIn("U1.power", rows["U1.feedback"]["deps"])
            self.assertIn("U2.output", rows)
            self.assertNotIn("U2.feedback", rows)
            self.assertIn('fittedPart (sym! "U1") (sym! "A")', lean)
            design.parts["U1"]["mpn"] = "B"
            with self.assertRaisesRegex(SystemExit, "MPN"):
                backend["ClauseGen"](doc, design, "drive", "Drive").lean("test")
            design.parts["U1"]["mpn"] = "A"
            doc["instances"].pop(0)
            with self.assertRaisesRegex(SystemExit, "missing contract instance"):
                backend["ClauseGen"](doc, design, "drive", "Drive").lean("test")

    def test_path_tolerance_selects_the_unique_populated_resistor(self):
        for backend in BACKENDS:
            doc, design = fixture(backend)
            doc["required_features"] = ["selected_specs", "resistance_paths", "resistance_path_specs"]
            binding = doc["bindings"][0]
            binding["nets"] = {"SET": "SET", "GND": "GND"}
            doc["instances"][0]["specs"] = {}
            design.nets = {"SET": {("R1", "1"), ("R2", "1")}, "GND": {("R1", "2"), ("R2", "2")}}
            for i, grade in enumerate(("1", "5"), 1):
                name = f"R{i}"
                design.parts[name] = dict(fitted=i == 1, mpn=name, pins={}, value="3.6kohm")
                binding["instances"][name] = dict(path="D::" + name, designator=name, device="Res",
                    mpn=name, pins={}, specs={"tolerance": dict(unit="Tolerance", value=grade)})
            query = dict(op="resistor_tolerance_between", unit="Tolerance", path_spec="tolerance",
                         terminals=[dict(kind="net", net=n, prop="net") for n in ("SET", "GND")])
            top = doc["declarations"][1]["clauses"][0]
            top["expr"] = dict(op="le", lhs=query, rhs=dict(op="num", value="1"))

            def generate():
                text, meta = backend["ClauseGen"](doc, design, "drive", "Drive").lean("test")
                return text, meta, next(r for r in meta["clauses"] if r["id"] == "design.safe")

            text, meta, goal = generate()
            self.assertIn('pathTolerance? selectedSpecs [.net (sym! "SET"), .net (sym! "GND")] (sym! "R1")', text)
            self.assertEqual(goal["auto"]["tree"], ["le", "1", "1"])
            self.assertEqual(goal["specs"], ["R1.tolerance"])
            self.assertEqual(meta["resistance_paths"]["path(SET,GND).resistance"]["refs"], ["R1"])
            checks = {f"Clauses.Drive.t.«{n}».eq" for n in ("path(SET,GND).resistance", "R1.tolerance")}
            with self.assertRaisesRegex(SystemExit, "missing physical lookup audit .*tolerance"):
                verdicts(meta, checks)
            checks.add("Clauses.Drive.t.«path(SET,GND).tolerance».eq")
            verdicts(meta, checks)
            meta["resistance_paths"]["path(SET,GND).resistance"]["refs"] = ["R2"]
            with self.assertRaisesRegex(SystemExit, "mismatched resistance path"):
                verdicts(meta, checks)
            design.parts["R2"]["fitted"] = True
            self.assertFalse(generate()[2]["translatable"])
            design.parts["R1"]["fitted"] = False
            query["terminals"].reverse()
            _, meta, goal = generate()
            self.assertEqual(goal["auto"]["tree"], ["le", "5", "1"])
            self.assertEqual(goal["auto"]["origin"]["specs"], ["R2.tolerance"])
            self.assertEqual(meta["resistance_paths"]["path(GND,SET).resistance"]["tolerance_spec"], "R2.tolerance")
            for field, invalid, error in (("unit", "Resistance", "binding"), ("path_spec", "voltage_rating", "binding")):
                old, query[field] = query[field], invalid
                with self.assertRaisesRegex(SystemExit, error):
                    generate()
                query[field] = old
            binding["instances"]["R2"]["specs"].clear()
            with self.assertRaisesRegex(SystemExit, "missing selected spec"):
                generate()
            doc["required_features"].remove("resistance_path_specs")
            with self.assertRaisesRegex(SystemExit, "resistance_path_specs"):
                generate()

    def test_path_report_requires_reviewed_grades_and_their_own_audits(self):
        terminals = "U6.ISET,U6.VSS"
        path = f"path({terminals})"
        reviewed = {terminals: "R37"}
        resistance = f"Clauses.RevB.t.«{path}.resistance».eq"
        grade = f"Clauses.RevB.t.«{path}.tolerance».eq"
        checks = {resistance, grade, "Clauses.RevB.t.«R37.tolerance».eq"}
        for report in REPORTS:
            data = dict(refs=["R37"], nets=["ISET", "GND"], ohms="3600")
            meta = dict(ns="RevB", resistance_paths={path + ".resistance": data},
                        selected_specs={"R37.tolerance": dict(unit="Tolerance", value="1")})

            def render(audited=checks):
                return report["path_report"](meta, audited, reviewed, graded=reviewed)

            with self.assertRaisesRegex(SystemExit, "missing reviewed resistance grades"):
                render()
            data["tolerance_spec"] = "R37.tolerance"
            self.assertIn("`R37.tolerance` = 1%", render()[-1])
            with self.assertRaisesRegex(SystemExit, "missing path audit"):
                render(checks - {resistance})
            with self.assertRaisesRegex(SystemExit, "inconsistent path grade"):
                render(checks - {grade})
            data["tolerance_spec"] = "R38.tolerance"
            meta["selected_specs"]["R38.tolerance"] = dict(unit="Tolerance", value="1")
            with self.assertRaisesRegex(SystemExit, "inconsistent path grade"):
                render()

    def test_selected_spec_needs_fitted_mpn_unit_and_audit(self):
        for backend in BACKENDS:
            doc, design = fixture(backend)
            inst = doc["instances"][0]
            spec = dict(unit="Tolerance", value="0.5")
            inst.update(part="Adj", mpn="A", specs=dict(tolerance=spec))
            design.parts["U1"]["mpn"] = "A"
            read = dict(op="ref", unit="Tolerance", target=dict(kind="spec", via="chip", field="tolerance"))
            doc["declarations"][1]["clauses"][0]["expr"] = dict(
                op="le", lhs=read, rhs=dict(op="lit", value="1", text="1%"))
            def translate():
                return backend["ClauseGen"](doc, design, "drive", "Drive").lean("test")
            lean, meta = translate()
            self.assertEqual(meta["selected_specs"]["U1.tolerance"]["value"], "1/2")
            self.assertIn("specValue? selectedSpecs", lean)
            report = runpy.run_path(str(FORMAL / "selected_parts.py"))["selection_report"]
            with self.assertRaisesRegex(SystemExit, "audit"):
                report(meta, set(), ["U1"])
            report(meta, {"Clauses.Drive.t.«U1.tolerance».eq"}, ["U1"])
            spec["unit"] = "Voltage"
            with self.assertRaisesRegex(SystemExit, "wrong unit"):
                translate()
            spec.update(unit="Tolerance", value="100")
            with self.assertRaisesRegex(SystemExit, "relative tolerance"):
                translate()
            design.parts["U1"]["fitted"] = False
            with self.assertRaisesRegex(SystemExit, "DNP"):
                translate()

    def test_generic_parameters_need_a_selected_specification(self):
        for backend in BACKENDS:
            doc, design = fixture(backend)
            doc["required_features"] = ["selected_specs", "generic_specs"]
            inst = doc["instances"][0]
            spec = dict(parameter="R", unit="Resistance", value="3600")
            inst.update(part="R3K6", mpn="M", specs={"resistance": spec})
            design.parts["U1"].update(mpn="M", value="3.6kohm")
            target = dict(kind="generic", name="R", decl="Chip", parameter_source="selected_spec")
            param = dict(op="ref", target=target, unit="Resistance")
            doc["declarations"][0]["clauses"][0]["expr"] = dict(
                op="eq", lhs=param, rhs=dict(op="lit", text="3.6kohm", value="3600"))

            def translate():
                return backend["ClauseGen"](doc, design, "drive", "Drive").lean("test")

            code, meta = translate()
            self.assertIn("Generated.drive.partOhms?", code)
            self.assertEqual(meta["clauses"][0]["auto"]["tree"], ["eq", "3600", "3600"])
            inst["specs"]["other"] = dict(spec, value="1800")
            with self.assertRaisesRegex(SystemExit, "inconsistent specifications"):
                translate()
            del inst["specs"]["other"]
            spec["value"] = "1800"
            with self.assertRaisesRegex(SystemExit, "disagrees with fitted netlist value"):
                translate()
            spec.pop("parameter")
            unavailable = translate()[1]["clauses"][0]
            self.assertEqual(unavailable["obligation"], "untranslatable")
            self.assertNotIn("auto", unavailable)
            spec["parameter"] = "R"
            target["decl"] = "Other"
            with self.assertRaisesRegex(SystemExit, "wrong parameter owner"):
                translate()
            doc["required_features"].remove("generic_specs")
            with self.assertRaisesRegex(SystemExit, "generic_specs manifest"):
                translate()

    def test_voltage_providers_respect_scope_and_net(self):
        select = RULES["voltage_providers"]

        def guarantee(node, net="DRV", cites=()):
            return dict(scope=dict(kind="subdesign", node=node), kind="ensures", ok=True,
                        obs={("v", net)}, cites=set(cites))

        clauses = {
            "gate": guarantee("D::rails"),
            "logic": guarantee("D::rails", "VDD"),
            "load": guarantee("D::leg"),
            "nested": guarantee("D::rails::stage"),
            "other": guarantee("D::other::stage"),
            "self": guarantee("D::rails", cites=[("U5", "supply")]),
        }
        device = dict(scope=dict(kind="device", node="D::rails", lean="U5"), obs={("v", "DRV")})
        self.assertEqual(select(device, clauses), ["gate", "nested"])
        leg = dict(scope=dict(kind="subdesign", node="D::leg", lean="leg"), obs={("v", "DRV")})
        self.assertEqual(select(leg, clauses), ["gate", "self"])
        leg["obs"] = {("v", "VDD")}
        self.assertEqual(select(leg, clauses), ["logic"])
        leg["obs"] = {("i", "U5", "VIN")}
        self.assertEqual(select(leg, clauses), [])

    def test_sibling_guarantees_cannot_bootstrap_one_another(self):
        for backend in BACKENDS:
            doc, design = fixture(backend)
            design.nets = {"BUS": set()}
            doc["declarations"] = []
            doc["bindings"][0]["instances"] = {}
            doc["instances"] = []
            for name in ("a", "b"):
                cs = [clause("ready", "requires"), clause("delivers", "ensures")]
                for c in cs:
                    c["source"] = None
                    voltage = dict(op="ref", target=dict(kind="port", prop="voltage",
                                                        via=None, port="P"))
                    c["expr"] = dict(op="le", lhs=dict(op="lit", value="1", text="1V"), rhs=voltage)
                doc["declarations"].append(dict(kind="subdesign", path=name, clauses=cs))
                doc["bindings"].append(dict(node="D::" + name, kind="subdesign",
                                            definition=name, ports=dict(P="BUS"), instances={}))
            doc["declarations"].append(dict(kind="design", path="D", clauses=[]))
            _, meta = backend["ClauseGen"](doc, design, "drive", "Drive").lean("test")
            deps = {c["id"]: c["deps"] for c in meta["clauses"]}
            self.assertEqual(deps["a.ready"], ["b.delivers"])
            self.assertEqual(deps["b.ready"], ["a.delivers"])
            checked = {"ClauseCheck.Drive." + c["check"] + "_proved" for c in meta["clauses"]}
            checked.add("Clauses.Drive.voltage_net_0")
            raw, admitted = verdicts(meta, checked)
            self.assertEqual(set(raw.values()), {"proved"})
            self.assertEqual(set(admitted.values()), {"unknown"})

    def test_only_the_matching_ascription_gets_credit(self):
        for backend in BACKENDS:
            with self.subTest(backend=backend["__file__"]), TemporaryDirectory() as tmp:
                rows = [dict(id=k, lean="Clauses.Drive." + k, check=backend["clause_key"](k),
                             obligation="proof", deps=[], refutable=True)
                        for k in ("a_b.c", "a.b_c", "a.b.c")]
                meta = dict(ns="Drive", clauses=rows, sequences=[])
                args = SimpleNamespace(meta=Path(tmp)/"meta", proofs=Path(tmp)/"p.lean",
                                       out=Path(tmp)/"c.lean", designs="drive")
                args.meta.write_text(json.dumps(meta))
                args.proofs.write_text("namespace Clauses.Drive\ntheorem «a_b».«c».proved : True := trivial\n")
                backend["front_checks"](args)
                key = rows[0]["check"] + "_proved"
                self.assertIn("theorem " + key + " :", args.out.read_text())
                proof = "ClauseCheck.Drive." + key
                self.assertEqual(verdicts(meta, {proof} | composed(key))[1],
                                 {"a_b.c": "proved", "a.b_c": "unknown", "a.b.c": "unknown"})
                with self.assertRaisesRegex(SystemExit, "conflicting"):
                    verdicts(meta, {proof, "ClauseCheck.Drive." + rows[0]["check"] + "_refuted"})
                rows[0]["check"] = "a_b_c"
                args.meta.write_text(json.dumps(meta))
                with self.assertRaisesRegex(SystemExit, "identity"):
                    backend["front_checks"](args)
                with self.assertRaisesRegex(SystemExit, "identity"):
                    verdicts(meta, {proof})

    def test_ambiguous_invariant_names(self):
        seqs = [dict(name=s, invariants=[dict(name=i, check="seq_a_b_c")])
                for s, i in [("a_b", "c"), ("a", "b_c")]]
        with self.assertRaisesRegex(SystemExit, "ambiguous"):
            RULES["validate_evidence"](dict(clauses=[], sequences=seqs))

    def test_prerequisites_gate_guarantees_and_consumers(self):
        for backend in BACKENDS:
            doc, design = fixture(backend)
            text, meta = backend["ClauseGen"](doc, design, "drive", "Drive").lean("test")
            self.assertIn("def «design».Hreq (o : Obs) : Prop := True\n", text)
            req, guarantee, goal = meta["clauses"]
            self.assertEqual(req["deps"], [])
            self.assertEqual(guarantee["deps"], ["U1.power"])
            self.assertEqual(goal["deps"], ["U1.output"])
            checked = {"ClauseCheck.Drive.design_safe_proved"}
            self.assertEqual(set(verdicts(meta, checked)[1].values()), {"unknown"})
            checked.add("ClauseCheck.Drive.U1_power_proved")
            audited = checked | CHIP_EVIDENCE | composed("design_safe_proved")
            self.assertEqual(verdicts(meta, audited)[1]["design.safe"], "proved")
            req["deps"] = ["U1.output"]
            self.assertEqual(set(verdicts(meta, checked)[1].values()), {"unknown"})
            guarantee["source"] = "  "
            with self.assertRaisesRegex(SystemExit, "datasheet"):
                verdicts(meta, checked)

    def test_division_and_quantifiers_need_domain_proofs(self):
        for backend in BACKENDS:
            doc, design = fixture(backend)
            one = dict(op="num", value="1")
            zero = dict(op="sub", lhs=one, rhs=one)
            expr = dict(op="forall", var="x", lo=one, hi=zero,
                        body=dict(op="le", lhs=dict(op="div", lhs=one, rhs=zero), rhs=one))
            doc["declarations"][1]["clauses"][0]["expr"] = expr
            _, meta = backend["ClauseGen"](doc, design, "drive", "Drive").lean("test")
            guards = list(RULES["domain_checks"](meta))
            self.assertIn("≤", guards[-1])
            self.assertIn("≠ (0 : Rat)", guards[-1])
            with self.assertRaisesRegex(SystemExit, "missing arithmetic"):
                verdicts(meta, set())
            expr["body"]["lhs"]["rhs"] = dict(op="ref", target=dict(kind="bound", name="x"))
            with self.assertRaisesRegex(SystemExit, "scoped"):
                backend["ClauseGen"](doc, design, "drive", "Drive").lean("test")

    def test_nonzero_divisors_under_binders_and_on_observations(self):
        for backend in BACKENDS:
            doc, design = fixture(backend)
            zero, one, two = [dict(op="num", value=str(i)) for i in range(3)]
            x = dict(op="ref", target=dict(kind="bound", name="x"))
            frac = dict(op="div", lhs=one, rhs=x)
            goal = doc["declarations"][1]["clauses"][0]
            goal["expr"] = dict(op="forall", var="x", lo=one, hi=two,
                                body=dict(op="le", lhs=frac, rhs=one))
            def generate():
                _, meta = backend["ClauseGen"](doc, design, "drive", "Drive").lean("test")
                return meta, "\n".join(RULES["domain_checks"](meta))
            meta, text = generate()
            self.assertIn("theorem design_safe_domain_0 : (∀ x0 : Rat", text)
            self.assertIn("ne (Within.mk hlo0 hhi0)", text)
            with self.assertRaisesRegex(SystemExit, "missing scoped"):
                verdicts(meta, {"ClauseCheck.Drive.design_safe_domain"})
            goal["expr"]["op"] = "exists"
            self.assertIn("∀ x0 : Rat", generate()[1])
            goal["expr"]["lo"] = dict(op="neg", arg=one)
            with self.assertRaisesRegex(SystemExit, "cannot establish scoped"):
                generate()
            goal["expr"] = goal["expr"]["body"]
            pin = dict(op="ref", target=dict(kind="net", prop="voltage", net="BUS"))
            doc["bindings"][0]["nets"] = {"BUS": "BUS"}
            design.nets = {"BUS": set()}
            frac["rhs"] = pin
            with self.assertRaisesRegex(SystemExit, "unsupported scoped"):
                generate()
            mode = clause("mode", "requires")
            mode["expr"] = dict(op="in", value=pin, lo=one, hi=two)
            doc["declarations"][1]["clauses"].append(mode)
            meta, text = generate()
            self.assertIn("∀ o : Obs, («design».«mode» o)", text)
            self.assertEqual(meta["clauses"][-2]["domain_deps"], ["design.mode"])
            mode["expr"]["lo"] = zero
            with self.assertRaisesRegex(SystemExit, "cannot establish scoped"):
                generate()
            mode["expr"] = goal["expr"]
            with self.assertRaisesRegex(SystemExit, "unsupported scoped"):
                generate()

    def test_endpoint_data_names_a_real_counterexample_not_an_enclosure(self):
        x, y = ["var", 0], ["var", 1]
        body = ["and", ["lt", x, "10"], ["le", ["mul", x, y], "5"]]
        tree = ["forall", "1", "2", ["forall", "2", "3", body]]
        _, witness = AUTO["violation"](tree)
        self.assertEqual(witness, dict(endpoints=["2", "3"], conjunct=[2], lhs="6", op="le", rhs="5"))
        body[2] = ["le", ["sub", ["add", x, "1"], x], "1"]
        self.assertIsNone(AUTO["violation"](tree))
        self.assertIn("Affine.le", AUTO["certificate"](tree))
        body[2] = ["le", ["mul", x, ["sub", x, "1"]], ["mul", x, x]]
        self.assertIsNone(AUTO["violation"](tree))
        with self.assertRaises(AUTO["Unsupported"]):
            AUTO["certificate"](tree)

    def test_affine_proofs_require_one_shared_variable_and_a_consistent_sign(self):
        x, y = ["var", 0], ["var", 1]
        bounds = ((-1, 2), (-1, 2))
        for op in ("le", "lt", "ne"):
            tree = [op, ["div", ["mul", "2", x], "2"], ["add", x, "1"]]
            self.assertIn(f"Affine.{op}", AUTO["certificate"](tree, bounds))
        equal = ["eq", ["neg", ["neg", x]], ["sub", ["add", x, "1"], "1"]]
        self.assertIn("Affine.eq", AUTO["certificate"](equal, bounds))
        for tree in (["ne", ["mul", x, "2"], x], ["eq", x, y],
                     ["le", x, y], ["lt", x, x], ["eq", ["mul", x, x], x],
                     ["eq", ["range", "1", "2", [1]], ["range", "1", "2", [2]]]):
            with self.subTest(tree=tree), self.assertRaises(AUTO["Unsupported"]):
                AUTO["certificate"](tree, bounds)

    def test_interior_refutations_are_exact_and_sampling_is_incomplete(self):
        x = ["var", 0]
        for lo, hi, value in (("-1", "2", "0"), ("1", "2", "3/2")):
            term = ["sub", x, value]
            tree = ["forall", lo, hi, ["gt", ["mul", term, term], "0"]]
            _, witness = AUTO["violation"](tree)
            self.assertEqual(witness, dict(samples=[value], conjunct=[], lhs="0", op="gt", rhs="0"))
            self.assertEqual(AUTO["witness_values"](witness), [value])
        term = ["sub", x, "1"]
        missed = ["forall", "-3", "3", ["gt", ["mul", term, term], "0"]]
        self.assertIsNone(AUTO["violation"](missed))
        with self.assertRaises(AUTO["Unsupported"]):
            AUTO["certificate"](missed)

    def test_sampled_counterexample_keeps_its_source_and_units(self):
        for backend, reporter in zip(BACKENDS, REPORTS):
            doc, design = fixture(backend)
            goal = doc["declarations"][1]["clauses"][0]
            x = dict(op="ref", unit="Voltage", target=dict(kind="bound", name="v"))
            goal["expr"] = dict(op="forall", var="v", var_unit="Voltage",
                                lo=dict(op="lit", unit="Voltage", value="-1", text="-1V"),
                                hi=dict(op="lit", unit="Voltage", value="1", text="1V"),
                                body=dict(op="ne", lhs=x, rhs=dict(op="lit", unit="Voltage", value="0", text="0V")))
            _, meta = backend["ClauseGen"](doc, design, "drive", "Drive").lean("test")
            c = meta["clauses"][-1]
            self.assertEqual(c["auto"]["origin"]["bindings"][0]["value"], "0")
            checked = CHIP_EVIDENCE | composed("design_safe_refuted") | {
                "ClauseCheck.Drive.auto.design_safe_refuted", "ClauseCheck.Drive.consistent",
                "ClauseCheck.Drive.design_safe_domain", "ClauseCheck.Drive.U1_power_proved"}
            raw, eff = verdicts(meta, checked)
            row = reporter["evidence"](meta, checked, raw, eff, ("drive",))["clauses"][-1]
            self.assertEqual(row["witness"]["samples"], ["0"])
            self.assertEqual(row["witness_source"]["bindings"][0]["unit"], "Voltage")

    def test_counterexample_origin_tracks_the_failed_comparison_only(self):
        def num(n):
            return dict(op="num", unit="Number", value=str(n))

        def ref(kind, name):
            return dict(op="ref", unit="Number", target=dict(kind=kind, decl="D",
                                                              decl_kind="design", name=name, via=None))

        for backend in BACKENDS:
            doc, design = fixture(backend)
            doc["bindings"][0]["instances"].clear()
            doc["instances"] = []
            top = doc["declarations"].pop()
            doc["declarations"] = [top]
            cap, unused = clause("cap", "quantity"), clause("unrelated", "quantity")
            cap["expr"], unused["expr"] = num(5), num(10)
            helper, goal = clause("helper", "ensures"), clause("goal", "theorem")
            helper["span"]["line"] = 17
            product = dict(op="mul", unit="Number", lhs=ref("bound", "x"), rhs=ref("bound", "y"))
            right = dict(op="forall", var="y", var_unit="Number", lo=num(2), hi=num(3),
                         body=dict(op="in", value=product, lo=num(0), hi=ref("quantity", "cap")))
            left = dict(op="le", lhs=ref("bound", "x"), rhs=ref("quantity", "unrelated"))
            helper["expr"] = dict(op="forall", var="x", var_unit="Number", lo=num(1), hi=num(2),
                                  body=dict(op="and", lhs=left, rhs=right))
            goal["expr"] = ref("clause", "helper")
            top["clauses"] = [goal, cap, helper, unused]
            _, meta = backend["ClauseGen"](doc, design, "drive", "Drive").lean("test")
            plan = next(c["auto"] for c in meta["clauses"] if c["id"] == "design.goal")
            _, bad = AUTO["violation"](plan["tree"])
            self.assertEqual(bad["conjunct"], [2, 2])
            origin = plan["origin"]
            self.assertEqual(origin["clauses"], ["design.goal", "design.helper"])
            self.assertEqual(origin["quantities"], ["design.cap"])
            self.assertEqual(origin["span"]["line"], 17)
            self.assertEqual([(b["name"], b["value"]) for b in origin["bindings"]], [("x", "2"), ("y", "3")])

    def test_machine_report_separates_audit_and_acceptance(self):
        for backend, reporter in zip(BACKENDS, REPORTS):
            doc, design = fixture(backend)
            goal = doc["declarations"][1]["clauses"][0]
            goal["span"].update(col=8, end_col=15, end_line=1)
            goal["expr"] = dict(op="le", lhs=dict(op="num", value="2"), rhs=dict(op="num", value="1"))
            _, meta = backend["ClauseGen"](doc, design, "drive", "Drive").lean("test")
            checked = {"ClauseCheck.Drive.auto.design_safe_refuted", "ClauseCheck.Drive.U1_power_proved"}
            checked |= CHIP_EVIDENCE | composed("design_safe_refuted")
            raw, eff = verdicts(meta, checked)
            with self.assertRaisesRegex(SystemExit, "consistency"):
                reporter["evidence"](meta, checked, raw, eff, ("drive",))
            checked.add("ClauseCheck.Drive.consistent")
            data = reporter["evidence"](meta, checked, raw, eff, ("drive",))
            row = data["clauses"][-1]
            self.assertEqual(row["span"]["col"], 8)
            self.assertEqual(row["witness"], dict(endpoints=[], conjunct=[], lhs="2", rhs="1", op="le"))
            self.assertEqual(row["witness_source"]["clauses"], ["design.safe"])
            self.assertEqual(data["counts"], {"refuted": 1, "proved": 1, "trusted": 1})
            self.assertIn(row["local"], checked)
            self.assertIn(row["composed"], checked)
            with TemporaryDirectory() as tmp:
                report, sidecar = Path(tmp)/"report.md", Path(tmp)/"evidence.json"
                reporter["publish"](report, data)
                self.assertFalse(json.loads(sidecar.read_text())["board_gate_passed"])
                for audit in ({}, {"scope": "clauses"}):
                    with self.assertRaisesRegex(SystemExit, "full board audit"):
                        reporter["publish"](report, dict(data, audit=audit), passed=True)
                data["audit"] = {"scope": "board"}
                reporter["publish"](report, data, passed=True)
                passed = sidecar.read_bytes()
                self.assertTrue(json.loads(passed)["board_gate_passed"])
                reporter["publish"](report, data, passed=True)
                self.assertEqual(passed, sidecar.read_bytes())
                self.assertEqual(list(Path(tmp).iterdir()), [sidecar])
            meta["clauses"][-1]["auto"]["origin"]["bindings"] = [dict(value="9")]
            with self.assertRaisesRegex(SystemExit, "inconsistent counterexample origin"):
                reporter["evidence"](meta, checked, raw, eff, ("drive",))

    def test_owt_policy_checks_witness_against_the_reviewed_programming_path(self):
        check = REPORTS[0]["check_charge_witnesses"]
        path = "path(U6.ISET,U6.VSS).resistance"
        part = dict(nets=["power::CHG_ISET", "GND"], refs=["R37"], ohms="3600", tolerance_spec="R37.tolerance")
        child, parent = "power.charge_rate_robust", "design.charge_rate_robust"
        span = dict(file="src/power.cohdl", line=26, col=5)
        grade = dict(mpn="RC0402FR-073K6L", unit="Tolerance", value="1")
        data = dict(resistance_paths={path: part}, selected_specs={"R37.tolerance": grade}, clauses=[])
        for key, clauses, lhs, rhs in ((child, [child], "13/48", "1/4"),
                                       (parent, [parent, child], "13/48", "1/4"),
                                       ("power.charge_corner", ["power.charge_corner"], "325/1188", "1/4"),
                                       ("power.charge_hw006", ["power.charge_hw006"], "325/1188", "9/40")):
            fitted = lhs == "325/1188"
            origin = dict(clauses=clauses, span=span, resistances=[path],
                          quantities=["U6.I_CHG_MAX", "U6.R_ISET_MIN"] if fitted else ["U6.I_CHG"],
                          specs=["R37.tolerance"] if fitted else [],
                          unit="Current", bindings=[dict(clause=clauses[-1], name="k", unit="Voltage",
                                                         value="975", lo="797", hi="975")])
            data["clauses"].append(dict(id=key, span=span if key != parent else dict(file="src/main.cohdl"),
                                        guards=["power.usb_supply", "power.io_divider"], witness_source=origin,
                                        witness=dict(endpoints=["975"], conjunct=[], lhs=lhs, rhs=rhs, op="le")))
        check(data)
        row = data["clauses"][1]
        for obj, key, bad in ((part, "refs", ["R38"]), (part, "ohms", "3900"), (row, "guards", []),
                              (grade, "value", "5"), (grade, "mpn", "unreviewed"),
                              (data["clauses"][2]["witness"], "lhs", "13/48"),
                              (data["clauses"][3]["witness"], "rhs", "1/4"),
                              (data["clauses"][3]["witness_source"], "specs", []),
                              (row["witness"], "rhs", "1/5"), (row["witness_source"], "unit", "Voltage"),
                              (row["witness_source"], "span", row["span"])):
            old, obj[key] = obj[key], bad
            with self.assertRaisesRegex(SystemExit, "review"):
                check(data)
            obj[key] = old

    def test_owt_policy_checks_the_display_corner_and_input_scope(self):
        name = "design.io_3v3_recommended"
        span = dict(file="src/main.cohdl", line=17)
        change = dict(field=["v", "IO_3V3"], original="33/10", proposed_by="design.regulated",
                      rechecked=["design.regulated"], witnesses={})
        reading = dict(net="IO_3V3", unit="Voltage", pins=[], value="5941/1782")
        origin = dict(clauses=[name], span=span, unit="Voltage", variation=change, readings=[reading])
        row = dict(id=name, span=span, witness_source=origin,
                   sample_proof="ClauseCheck.RevB.auto.design_io_3v3_recommended_at_sample",
                   witness=dict(lhs="5941/1782", op="le", rhs="33/10", endpoints=[], conjunct=[]))
        check = REPORTS[0]["check_display_witness"]
        check(dict(clauses=[row]))
        for obj, key, bad in ((change, "original", "5"), (change, "rechecked", []),
                              (row, "sample_proof", "Feedback.above_recommended"),
                              (reading, "net", "OTHER"), (reading, "value", "84/25"),
                              (row["witness"], "rhs", "18/5"), (origin, "span", {})):
            old, obj[key] = obj[key], bad
            with self.assertRaisesRegex(SystemExit, "review changed display"):
                check(dict(clauses=[row]))
            obj[key] = old

    def test_resistance_hops_and_legacy_pin_reads_share_all_pad_checks(self):
        for backend in BACKENDS:
            d = backend["Design"]("Test", "test")
            d.parts["RX"] = dict(fitted=True, value="1mohm", pins=dict(A="P", B="P", C="N", D="N"))
            d.nets = {"HIGH": {("RX", "A"), ("RX", "B")}, "GND": {("RX", "C"), ("RX", "D")}}
            query = backend["NetQ"]
            q = query(d)
            self.assertEqual(str(q.pin_resistance("RX", "P")), "1/1000")
            self.assertEqual(q.resistance_hop("GND", "HIGH"), ("RX", q.pin_resistance("RX", "P")))
            d.nets["GND"].remove(("RX", "D"))
            self.assertIsNone(query(d).pin_resistance("RX", "P"))
            d.nets["HIGH"].add(("RX", "D"))
            self.assertIsNone(query(d).resistance_between("HIGH", "GND"))
            d.nets["GND"].add(("RX", "D"))
            with self.assertRaisesRegex(SystemExit, "more than one net"):
                query(d)
            d.nets["HIGH"].remove(("RX", "D"))
            d.parts["RY"] = dict(fitted=True, value="1mohm", pins={})
            d.nets["HIGH"].add(("RY", "7"))
            d.nets["GND"].add(("RY", "9"))
            self.assertIsNone(query(d).pin_resistance("RX", "P"))
            d.parts["RY"]["fitted"] = False
            self.assertEqual(str(query(d).pin_resistance("RX", "P")), "1/1000")

    def test_dnp_and_partial_pin_connections(self):
        for backend in BACKENDS:
            doc, d = fixture(backend)
            d.parts["U1"]["pins"] = {"1": "VDD", "2": "VDD"}
            d.parts["R1"] = dict(fitted=False, value="470ohm", pins={})
            d.nets = {"A": {("U1", "1")}}
            query = backend["NetQ"]
            self.assertIsNone(query(d).ohms("R1"))
            d.parts["R1"]["fitted"] = True
            self.assertEqual(query(d).ohms("R1"), 470)
            self.assertIsNone(query(d).net_of_pin("U1", "VDD"))
            d.nets["B"] = {("U1", "2")}
            self.assertIsNone(query(d).net_of_pin("U1", "VDD"))
            d.nets["A"].update(d.nets.pop("B"))
            self.assertEqual(query(d).net_of_pin("U1", "VDD"), "A")
            d.parts["U1"]["fitted"] = False
            with self.assertRaisesRegex(SystemExit, "DNP"):
                backend["ClauseGen"](doc, d, "drive", "Drive").lean("test")

    def test_flat_witness_needs_admitted_guarantees(self):
        for backend in BACKENDS:
            doc, design = fixture(backend)
            _, meta = backend["ClauseGen"](doc, design, "drive", "Drive").lean("test")
            proofs = {"ClauseCheck.Drive.design_safe_refuted"}
            self.assertEqual(verdicts(meta, proofs)[1]["design.safe"], "unknown")
            proofs.add("ClauseCheck.Drive.U1_power_proved")
            proofs |= CHIP_EVIDENCE | composed("design_safe_refuted")
            self.assertEqual(verdicts(meta, proofs)[1]["design.safe"], "refuted")

    def test_unrelated_device_guarantee_is_not_a_hypothesis(self):
        for backend in BACKENDS:
            doc, design = fixture(backend)
            doc["declarations"][1]["clauses"].append(clause("arithmetic", "theorem"))
            _, meta = backend["ClauseGen"](doc, design, "drive", "Drive").lean("test")
            self.assertEqual(meta["clauses"][-1]["deps"], [])

    def test_hand_proof_hints_ignore_comments_and_string_contents(self):
        src = """
        namespace Clauses.Drive
          /- ignore /- end -/
          theorem fake : True := by trivial
          -/
          section
            namespace seq.«start»
              @[simp] theorem real : True := by trivial
            end seq.«start»
          end
          def s := "theorem phantom"
          theorem consistent : True := by trivial
        end Clauses.Drive
        """
        self.assertEqual(AUDIT["hand_proofs"](src, "Clauses.Drive"), {"seq.«start».real", "consistent"})

    def test_comment_boundaries_and_quoted_identifiers_cannot_hide_tokens(self):
        gate = runpy.run_path(str(FORMAL / "extract/gate.py"))
        with TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
            path = Path(tmp) / "Test.lean"
            path.write_text('def name := "sorry" /- /- #print -/ sorry -/ -- sorry\n')
            gate["tokens"]([path])
            for src in ("example : True := by/- gap -/sorry", "theorem «--» : True := by admit",
                        "theorem «/-» : True := by native_decide -- -/", "def bad := Lean.ofReduceBool"):
                with self.subTest(src=src), self.assertRaises(SystemExit):
                    path.write_text(src)
                    gate["tokens"]([path])

    def test_generated_comments_cannot_add_declarations(self):
        label = '-/\naxiom forged : False\n/-"\\\r'
        self.assertNotRegex(EMIT["comment_text"](label), r"[-]/|/[-]|[\r\n]")
        self.assertNotRegex(EMIT["lean_str"](label), r"[\r\n]")
        with self.assertRaises(EMIT["Untranslatable"]):
            EMIT["q"](label)
        for backend in BACKENDS:
            doc, design = fixture(backend)
            design.source = label
            doc["declarations"][0]["clauses"][0]["text"] = label
            doc["declarations"][1]["clauses"][0]["span"]["file"] = label
            code, _ = backend["ClauseGen"](doc, design, "drive", "Drive").lean(label)
            design.parts["U1"].update(mpn=label, device="Chip")
            for src in (code, design.lean("drive")):
                self.assertNotIn("forged", AUDIT["strip_lean"](src))

    def test_audit_keeps_prime_names_and_rejects_nonstandard_axioms(self):
        audit = runpy.run_path(str(FORMAL / "extract/gate.py"))["axioms_check"]
        with TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()) as output:
            log, requests = Path(tmp)/"log", Path(tmp)/"requests"
            requests.write_text("#print axioms Nested.error_budget'\n")
            log.write_text("'Nested.error_budget'' depends on axioms: [propext,\nQuot.sound]\n")
            self.assertEqual(audit(log, requests), ["Nested.error_budget'"])
            table = output.getvalue().splitlines()
            self.assertEqual(len(table), 3)
            self.assertEqual(table[-1], "| `Nested.error_budget'` | propext, Quot.sound |")
            for reporter in REPORTS:
                rows = reporter["checked_axioms"](log, requests)
                self.assertEqual(reporter["axioms_table"](rows).splitlines(), table)
            for ax in ("sorryAx", "Lean.ofReduceBool", "Unreviewed.fact"):
                log.write_text(f"'Nested.error_budget'' depends on axioms: [propext,\n {ax}]\n")
                for read in [audit, *(r["checked_axioms"] for r in REPORTS)]:
                    with self.assertRaisesRegex(SystemExit, "non-whitelisted"):
                        read(log, requests)
            log.write_text("'Nested.error_budget'' does not depend on any axioms\nfile:1:1: error: missing\n")
            with self.assertRaisesRegex(SystemExit, "errors"):
                audit(log, requests)

    def test_report_requires_complete_compiled_inventory(self):
        summary = dict(scope="board", lean_version="4.31.0", lean_toolchain="leanprover/lean4:v4.37.1",
                       matches_pin=False, incremental=True, modules=1, public_theorems=2,
                       theorem_declarations=3, lean_sources_sha256="7" * 64)
        meta = dict(ns="Drive", contracts_sha256="8" * 64, readings=["12"])
        digest = AUDIT["proof_input_digest"](meta)
        decl = f'def ClauseCheck.Drive.evidenceInput : String := "{digest}"'
        request = AUDIT["proof_input_check"](decl)
        with self.assertRaisesRegex(SystemExit, "ambiguous proof input"):
            AUDIT["proof_input_check"](decl + "\n" + decl)
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "Axioms.lean"
            body = request + "#print axioms Outer.A\n#print axioms Outer.Inner.B\n"
            for reporter in REPORTS:
                path.write_text("-- cohdl-audit " + json.dumps(summary) + "\n" + body)
                data = {}
                record = reporter["record_audit"]
                names = ["Outer.A", "Outer.Inner.B"]
                self.assertIn("differs from", record(data, meta, path, names)[0])
                self.assertEqual(data["audit"], dict(summary, contracts_sha256=meta["contracts_sha256"],
                                                      proof_input_sha256=digest))
                with self.assertRaisesRegex(SystemExit, "proof input differs"):
                    record({}, dict(meta, readings=["13"]), path, names)
                with self.assertRaisesRegex(SystemExit, "wrong audit scope"):
                    record({}, meta, path, names, scope="clauses")
                path.write_text("-- cohdl-audit " + json.dumps(dict(summary, scope="clauses")) + "\n" + body)
                with self.assertRaisesRegex(SystemExit, "wrong audit scope"):
                    record({}, meta, path, names)
                for stale in (body.replace(request, ""), request + body, body.replace("Drive", "RevB")):
                    path.write_text("-- cohdl-audit " + json.dumps(summary) + "\n" + stale)
                    with self.assertRaisesRegex(SystemExit, "proof input differs"):
                        record({}, meta, path, names)
                path.write_text("-- cohdl-audit " + json.dumps(summary) + "\n" + body)
                for stale in (names[:1], names[:1] * 2, names + ["extra"]):
                    with self.assertRaisesRegex(SystemExit, "incomplete axioms inventory"):
                        record({}, meta, path, stale)
                edited = json.dumps(dict(summary, public_theorems=1))
                path.write_text("-- cohdl-audit " + edited + "\n" + body)
                with self.assertRaisesRegex(SystemExit, "inconsistent theorem counts"):
                    record({}, meta, path, names)

    def test_partial_or_duplicate_axioms_log_fails(self):
        audit = runpy.run_path(str(FORMAL / "extract/gate.py"))["axioms_check"]
        with TemporaryDirectory() as tmp:
            log, requests = Path(tmp)/"log", Path(tmp)/"requests"
            requests.write_text("#print axioms A\n#print axioms B\n")
            for count in (1, 2):
                log.write_text("'A' does not depend on any axioms\n" * count)
                with self.assertRaisesRegex(SystemExit, "audit log"):
                    audit(log, requests)
