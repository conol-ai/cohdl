"""Translate resolved schema-2 contracts and ascribe Lean evidence.

Each board supplies only its observation witness condition, its sequence
wiring functions and its convention for displaying quantity definitions.
"""
import json
from fractions import Fraction
from hashlib import sha256
from pathlib import Path

from board_model import Design, NetQ, lean_rat, parse_built, write
from lean_audit import hand_proofs, proof_input_digest
from lean_emit import (Untranslatable, boolean_value, comment_text, emit_sequence, ident, lean_str,
                       path_resistance, q)
from proof_evidence import (arithmetic_domain, clause_key, compose, domain_checks, observation_bindings,
                            validate_evidence, voltage_providers)
from automatic import automatic_check, proposal, refutation_at_sample
from selected_parts import (check_features, check_pads, checked_json, decimal_value, device_scopes, emit_selected,
                            index_bindings, selected_meta, selected_value)


class ClauseGenerator:
    extra_imports = ()
    operating = ""
    samples = {}
    pull_of = "d.pullOf"
    path_check = "Seq.powerWiring"
    quantity_obligations = True

    def __init__(self, doc, design: Design, const: str, ns: str):
        self.bind, self.inst = index_bindings(doc["bindings"])
        self.by_ref = {rec["designator"]: rec for rec in self.inst.values() if rec.get("designator")}
        check_features(doc, self.inst)
        check_pads(doc, design, self.inst)
        self.doc, self.nq, self.const, self.ns = doc, NetQ(design), const, ns
        self.dname = doc["design"]
        self.sample = self.samples.get(self.dname, {})
        if self.dname != design.name:
            raise SystemExit(f"contract design {self.dname} does not match board {design.name}")
        self.consts = {}      # lean name -> (value, query, comment)
        self.path_terms = {}
        self.paths = {}
        self.spec_rows = {}
        self.attachments = set()
        self.scopes = []      # scope dicts in emission order
        self.clauses = {}     # key -> record
        self.order = []
        self.observations = {}

    # ---- scopes -------------------------------------------------------
    def node_lean(self, node):
        if node == self.dname:
            return "design"
        return node[len(self.dname) + 2:].replace("::", ".")

    def build_scopes(self):
        if self.bind.get(self.dname, {}).get("kind") != "design":
            raise SystemExit(f"missing design binding for {self.dname}")
        for node, b in self.bind.items():
            if node != self.dname and (b["kind"] != "subdesign" or node.rpartition("::")[0] not in self.bind):
                raise SystemExit(f"invalid subdesign binding {node}")
        out = device_scopes(self.doc, self.inst, self.nq.d.parts)
        subs = [d for d in self.doc["declarations"] if d["kind"] == "subdesign"]
        nodes = sorted((b for b in self.doc["bindings"] if b["kind"] == "subdesign"),
                       key=lambda b: -b["node"].count("::"))
        for b in nodes:
            for d in subs:
                if d["path"] == b["definition"]:
                    out.append(dict(kind="subdesign", decl=d, lean=self.node_lean(b["node"]), node=b["node"],
                                    label=b["node"]))
        for d in self.doc["declarations"]:
            if d["kind"] == "design":
                if d["path"] != self.dname:
                    raise SystemExit(f"wrong design declaration {d['path']}")
                out.append(dict(kind="design", decl=d, lean="design", node=self.dname, label=self.dname))
        self.scopes = out
        self.by_lean = {sc["lean"]: sc for sc in out}
        if len(self.by_lean) != len(out):
            raise SystemExit("ambiguous Lean clause scope")
        self.by_node = {sc["node"]: sc for sc in out if sc["kind"] != "device"}

    def scope_of_node(self, node):
        return self.by_node.get(node)

    # ---- target resolution ---------------------------------------------
    def inst_rec(self, sc, via):
        if sc["kind"] == "device" and via is None:
            return sc["rec"]
        b = self.bind[sc["node"]]
        if via not in b["instances"]:
            raise Untranslatable(f"instance {via!r} not bound in {sc['node']}")
        return b["instances"][via]

    def term(self, name, value, query, comment):
        if value is None:
            raise Untranslatable(f"netlist term {comment} has no value in the netlist")
        self.consts[name] = (value, query, comment)
        return f"t.{q(name)}"

    def selected_spec(self, rec, field, unit, acc):
        ref = rec["designator"]
        mpn, value = selected_value(rec, self.nq.d.parts, field, unit)
        self.spec_rows[ref, field] = mpn, unit, value
        acc.setdefault("specs", set()).add(f"{ref}.{field}")
        return self.term(f"{ref}.{field}", value,
                         f"{self.const_name}.specValue? selectedSpecs (sym! {lean_str(ref)}) "
                         f"(sym! {lean_str(field)}) (sym! {lean_str(unit)})",
                         f"{ref}.{field} ({unit}, selected IR spec)")

    def spec_ref(self, sc, target):
        rec = self.inst_rec(sc, target.get("via"))
        if target["kind"] != "generic":
            return rec, target["field"]
        if ("generic_specs" not in self.doc.get("required_features", ())
                or target.get("parameter_source") != "selected_spec"):
            raise SystemExit("missing generic_specs binding")
        if target["decl"] not in (rec["device"], rec.get("part")):
            raise SystemExit(f"{rec['path']}: wrong parameter owner {target['decl']}")
        name = target["name"]
        matches = {k: v for k, v in rec["specs"].items() if v.get("parameter") == name}
        if not matches:
            raise Untranslatable(f"{rec['path']}: parameter {name} is not in the selected specifications")
        if len({(x["unit"], x["value"]) for x in matches.values()}) != 1:
            raise SystemExit(f"{rec['path']}: inconsistent specifications for parameter {name}")
        # Keep the independent netlist check when a resistance is projected.
        return rec, "resistance" if "resistance" in matches else min(matches)

    def clause_scope(self, sc, t):
        via = t.get("via")
        if t["decl_kind"] == "device":
            if via is None:
                return sc["lean"]
            return self.inst_rec(sc, via)["designator"]
        if t["decl_kind"] == "subdesign":
            if via is None:
                return sc["lean"]
            return self.node_lean(f"{sc['node']}::{via}")
        return "design"

    def quantity_key(self, sc, t):
        owner = "design" if t["decl"] == self.dname else self.inst_rec(sc, t["via"])["designator"]
        return owner, t["name"]

    def tr(self, e, sc, env, acc):
        op = e["op"]
        T = lambda x: self.tr(x, sc, env, acc)
        if op == "lit":
            acc.setdefault("literals", set()).add(e["text"])
        if op in ("lit", "num"):
            return lean_rat(decimal_value(e["value"]))
        if op == "bool":
            return "True" if boolean_value(e["value"]) else "False"
        if op in ("resistance_between", "series_resistance", "resistor_tolerance_between"):
            return path_resistance(self, e, sc, acc)
        if op in ("ref", "call"):
            t = e.get("target")
            if t is None:
                raise Untranslatable("unresolved reference")
            k = t["kind"]
            if k == "bound":
                if "domain_for" in acc:
                    acc["bound"] = True
                    if t["name"] in acc["params"]:
                        acc["parameters"] = True
                    # Discovery pass. The next pass reinstates all binders.
                    return env.get(t["name"], "_")
                return env[t["name"]]
            if k == "pin":
                rec = self.inst_rec(sc, t["via"])
                ref, pin = rec["designator"], t["pin"]
                prop = t["prop"]
                if prop in ("voltage", "current"):
                    net = rec["pins"].get(pin)
                    if not net or not self.nq.d.parts.get(ref, {}).get("fitted"):
                        raise Untranslatable(f"{ref}.{pin} is unconnected or unpopulated")
                    if self.nq.net_of_pin(ref, pin) != net:
                        raise SystemExit(f"{ref}.{pin}: {prop} binding disagrees with extracted pads")
                    acc.setdefault(prop + "_pins", {})[f"{ref}.{pin}"] = net
                    if prop == "voltage":
                        acc["obs"].add(("v", net))
                        return f"o.v {lean_str(net)}"
                    acc["obs"].add(("i", ref, pin))
                    return f"o.i {lean_str(ref)} {lean_str(pin)}"
                if t["prop"] == "resistance":
                    acc.setdefault("terms", set()).add(f"{ref}.{pin}.resistance")
                    return self.term(f"{ref}.{pin}.resistance", self.nq.pin_resistance(ref, pin),
                                      f"{self.const_name}.pinResistance? (sym! {lean_str(ref)}) (sym! {lean_str(pin)})",
                                      f"{ref}.{pin}.resistance (single fitted resistor from the pin's net to GND)")
                raise Untranslatable(f"pin property {t['prop']}")
            if k in ("port", "net"):
                if t["prop"] != "voltage":
                    raise Untranslatable(f"{k} property {t['prop']}")
                if k == "port":
                    node = sc["node"] if t["via"] is None else f"{sc['node']}::{t['via']}"
                    net = self.bind[node]["ports"].get(t["port"])
                else:
                    net = self.bind[sc["node"]]["nets"].get(t["net"])
                if not net or net not in self.nq.d.nets:
                    raise Untranslatable(f"{k} not bound to a physical net")
                acc.setdefault("voltage_nets", set()).add(net)
                acc["obs"].add(("v", net))
                return f"o.v {lean_str(net)}"
            if k in ("spec", "generic"):
                rec, field = self.spec_ref(sc, t)
                ref = rec["designator"]
                unit = e["unit"]
                if field != "resistance":
                    return self.selected_spec(rec, field, unit, acc)
                if "specs" in rec:
                    _, value = selected_value(rec, self.nq.d.parts, field, unit)
                    if self.nq.ohms(ref) != value:
                        raise SystemExit(f"{ref}: IR resistance disagrees with fitted netlist value")
                acc.setdefault("terms", set()).add(f"{ref}.resistance")
                return self.term(f"{ref}.resistance", self.nq.ohms(ref),
                                  f"{self.const_name}.partOhms? (sym! {lean_str(ref)})",
                                  f"{ref}.resistance (part value)")
            if k == "quantity":
                key = self.quantity_key(sc, t)
                fn = f"{q(key[0])}.{q(key[1])}"
                acc["cites"].add(key)
                if observed := self.observations.get(key):
                    acc["obs"].update(observed)
                    fn = f"({fn} o)"
                args = [T(a) for a in e.get("args", [])]
                return f"({fn} {' '.join('(' + a + ')' for a in args)})" if args else fn
            if k == "clause":
                key = (self.clause_scope(sc, t), t["name"])
                acc["cites"].add(key)
                return f"({q(key[0])}.{q(key[1])} o)"
            raise Untranslatable(f"target kind {k}")
        if op in ("forall", "exists"):
            v = ident(e["var"]) + str(len(env))
            while v in env.values():
                v += "'"
            lo, hi = T(e["lo"]), T(e["hi"])
            inner = dict(env)
            inner[e["var"]] = v
            body = self.tr(e["body"], sc, inner, acc)
            if op == "forall":
                return f"(∀ {v} : Rat, {lo} ≤ {v} → {v} ≤ {hi} → {body})"
            return f"(∃ {v} : Rat, {lo} ≤ {v} ∧ {v} ≤ {hi} ∧ {body})"
        if op == "in":
            v = T(e["value"])
            return f"({T(e['lo'])} ≤ {v} ∧ {v} ≤ {T(e['hi'])})"
        if op == "not":
            return f"(¬ {T(e['arg'])})"
        if op == "neg":
            return f"(-{T(e['arg'])})"
        bins = {"and": "∧", "or": "∨", "implies": "→", "add": "+", "sub": "-", "mul": "*", "div": "/",
                "lt": "<", "le": "≤", "gt": ">", "ge": "≥"}
        if op in bins:
            return f"({T(e['lhs'])} {bins[op]} {T(e['rhs'])})"
        if op in ("eq", "ne"):
            isb = e["lhs"].get("unit") == "Bool"
            a, b = T(e["lhs"]), T(e["rhs"])
            if isb:
                return f"({a} ↔ {b})" if op == "eq" else f"(¬ ({a} ↔ {b}))"
            return f"({a} {'=' if op == 'eq' else '≠'} {b})"
        raise Untranslatable(f"operator {op}")

    # ---- generation --------------------------------------------------------
    def run(self):
        self.const_name = f"Generated.{self.const}"
        self.build_scopes()
        defs = {}
        for sc in self.scopes:
            cls = sc["decl"]["clauses"]
            # quantities first (source order), then the rest in source order
            for c in [c for c in cls if c["kind"] == "quantity"] + [c for c in cls if c["kind"] != "quantity"]:
                key = (sc["lean"], c["name"])
                if key in self.clauses:
                    raise SystemExit(f"duplicate clause instance {key}")
                rec = dict(key=key, id=f"{sc['lean']}.{c['name']}", scope=sc, kind=c["kind"], name=c["name"],
                           text=c["text"], source=c.get("source"), span=c["span"], obs=set(), cites=set(),
                           ok=True, reason="")
                rec["expr"] = c["expr"]
                rec["params"] = [p["name"] for p in c.get("params", [])]
                env = {}
                if "attachment" in c:
                    rec["attachment"] = c["attachment"]
                    rec["external"] = c["external"]
                    self.attachments.add((sc["lean"], sc["rec"]["mpn"]))
                params = ""
                if c["kind"] == "quantity":
                    # Source parameters can be named o or use Lean keywords.
                    # Keep them disjoint from the implicit observation.
                    for i, p in enumerate(c.get("params", [])):
                        env[p["name"]] = f"arg{i}"
                        params += f" (arg{i} : Rat)"
                acc = dict(obs=set(), cites=set())
                try:
                    body = self.tr(c["expr"], sc, env, acc)
                except Untranslatable as ex:
                    rec["ok"], rec["reason"] = False, str(ex)
                    body = None
                rec["obs"], rec["cites"] = acc["obs"], acc["cites"]
                rec["literals"] = sorted(acc.get("literals", ()))
                rec["terms"] = sorted(acc.get("terms", ()))
                rec["specs"] = sorted(acc.get("specs", ()))
                rec["voltage_pins"] = acc.get("voltage_pins", {})
                rec["current_pins"] = acc.get("current_pins", {})
                rec["voltage_nets"] = sorted(acc.get("voltage_nets", ()))
                name = f"{q(sc['lean'])}.{q(c['name'])}"
                where = f"{c['span']['file']}:{c['span']['line']}"
                label = comment_text(f"{sc['label']} · `{c['text']}` · {where}")
                doc = f"/-- {label} -/"
                defs[key] = doc, name, params, env, body
                self.clauses[key] = rec
                self.order.append(key)
        # Definition order and proof admission are distinct. A failed
        # query leaves all explicit consumers unknown, never a dangling
        # Lean reference or a silently weakened set of trusted premises.
        for r in self.clauses.values():
            missing = r["cites"] - self.clauses.keys()
            if missing:
                raise SystemExit(f"{r['id']}: missing clause binding {sorted(missing)}")
        ordered = []
        todo = dict.fromkeys(sorted(self.order, key=lambda k: self.clauses[k]["kind"] != "quantity"))
        while todo:
            size = len(todo)
            for k in list(todo):
                r = self.clauses[k]
                if not r["cites"].isdisjoint(todo):
                    continue
                del todo[k]
                obs = set(r["obs"])
                r["uses"] = set(r["cites"])
                for dep in sorted(r["cites"]):
                    r["uses"].update(self.clauses[dep]["uses"])
                    obs.update(self.observations[dep])
                    if r["ok"] and not self.clauses[dep]["ok"]:
                        r["ok"] = False
                        r["reason"] = "unavailable definition " + self.clauses[dep]["id"]
                self.observations[k] = frozenset(obs)
                if r["ok"]:
                    doc, name, params, env, body = defs[k]
                    # Calls may precede their definitions. Re-render only
                    # consumers of quantities that need the same Obs.
                    if any(self.clauses[d]["kind"] == "quantity" and self.observations[d]
                           for d in r["cites"]):
                        body = self.tr(r["expr"], r["scope"], env, dict(obs=r["obs"], cites=set()))
                    def translate_guard(e, a):
                        a["params"] = env
                        return self.tr(e, r["scope"], env, a)
                    r["defined"], r["scoped"] = arithmetic_domain(r["expr"], translate_guard, r["id"])
                    if r["kind"] == "quantity":
                        args = (" (o : Obs)" if obs else "") + params
                        ordered.append(f"{doc}\ndef {name}{args} : Rat := {body}")
                    else:
                        ordered.append(f"{doc}\ndef {name} (o : Obs) : Prop := {body}")
                elif self.trusted(r):
                    raise SystemExit(f"{r['id']}: unavailable trusted input: {r['reason']}")
            if len(todo) == size:
                raise SystemExit(f"cycle in clause definitions: {sorted(todo)}")
        return ordered

    @staticmethod
    def trusted(r):
        return (r["scope"]["kind"], r["kind"]) in (("device", "ensures"), ("design", "requires"))

    def hreq(self, sc):
        """Discharge prerequisites before admitting any device guarantees."""
        return [(sc["lean"], c["name"]) for c in sc["decl"]["clauses"] if c["kind"] == "requires"]

    def relevant_requirements(self, sc, key):
        # Do not make an unrelated arithmetic budget depend on a powered
        # rail. Dropping a premise strengthens the generated obligation.
        observed = self.inlined_obs(key)
        return [k for k in self.hreq(sc)
                if not (inputs := self.inlined_obs(k)) or observed.intersection(inputs)]

    def guarantees(self, key):
        goal = self.clauses[key]
        obs = self.inlined_obs(key)
        return [k for k, c in self.clauses.items()
                if c["ok"] and c["kind"] == "ensures" and c["scope"]["kind"] == "device"
                and c["scope"]["node"] == goal["scope"]["node"]
                and (k in goal["cites"] or obs.intersection(self.inlined_obs(k)))]

    def inlined_obs(self, key):
        return self.observations[key]

    def counterexample_guards(self, r):
        """An output violation needs inputs at this instance and its
        ancestors. When testing an input itself, start at its parent.
        Follow cited outputs through aliases too. A failed output itself
        must never be assumed as a guard.
        """
        seen = set()
        for key in [r["key"], *sorted(r["uses"])]:
            item = self.clauses[key]
            sc = item["scope"]
            if item is not r and (sc["kind"] != "subdesign" or item["kind"] != "ensures"):
                continue
            node = sc["node"]
            if sc["kind"] == "subdesign" and item["kind"] == "requires":
                node = node.rsplit("::", 1)[0]
            while node != self.dname and node not in seen:
                seen.add(node)
                if owner := self.scope_of_node(node):
                    for dep in self.hreq(owner):
                        yield self.clauses[dep]["id"]
                node = node.rsplit("::", 1)[0]

    def scoped_domains(self, meta, conj):
        """Track the premises of open arithmetic checks through definition uses."""
        rows = {c["id"]: c for c in meta}
        keys = {r["id"]: k for k, r in self.clauses.items()}
        for key in self.observations:  # definition order
            r = self.clauses[key]
            if not r["ok"]:
                continue
            c = rows[r["id"]]
            deps = [d for ref in c["references"] for d in rows[ref].get("domain_deps", [])]
            for guard in r["scoped"]:
                goal = guard["text"]
                inputs = []
                if guard["observed"]:
                    if r["kind"] == "quantity":
                        # A device can bound a denominator with a separate
                        # pin requirement. Never use a consumer of the
                        # quantity to justify its own arithmetic.
                        inputs = [d for d in self.relevant_requirements(r["scope"], key)
                                  if key not in self.clauses[d]["uses"]]
                    else:
                        inputs = [keys[d] for d in c["deps"]]
                    deps.extend(self.clauses[d]["id"] for d in inputs)
                    goal = f"∀ o : Obs, ({conj(inputs)}) → {goal}"
                plan = proposal(self, key, inputs, guard=guard) if all(self.clauses[x]["ok"] for x in inputs) else None
                if not plan:
                    raise SystemExit(f"{c['id']}: unsupported scoped arithmetic domain {goal}")
                c.setdefault("scoped_domains", []).append(dict(goal=goal, observed=guard["observed"], tree=plan["tree"]))
            if deps:
                c["domain_deps"] = list(dict.fromkeys(deps))

    def child_ensures(self, key, seen=None):
        seen = seen or set()
        r = self.clauses[key]
        out = []
        for c in sorted(r["cites"]):
            if c in seen or c not in self.clauses:
                continue
            seen.add(c)
            cr = self.clauses[c]
            if cr["scope"]["kind"] == "subdesign" and cr["scope"] is not r["scope"] and cr["kind"] == "ensures":
                out.append(c)
            elif cr["scope"] is r["scope"]:
                out += self.child_ensures(c, seen)
        return out

    def sample_def(self):
        """A proposed point, independent of the contract and its required ranges."""
        if not self.sample:
            return []
        fields = []
        for kind, params in (("v", ["n"]), ("i", ["ref", "pin"])):
            expr = "0"
            for (tag, *names), value in reversed(sorted(self.sample.items())):
                if kind != tag:
                    continue
                test = " && ".join(f"{p} == {lean_str(n)}" for p, n in zip(params, names, strict=True))
                expr = f"if {test} then {lean_rat(Fraction(value))} else\n     {expr}"
            fields.append(f"fun {' '.join(params)} =>\n     {expr}")
        return ["/-- Candidate observation. ClauseProofs checks the applicable hypotheses. -/",
                "def sample : Obs :=", "  ⟨" + fields[0] + ",", "   " + fields[1] + "⟩", ""]

    def lean(self, design_label):
        defs = self.run()
        trusted = [k for k in self.order if self.trusted(self.clauses[k])]
        tobs = set()
        for k in trusted:
            tobs |= self.inlined_obs(k)
        def conj(ks):
            return " ∧ ".join(f"{q(a)}.{q(b)} o" for a, b in ks if self.clauses[a, b]["ok"]) or "True"
        out = [
            "-- GENERATED by formal/extract/extract.py (clauses); do not edit.",
            f"-- from: {comment_text(design_label)}",
            "-- Every statement below is a translation of a clause in CoHDL source",
            "-- (<name>-contracts.json, schema 2). See ClauseCheck.lean and ClauseProofs.lean.",
            "import CohdlVerify.ClauseSem",
            "import ResistancePaths",
            "import CohdlVerify.SeqSem",
            *self.extra_imports,
            f"import Generated.{self.const[0].upper() + self.const[1:]}",
            "",
            "set_option linter.unusedVariables false",
            "",
            f"namespace Clauses.{self.ns}",
            "open CohdlVerify",
            "",
            "/-! ## Netlist terms (each `_eq` is checked by the kernel against the extracted design) -/",
            "",
        ]
        out.extend(emit_selected(self.spec_rows, self.attachments, self.const_name, lean_str, lean_rat))
        for key, pin, net in observation_bindings(self.clauses.values()):
            name = f"(sym! {lean_str(net)})"
            terminal = ".pin " + " ".join(f"(sym! {lean_str(x)})" for x in pin) if pin else ".net " + name
            out.append(f"theorem {key} : {self.const_name}.terminalNet? ({terminal}) = some {name} := by decide +kernel")
        for name in sorted(self.consts):
            v, query, comment = self.consts[name]
            out.append(f"/-- {comment_text(comment)} -/")
            out.append(f"def t.{q(name)} : Rat := {lean_rat(v)}")
            out.append(f"theorem t.{q(name)}.eq : {query} = some t.{q(name)} := by decide +kernel")
            out.append("")
        out += ["/-! ## Clauses -/", ""]
        for d in defs:
            out += [d, ""]
        out += self.sample_def()
        out += ["/-! ## Obligations -/", "",
                "/-- Every trusted clause (device datasheet `ensures`, design `requires`). -/",
                f"def Flat (o : Obs) : Prop := {conj(trusted)}",
                "/-- The trusted clauses are jointly satisfiable. -/",
                "def Consistent : Prop := ∃ o : Obs, Flat o" + (" ∧ " + self.operating if self.operating else ""), ""]
        for sc in self.scopes:
            if sc["kind"] != "device":
                out.append(f"def {q(sc['lean'])}.Hreq (o : Obs) : Prop := {conj(self.hreq(sc))}")
        out.append("")
        meta, quantities, scoped_definitions = [], [], []
        for k in self.order:
            r = self.clauses[k]
            sc = r["scope"]
            name = f"{q(k[0])}.{q(k[1])}"
            m = dict(id=r["id"], lean=f"Clauses.{self.ns}.{k[0]}.{k[1]}", scope=sc["label"], scope_kind=sc["kind"],
                     kind=r["kind"], text=r["text"], source=r["source"], span=r["span"],
                     where=f"{r['span']['file']}:{r['span']['line']}", deps=[], translatable=r["ok"],
                     reason=r["reason"], refutable=False, obligation=None, check=clause_key(r["id"]))
            if "attachment" in r:
                m["attachment"] = r["attachment"]
                m["external"] = r["external"]
                m["mpn"] = sc["rec"]["mpn"]
            if r["ok"] and r["defined"] != "True":
                m["domain"] = r["defined"]
            m["declaration"] = sc["decl"]["path"].split("::")[-1] + "." + r["name"]
            m["literals"] = r["literals"]
            m["resistances"] = {t: str(self.consts[t][0]) for t in r["terms"]}
            m["specs"] = r["specs"]
            m["references"] = [".".join(x) for x in sorted(r["cites"])]
            m["voltage_pins"] = r["voltage_pins"]
            m["current_pins"] = r["current_pins"]
            m["voltage_nets"] = r["voltage_nets"]
            if r["kind"] == "quantity" and not self.quantity_obligations:
                if not r["ok"]:
                    raise SystemExit("untranslated quantity " + r["id"])
                quantities.append(m)
                continue
            meta.append(m)
            if not r["ok"]:
                m["obligation"] = "untranslatable"
                continue
            if k in trusted:
                m["obligation"] = "trusted"
                if sc["kind"] == "device":
                    m["deps"] = [self.clauses[x]["id"] for x in self.hreq(sc)]
                continue
            if r["kind"] == "quantity":
                m["obligation"] = "defined"
                if r["scoped"]:
                    scoped_definitions.append((name, m))
                else:
                    out.append(f"def {name}.Defined : Prop := {r['defined']}")
                continue
            if r["kind"] == "requires":
                # discharged in the enclosing scope (device: its node; subdesign: the parent)
                encl = sc["node"] if sc["kind"] == "device" else sc["node"].rsplit("::", 1)[0]
                esc = self.scope_of_node(encl)
                hyp = f"{q(esc['lean'])}.Hreq o" if esc else "True"
                deps = self.relevant_requirements(esc, k) if esc else []
                providers = voltage_providers(r, self.clauses)
                if providers or (esc and deps != self.hreq(esc)):
                    deps += providers
                    out.append(f"def {name}.Hyp (o : Obs) : Prop := {conj(deps)}")
                    hyp = f"{name}.Hyp o"
                m["deps"] = [self.clauses[x]["id"] for x in deps]
                out.append(f"def {name}.Proved : Prop := ∀ o : Obs, {hyp} → {name} o")
            else:
                hyps = list(dict.fromkeys(self.relevant_requirements(sc, k) + self.guarantees(k)
                                          + self.child_ensures(k)))
                m["deps"] = [self.clauses[x]["id"] for x in hyps]
                out.append(f"def {name}.Hyp (o : Obs) : Prop := {conj(hyps)}")
                out.append(f"def {name}.Proved : Prop := ∀ o : Obs, {name}.Hyp o → {name} o")
            m["refutable"] = self.inlined_obs(k) <= tobs
            m["guards"] = list(self.counterexample_guards(r))
            out.append(f"def {name}.Refuted : Prop := ∃ o : Obs, Flat o ∧ ¬ {name} o")
            m["obligation"] = "proof"
            inputs = deps if r["kind"] == "requires" else hyps
            plan = proposal(self, k, inputs) if all(self.clauses[x]["ok"] for x in inputs) else None
            if self.sample and m["refutable"] and self.inlined_obs(k) and tobs <= self.sample.keys():
                plan = refutation_at_sample(self, k, plan, trusted)
            if plan is not None:
                m["auto"] = plan
        out.append("")
        self.scoped_domains(meta + quantities, conj)
        for name, m in scoped_definitions:
            guards = [m["domain"]] if m.get("domain") else []
            guards.extend("(" + g["goal"] + ")" for g in m["scoped_domains"])
            out.append(f"def {name}.Defined : Prop := " + " ∧ ".join(guards))
        seqmeta = [self.sequence(sq, out) for sq in self.doc.get("sequences", [])]
        out += [f"end Clauses.{self.ns}", ""]
        return "\n".join(out), dict(design=self.dname, ns=self.ns, clauses=meta, quantities=quantities, sequences=seqmeta,
                                    selected_specs=selected_meta(self.spec_rows), resistance_paths=self.paths,
                                    trusted=[self.clauses[k]["id"] for k in trusted])

    # ---- sequences -------------------------------------------------------
    def sequence(self, sq, out):
        return emit_sequence(sq, self.bind[self.dname], out,
                             pull_of=self.pull_of, path_check=self.path_check)


