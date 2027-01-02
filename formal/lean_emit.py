"""Shared Lean identifiers, physical paths and sequence translation."""
import re


def lean_str(s: str) -> str:
    escaped = s.replace("\\", "\\\\").replace('"', '\\"')
    return '"' + re.sub(r"[\x00-\x1f\x7f]", lambda m: f"\\x{ord(m[0]):02x}", escaped) + '"'


def comment_text(s: str) -> str:
    """Keep source snippets and file names inside a single Lean comment."""
    s = s.replace("-/", "- /").replace("/-", "/ -")
    return re.sub(r"[\x00-\x1f\x7f]", lambda m: f"\\x{ord(m[0]):02x}", s)


class Untranslatable(Exception):
    pass


def q(s: str) -> str:
    if "»" in s or "«" in s or not s or not s.isprintable():
        raise Untranslatable(f"identifier {s!r}")
    return "«" + s + "»"


def boolean_value(value):
    if type(value) is not bool:
        raise SystemExit(f"expected a Boolean value, got {value!r}")
    return value


def ident(s: str) -> str:
    return re.sub(r"[^A-Za-z0-9_]", "_", s)


def path_resistance(gen, e, sc, acc):
    """Propose a path sum. Lean recomputes every terminal and hop from Design."""
    if "resistance_paths" not in gen.doc.get("required_features", ()):
        raise SystemExit("missing resistance_paths manifest")
    tolerance = e["op"] == "resistor_tolerance_between"
    if tolerance:
        if ("resistance_path_specs" not in gen.doc["required_features"]
                or e.get("path_spec") != "tolerance" or e.get("unit") != "Tolerance"):
            raise SystemExit("missing or malformed resistance_path_specs binding")
    elif "path_spec" in e or e.get("unit", "Resistance") != "Resistance":
        raise SystemExit("invalid resistance path result type")
    terminals = e["terminals"]
    if len(terminals) < 2 or (len(terminals) == 2) != (e["op"] != "series_resistance"):
        raise SystemExit("invalid resistance path length")
    nq = gen.nq
    nets, labels, args = [], [], []
    sym = lambda x: f"(sym! {lean_str(x)})"
    for t in terminals:
        if t["prop"] != "net":
            raise SystemExit("a resistance path must use physical net terminals")
        if t["kind"] == "pin":
            rec = gen.inst_rec(sc, t["via"])
            ref, pin = rec["designator"], t["pin"]
            label = f"{ref}.{pin}"
            net = rec["pins"].get(pin)
            if not nq.d.parts.get(ref, {}).get("fitted") or not net or nq.net_of_pin(ref, pin) != net:
                raise Untranslatable(f"unbound or unfitted terminal {label}")
            arg = f".pin {sym(ref)} {sym(pin)}"
        elif t["kind"] in ("port", "net"):
            if t["kind"] == "net":
                net = gen.bind[sc["node"]]["nets"].get(t["net"])
            else:
                node = sc["node"] if t["via"] is None else f"{sc['node']}::{t['via']}"
                net = gen.bind[node]["ports"].get(t["port"])
            if not net or net not in nq.d.nets:
                raise Untranslatable(f"missing physical path terminal {t}")
            label, arg = net, f".net {sym(net)}"
        else:
            raise SystemExit(f"unsupported path terminal {t['kind']}")
        if net in nets:
            raise Untranslatable(f"repeated resistance path net {net}")
        nets.append(net)
        args.append(arg)
        labels.append(label)

    chain, total = [], 0
    for i, (a, b) in enumerate(zip(nets, nets[1:])):
        ref, value = nq.resistance_hop(a, b)
        if i and nq.populated(a) != {chain[-1], ref}:
            raise Untranslatable(f"loaded series midpoint {a}")
        if any(nq.shared_resistors(a, z) for z in nets[i+2:]):
            raise Untranslatable(f"resistor bypasses a series hop at {a}")
        chain.append(ref)
        total += value
    name = "path(" + ",".join(labels) + ").resistance"
    expected = ", ".join(sym(r) for r in chain)
    query = f"{gen.const_name}.pathResistance? [{', '.join(args)}] (some [{expected}])"
    if name in gen.consts and gen.consts[name][:2] != (total, query):
        raise SystemExit(f"conflicting path terms for {name}")
    path = gen.paths.setdefault(name, dict(refs=chain, nets=nets, ohms=str(total)))
    acc.setdefault("terms", set()).add(name)
    term = gen.term(name, total, query, " + ".join(chain) + " on " + " → ".join(nets))
    if tolerance:
        ref, = chain
        if ref not in gen.by_ref:
            raise SystemExit(f"{ref}: missing physical binding for resistance path specification")
        gen.selected_spec(gen.by_ref[ref], "tolerance", "Tolerance", acc)
        path["tolerance_spec"] = field = ref + ".tolerance"
        name = name.removesuffix(".resistance") + ".tolerance"
        query = f"{gen.const_name}.pathTolerance? selectedSpecs [{', '.join(args)}] {sym(ref)}"
        term = gen.term(name, gen.consts[field][0], query, f"{field} on " + " → ".join(nets))
    gen.path_terms[sc["lean"], id(e)] = name
    return term