def write_clauses(a, generator, *, semiconductor_list=False):
    contracts = Path(a.contracts).read_bytes()
    design = parse_built(a.workdir, a.design, a.label or "", contracts=contracts)
    gen = generator(checked_json(contracts, a.contracts), design, a.const, a.ns)
    text, meta = gen.lean(a.label or a.design)
    meta["contracts_sha256"] = sha256(contracts).hexdigest()
    if semiconductor_list:
        meta["semiconductors"] = {r: p["mpn"] for r, p in design.parts.items()
                                  if p["fitted"] and r.startswith(("U", "Q", "D"))}
    validate_evidence(meta)
    write(a.out, text)
    write(a.meta, json.dumps(meta, indent=1, sort_keys=True) + "\n")


def write_checks(a, *, operating):
    """Ascribe manual proofs first, then try arithmetic on the remaining obligations."""
    meta = checked_json(Path(a.meta).read_bytes(), a.meta)
    validate_evidence(meta)
    code = Path(a.proofs).read_text(encoding="utf-8")
    P = f"Clauses.{meta['ns']}"
    have = hand_proofs(code, P)
    out = ["-- GENERATED by formal/extract/extract.py (checks); do not edit.",
           "import ClauseProofs", "import ContractBounds", "",
           f'def ClauseCheck.{meta["ns"]}.evidenceInput : String := "{proof_input_digest(meta)}"', "",
           f"namespace ClauseCheck.{meta['ns']}", "open CohdlVerify", ""]
    out.extend(domain_checks(meta))
    for c in meta["clauses"]:
        sc, nm = c["id"].rsplit(".", 1)
        base = f"{q(sc)}.{q(nm)}"
        if not any(f"{base}.{s}" in have for s in ("proved", "refuted", "defined")):
            out.extend(automatic_check(c, P, base, q, consistent="consistent" in have, operating=operating,
                                       flat_sample="flat_sample" in have))
            continue
        for suffix, prop in (("proved", "Proved"), ("refuted", "Refuted"), ("defined", "Defined")):
            if f"{base}.{suffix}" in have:
                out.append(f"theorem {c['check']}_{suffix} : {P}.{base}.{prop} := {P}.{base}.{suffix}")
    local = {f"ClauseCheck.{meta['ns']}." + line.split()[1] for line in out if line.startswith("theorem ")}
    out.extend(compose(meta, local, q))
    if "consistent" in have:
        out.append(f"theorem consistent : {P}.Consistent := {P}.consistent")
    end = ["", f"end ClauseCheck.{meta['ns']}", ""]
    dest = a.out
    if split := getattr(a, "sequence_proofs", None):
        # A failed wiring proof must not prevent the arithmetic module from
        # compiling. Standalone probes can still use a single output file.
        proof_file, dest = split
        if Path(dest).resolve() == Path(a.out).resolve():
            raise SystemExit("the value and sequence checks need different output files")
        have = hand_proofs(Path(proof_file).read_text(encoding="utf-8"), P)
        write(a.out, "\n".join(out + end))
        out = [out[0], "import ClauseCheck", "import SequenceProofs", "",
               f"namespace ClauseCheck.{meta['ns']}", "open CohdlVerify", ""]
    for s_ in meta["sequences"]:
        sns = f"seq.{q(s_['name'])}"
        for dsg in a.designs.split(","):
            if f"{sns}.wiring_{dsg}" in have:
                out.append(f"theorem {ident('seq_' + s_['name'])}_wiring_{dsg} : {P}.{sns}.wiring Generated.{dsg} = true := {P}.{sns}.wiring_{dsg}")
            for inv in s_["invariants"]:
                base = f"{sns}.{q(inv['name'])}"
                if f"{base}.holds_{dsg}" in have:
                    out.append(f"theorem {inv['check']}_holds_{dsg} : {P}.{base}.Holds Generated.{dsg} := {P}.{base}.holds_{dsg}")
                if f"{base}.fails_{dsg}" in have:
                    out.append(f"theorem {inv['check']}_fails_{dsg} : ¬ {P}.{base}.Holds Generated.{dsg} := {P}.{base}.fails_{dsg}")
    write(dest, "\n".join(out + end))