def emit_sequence(sq, root, out, *, pull_of, path_check):
    """Emit an indexed model and its physical bindings in the same pass."""
    items, nets, nidx, iidx, assumes, invs = [], [], {}, {}, [], []
    bindings, seen_nets, wiring = [], set(), []

    def net(name):
        value = root["nets"].get(name)
        if not value:
            raise Untranslatable(f"missing IR net for sequence signal {name}")
        if value in seen_nets:
            raise Untranslatable(f"aliased sequence signals on {value}")
        seen_nets.add(value)
        return f"(sym! {lean_str(value)})"

    def controller(it):
        inst = it["inst"]
        path = f"{root['node']}::{inst}"
        rec = root["instances"].get(inst)
        if (not rec or rec["path"] != path or it.get("path") != path
                or not rec.get("mpn") or not rec.get("designator")
                or it.get("designator") != rec["designator"]):
            raise Untranslatable(f"missing or stale controller binding for {path}")
        return f"(.controller (sym! {lean_str(rec['designator'])}) (sym! {lean_str(rec['mpn'])}))"

    def level_name(value):
        if value not in ("low", "high", "float"):
            raise Untranslatable(f"unsupported sequence level {value!r}")
        return f"Seq.{value}"

    def level(e):
        t = e.get("target") or {}
        if t.get("kind") == "level":
            return f".lit {level_name(t['value'])}"
        if t.get("kind") == "seq_net" and t["prop"] in ("level", "drive") and t["net"] in nidx:
            return f".{'lvl' if t['prop'] == 'level' else 'drv'} {nidx[t['net']]}"
        raise Untranslatable("level expression")

    def boolean(e):
        op = e["op"]
        if op == "bool":
            return ".tt" if boolean_value(e["value"]) else ".ff"
        if op == "ref":
            t = e["target"]
            if t["kind"] != "seq_item" or t["name"] not in iidx:
                raise Untranslatable("unavailable sequence item")
            return f"(.item {iidx[t['name']]})"
        if op == "not":
            return f"(.not {boolean(e['arg'])})"
        if op in ("and", "or", "implies"):
            tag = "imp" if op == "implies" else op
            return f"(.{tag} {boolean(e['lhs'])} {boolean(e['rhs'])})"
        if op in ("eq", "ne"):
            if e["lhs"].get("unit") == "Level":
                return f"(.l{op} ({level(e['lhs'])}) ({level(e['rhs'])}))"
            return f"(.b{op} {boolean(e['lhs'])} {boolean(e['rhs'])})"
        raise Untranslatable(f"sequence operator {op}")

    # Guard expressions read earlier items only. Assumptions and invariants
    # read the entire settled state and are translated after the last item.
    pending_assumptions = []
    for it in sq["items"]:
        kind = it["item"]
        if kind in ("input", "rail", "soft", "controller"):
            nm = it["inst"] if kind == "controller" else it["net"]
            if nm in iidx:
                raise Untranslatable(f"duplicate sequence item {nm}")
            if kind == "input":
                items.append(".input")
            elif kind == "rail":
                items.append(f"(.rail {boolean(it['when'])})")
            elif kind == "soft":
                items.append(f"(.soft {boolean(it['supply'])} {boolean(it['enable'])})")
            else:
                supply = boolean(it["supply"])
                for n in it["drives"]:
                    if n in nidx:
                        raise Untranslatable(f"duplicate driven net {n!r}")
                    nidx[n] = len(nets)
                    nets.append(n)
                items.append(f"(.ctrl {supply} [{', '.join(str(nidx[n]) for n in it['drives'])}])")
            bindings.append(controller(it) if kind == "controller" else f"(.net {net(nm)})")
            iidx[nm] = len(items) - 1
            if kind != "input":
                wiring.append(it["text"])
        elif kind == "assume":
            pending_assumptions.append(it)
        elif kind == "invariant":
            invs.append(it)
        else:
            raise Untranslatable(f"sequence item {kind!r}")
    anames = {}
    for it in pending_assumptions:
        if it["name"] in anames or it["net"] not in nidx:
            raise Untranslatable(f"invalid sequence assumption {it['name']}")
        anames[it["name"]] = len(assumes)
        values = it["values"]
        if not isinstance(values, list) or not values or len(values) != len(set(values)):
            raise Untranslatable(f"invalid drive levels for {it['name']}")
        vals = ", ".join(level_name(v) for v in values)
        assumes.append(f"⟨{nidx[it['net']]}, [{vals}], {boolean(it['when'])}⟩")
    ns = f"seq.{q(sq['name'])}"
    title = comment_text(f"## sequence `{sq['name']}` ({sq['span']['file']}:{sq['span']['line']})")
    out.append(f"/-! {title} -/")
    out.append("")
    for nm, i in sorted(iidx.items(), key=lambda kv: kv[1]):
        out.append(f"def {ns}.i.{q(nm)} : Nat := {i}")
    for nm in nets:
        out.append(f"def {ns}.n.{q(nm)} : Nat := {nidx[nm]}")
    out.append(f"def {ns}.model (pulls : List Nat) : Seq.Model where")
    out.append(f"  items := [{', '.join(items)}]")
    out.append(f"  nets := {len(nets)}")
    out.append("  pulls := pulls")
    out.append(f"  assumes := [{', '.join(assumes)}]")
    out.append(f"def {ns}.bindings : Seq.Wiring where")
    out.append(f"  items := [{', '.join(bindings)}]")
    out.append(f"  drives := [{', '.join(map(net, nets))}]")
    out.append(f"def {ns}.pullsOf (d : Design) : List Nat :=")
    out.append(f"  {ns}.bindings.drives.map fun n => Seq.pullCode ({pull_of} n)")
    out.append(f"def {ns}.wiring (d : Design) : Bool :=")
    if wiring:
        out.append(f"  {path_check} d ({ns}.model ({ns}.pullsOf d)) {ns}.bindings")
    else:
        # Inputs only: require actual nets, without inventing a device role.
        roles = ", ".join(f".input {lean_str(root['nets'][nm])}" for nm in iidx)
        out.append(f"  {ns}.bindings.check d ({ns}.model []) [{roles}]")
    meta = dict(name=sq["name"], where=f"{sq['span']['file']}:{sq['span']['line']}", invariants=[],
                assumes=list(anames), wiring=wiring)
    for it in invs:
        iname = f"{ns}.{q(it['name'])}"
        if (not isinstance(it["under"], list) or len(it["under"]) != len(set(it["under"]))
                or any(u not in anames for u in it["under"])):
            raise Untranslatable(f"invalid assumptions for invariant {it['name']}")
        under = [anames[u] for u in it["under"]]
        doc = comment_text(f"`{it['text']}` · {it['span']['file']}:{it['span']['line']}")
        out.append(f"/-- {doc} -/")
        out.append(f"def {iname} : Seq.BExp := {boolean(it['expr'])}")
        out.append(f"def {iname}.under : List Nat := {under}")
        out.append(f"def {iname}.Holds (d : Design) : Prop := Seq.Holds ({ns}.model ({ns}.pullsOf d)) {iname}.under {iname}")
        meta["invariants"].append(dict(name=it["name"], text=it["text"], under=it["under"], span=it["span"],
                                       where=f"{it['span']['file']}:{it['span']['line']}",
                                       lean=f"seq.{sq['name']}.{it['name']}", check=ident(f"seq_{sq['name']}_{it['name']}")))
    out.append("")
    return meta
