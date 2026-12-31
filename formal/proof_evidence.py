"""Shared evidence rules for the two schema-2 Lean backends."""
import re

from automatic import validate_variation


def observation_bindings(rows):
    """Every physical terminal behind an Obs projection needs an audit."""
    for kind in ("voltage_pin", "current_pin"):
        pins = sorted({item for c in rows for item in c.get(kind + "s", {}).items()})
        for i, (label, net) in enumerate(pins):
            yield f"{kind}_{i}", label.rsplit(".", 1), net
    for i, net in enumerate(sorted({n for c in rows for n in c.get("voltage_nets", [])})):
        yield f"voltage_net_{i}", None, net


def voltage_providers(req, clauses):
    """Select visible subdesign guarantees on a required voltage net.

    A device sees its enclosing subdesign and immediate children. A
    subdesign input sees siblings, never its own outputs. These are
    hypotheses only. Admission still requires an acyclic chain of proofs.
    """
    scope = req["scope"]
    if scope["kind"] not in ("device", "subdesign"):
        return []
    nets = {obs for obs in req["obs"] if obs[0] == "v"}
    device = scope["kind"] == "device"
    parent = scope["node"] if device else scope["node"].rsplit("::", 1)[0]
    providers = []
    for k, c in clauses.items():
        if not (c["ok"] and c["kind"] == "ensures" and c["scope"]["kind"] == "subdesign"
                and nets.intersection(c["obs"])):
            continue
        node = c["scope"]["node"]
        if not device and node == scope["node"]:
            continue
        if device and any(owner == scope["lean"] for owner, _ in c["cites"]):
            continue
        if (device and node == parent) or node.rsplit("::", 1)[0] == parent:
            providers.append(k)
    return providers


def arithmetic_domain(expr, translate, label):
    """Check every divisor and quantified range over its entire domain.

    Even under an existential all possible values need defined arithmetic.
    An inner range is checked under the outer binders, never under itself.
    """
    closed, scoped = {}, {}

    def guard(term, binders):
        acc = dict(obs=set(), cites=set(), domain_for=label)
        text = translate(term, acc)
        if acc.get("parameters"):
            raise SystemExit(f"{label}: unconstrained quantity parameter in arithmetic domain")
        if not acc["obs"] and not acc.get("bound"):
            closed[text] = None
            return
        if acc.get("bound"):
            for b in reversed(binders):
                term = dict(op="forall", var=b["var"], lo=b["lo"], hi=b["hi"], body=term)
            text = translate(term, acc)
        scoped[text] = dict(expr=term, observed=bool(acc["obs"]), text=text)

    def visit(e, binders):
        if e["op"] == "div":
            guard(dict(op="ne", lhs=e["rhs"], rhs=dict(op="num", value="0")), binders)
        elif e["op"] in ("forall", "exists"):
            guard(dict(op="le", lhs=e["lo"], rhs=e["hi"]), binders)
            visit(e["body"], (*binders, e))
        for k in ("lhs", "rhs", "arg", "value", "lo", "hi"):
            if isinstance(e.get(k), dict):
                visit(e[k], binders)
        for arg in e.get("args", []):
            visit(arg, binders)

    visit(expr, ())
    return " ∧ ".join(closed) or "True", list(scoped.values())


def domain_checks(meta):
    for c in meta["clauses"] + meta.get("quantities", []):
        if c.get("domain"):
            yield f"open Clauses.{meta['ns']} in"
            yield f"theorem {c['check']}_domain : {c['domain']} := by decide +kernel"
        for i, guard in enumerate(c.get("scoped_domains", [])):
            from automatic import Unsupported, certificate
            try:
                proof = certificate(guard["tree"])
            except Unsupported:
                raise SystemExit(f"{c['id']}: cannot establish scoped arithmetic domain {guard['goal']}")
            if guard["observed"]:
                proof = "fun _ h => " + proof
            yield f"open Clauses.{meta['ns']} ContractBounds in"
            yield f"theorem {c['check']}_domain_{i} : {guard['goal']} := {proof}"


def clause_key(identifier):
    # Keep existing simple keys. A scope with an underscore or a nested
    # path cannot use '_' as a separator. Hex keys contain no separator.
    scope, sep, name = identifier.rpartition(".")
    if not sep or not scope or not name:
        raise SystemExit(f"invalid clause ID {identifier!r}")
    if re.fullmatch(r"[A-Za-z][A-Za-z0-9]*", scope) and re.fullmatch(r"[A-Za-z0-9_]+", name):
        return scope + "_" + name
    return "encoded" + identifier.encode("utf-8").hex()


def validate_evidence(meta):
    """Validate both at ascription time and when consuming the audit."""
    owners = {}
    for c in meta["clauses"] + meta.get("quantities", []):
        name = c["id"]
        key = clause_key(name)
        if c["check"] != key or c["lean"] != f"Clauses.{meta['ns']}.{name}":
            raise SystemExit(f"mismatched proof identity for {name}: expected {key}")
        if key in owners:
            raise SystemExit(f"duplicate clause ID {name}")
        owners[key] = name
        if c["obligation"] == "trusted":
            role = c["scope_kind"], c["kind"]
            if role == ("device", "ensures"):
                if not (c["source"] or "").strip():
                    raise SystemExit(f"missing datasheet source for {name}")
            elif role != ("design", "requires"):
                raise SystemExit(f"invalid trusted obligation for {name}")
    rows = {c["id"]: c for c in meta["clauses"]}
    if "trusted" in meta and meta["trusted"] != [k for k in rows if rows[k]["obligation"] == "trusted"]:
        raise SystemExit("trusted clause inventory does not match Flat")
    for key, c in rows.items():
        if c.get("auto"):
            validate_variation(key, c["auto"], meta.get("trusted", []))
        for field in ("deps", "guards", "domain_deps"):
            edges = c.get(field, [])
            if len(edges) != len(set(edges)) or any(
                    d not in rows or rows[d]["obligation"] == "defined" for d in edges):
                raise SystemExit(f"{key}: invalid {field} in proof metadata")
        if any((rows[d]["scope_kind"], rows[d]["kind"]) != ("subdesign", "requires")
               for d in c.get("guards", [])):
            raise SystemExit(f"{key}: invalid counterexample guard")
    sequences = set()
    invariants = {}
    for seq in meta["sequences"]:
        name = seq["name"]
        if name in sequences or not re.fullmatch(r"[A-Za-z0-9_]+", name):
            raise SystemExit(f"duplicate or unsupported sequence name {name!r}")
        sequences.add(name)
        for inv in seq["invariants"]:
            label = f"{name}.{inv['name']}"
            key = f"seq_{name}_{inv['name']}"
            if not re.fullmatch(r"[A-Za-z0-9_]+", key) or inv["check"] != key:
                raise SystemExit(f"mismatched invariant key for {label}")
            if key in invariants:
                raise SystemExit(f"ambiguous invariant key {key}: {invariants[key]}, {label}")
            invariants[key] = label


def require_sequence_scope(meta, name, expected):
    """Keep the board's reviewed obligations and firmware assumptions visible."""
    seq = next((s for s in meta["sequences"] if s["name"] == name), None)
    if seq is None:
        raise SystemExit(f"missing sequence {name}")
    actual = {inv["name"]: inv["under"] for inv in seq["invariants"]}
    for key, assumptions in expected.items():
        if key not in actual:
            raise SystemExit(f"missing invariant {name}.{key}")
        if sorted(actual[key]) != sorted(assumptions) or not set(assumptions) <= set(seq["assumes"]):
            raise SystemExit(f"review firmware assumptions for {name}.{key}")


def sequence_verdict(checked, prefix, seq, inv, design):
    """Require a matching netlist bridge and exactly one polarity for this design."""
    base = prefix + inv["check"]
    yes, no = base + "_holds_" + design, base + "_fails_" + design
    if yes in checked and no in checked:
        raise SystemExit(f"conflicting sequence evidence for {base} on {design}")
    if f"{prefix}seq_{seq['name']}_wiring_{design}" in checked:
        if yes in checked:
            return "proved", yes
        if no in checked:
            return "refuted", no
    return "unknown", "—"


def local_evidence(meta, checked):
    pre = "ClauseCheck." + meta["ns"] + "."
    raw = {}
    for c in meta["clauses"]:
        c.pop("blocked", None)
        base = pre + c["check"]
        auto = pre + "auto." + c["check"]
        c.pop("automatic", None)
        suffixes = ("_proved", "_refuted", "_defined")
        proposed = [suffix for suffix in suffixes if auto + suffix in checked]
        plan = c.get("auto") or {}
        sampled = bool(plan.get("at_sample"))
        if (auto + "_at_sample" in checked) != (sampled and proposed == ["_refuted"]):
            raise SystemExit("unpaired sample evidence for " + c["id"])
        if sampled and proposed and (proposed != ["_refuted"] or not plan.get("observed")
                                     or not c["refutable"] or not plan.get("origin", {}).get("readings")):
            raise SystemExit("invalid sample evidence for " + c["id"])
        if "_refuted" in proposed and plan.get("observed") and not sampled:
            raise SystemExit("missing observation witness for " + c["id"])
        if proposed:
            if "_defined" in proposed:
                if proposed != ["_defined"] or c["obligation"] != "defined":
                    raise SystemExit("unexpected automatic definition evidence for " + c["id"])
            elif c["obligation"] != "proof" or not c.get("auto"):
                raise SystemExit("unexpected automatic evidence for " + c["id"])
            if any(base + suffix in checked for suffix in suffixes):
                raise SystemExit("conflicting automatic and manual evidence for " + c["id"])
            base = auto
            c["automatic"] = True
        if base + "_proved" in checked and base + "_refuted" in checked:
            raise SystemExit("conflicting evidence for " + c["id"])
        ob = c["obligation"]
        if ob == "trusted":
            v = "trusted"
        elif ob == "defined":
            v = "proved" if base + "_defined" in checked else "unknown"
        elif ob == "proof" and base + "_proved" in checked:
            v = "proved"
        elif ob == "proof" and base + "_refuted" in checked and c["refutable"]:
            v = "refuted"
        else:
            v = "unknown"
        raw[c["id"]] = v
    return raw


def admission(meta, raw):
    # Start with no admitted facts. A cycle of unchecked prerequisites
    # cannot make itself valid, even when every local implication was proved.
    eff = {k: "unknown" for k in raw}
    order = []
    pending = [c for c in meta["clauses"] if raw[c["id"]] in ("proved", "trusted")]
    while pending:
        blocked = []
        for c in pending:
            if all(eff.get(d) in ("proved", "trusted") for d in prerequisites(c)):
                eff[c["id"]] = raw[c["id"]]
                order.append(c)
            else:
                blocked.append(c)
        if len(blocked) == len(pending):
            for c in blocked:
                c["blocked"] = [d for d in prerequisites(c) if eff.get(d) not in ("proved", "trusted")]
            break
        pending = blocked
    # A Flat witness uses every datasheet assumption, even when the
    # refuted formula itself has no local hypotheses.
    unavailable = [k for k in raw if raw[k] == "trusted" and eff[k] != "trusted"]
    for c in meta["clauses"]:
        if raw[c["id"]] == "refuted":
            guards = [k for k in prerequisites(c, counterexample=True) if eff.get(k) not in ("proved", "trusted")]
            if unavailable or guards:
                c["blocked"] = list(dict.fromkeys(unavailable + guards))
            else:
                eff[c["id"]] = "refuted"
                order.append(c)
    return order, eff


def prerequisites(c, *, counterexample=False):
    local = c.get("guards", []) if counterexample else c["deps"]
    return list(dict.fromkeys(local + c.get("domain_deps", [])))


def composed_key(c, verdict):
    return "composed." + c["check"] + "_" + verdict


def compose(meta, local, quote):
    """Reconstruct the complete application of every local implication.

    The kernel checks all projections, the order and types of the Hyp
    arguments, and the inputs at the actual counterexample observation.
    An assumed output remains explicitly paired with its prerequisites.
    """
    ns = "Clauses." + meta["ns"]
    raw = local_evidence(meta, local)
    order, eff = admission(meta, raw)
    rows = {c["id"]: c for c in meta["clauses"]}
    flat = [k for k in rows if raw[k] == "trusted"]

    def prop(key):
        scope, name = key.rsplit(".", 1)
        return f"{ns}.{quote(scope)}.{quote(name)} o"

    def conjunction(keys):
        return " ∧ ".join(map(prop, keys)) or "True"

    def witness(keys):
        if not keys:
            return "True.intro"
        terms = []
        for k in keys:
            name = composed_key(rows[k], eff[k])
            terms.append(f"({name} o h)" + (".1" if eff[k] == "trusted" else ""))
        return terms[0] if len(terms) == 1 else "⟨" + ", ".join(terms) + "⟩"

    yield ""
    yield "/-! ## Evidence under the common observation assumptions -/"
    for c in order:
        if c["obligation"] == "defined":
            continue
        key = c["id"]
        status = eff[key]
        head = "theorem " + composed_key(c, status) + " :"
        local_name = ("auto." if c.get("automatic") else "") + c["check"] + "_" + status
        proof = f"_root_.ClauseCheck.{meta['ns']}.{local_name}"
        if status == "refuted":
            guards = prerequisites(c, counterexample=True)
            yield f"{head} ∃ o : Obs, {ns}.Flat o ∧ ({conjunction(guards)}) ∧ ¬ {prop(key)} := by"
            yield f"  obtain ⟨o, h, bad⟩ := {proof}"
            yield f"  exact ⟨o, h, {witness(guards)}, bad⟩"
            continue
        head += f" ∀ o : Obs, {ns}.Flat o → {prop(key)}"
        deps = c["deps"]
        if status == "trusted":
            i = flat.index(key)
            fact = "h" + ".2" * i + (".1" if i + 1 < len(flat) else "")
            yield f"{head} ∧ ({conjunction(deps)}) :="
            yield f"  fun {'o' if deps else '_'} h => ⟨{fact}, {witness(deps)}⟩"
        else:
            yield head + " :="
            yield f"  fun o {'h' if deps else '_'} => {proof} o {witness(deps)}"


def clause_verdicts(meta, checked):
    validate_evidence(meta)
    pre = "ClauseCheck." + meta["ns"] + "."
    rows = meta["clauses"] + meta.get("quantities", [])
    # The diagnostic build skips board policy. It must still account for
    # every physical lookup used by the imported source-level obligations.
    prefix = f"Clauses.{meta['ns']}."
    reads = set(meta.get("selected_specs", {})) | set(meta.get("resistance_paths", {}))
    for path, info in meta.get("resistance_paths", {}).items():
        if spec := info.get("tolerance_spec"):
            if (not path.endswith(".resistance") or info.get("refs") != [spec.removesuffix(".tolerance")]
                    or not spec.endswith(".tolerance")
                    or meta["selected_specs"].get(spec, {}).get("unit") != "Tolerance"):
                raise SystemExit("mismatched resistance path specification " + path)
            reads.add(path.removesuffix(".resistance") + ".tolerance")
    attachments = set()
    for c in rows:
        reads.update(c.get("resistances", {}))
        reads.update(c.get("specs", []))
        if c.get("attachment"):
            attachments.add(c["id"].rsplit(".", 1)[0])
    for name in sorted(reads):
        if prefix + f"t.«{name}».eq" not in checked:
            raise SystemExit("missing physical lookup audit " + name)
    for i in range(len(attachments)):
        if prefix + f"attached_part_{i}" not in checked:
            raise SystemExit("missing part attachment audit")
    for key, pin, net in observation_bindings(rows):
        if prefix + key not in checked:
            location = ".".join(pin) if pin else net
            raise SystemExit(f"missing physical binding audit {key} for {location}")
    for c in rows:
        if c.get("domain") and pre + c["check"] + "_domain" not in checked:
            raise SystemExit("missing arithmetic domain proof for " + c["id"])
        for i in range(len(c.get("scoped_domains", []))):
            if pre + c["check"] + f"_domain_{i}" not in checked:
                raise SystemExit("missing scoped arithmetic domain proof for " + c["id"])
    raw = local_evidence(meta, checked)
    order, eff = admission(meta, raw)
    expected = {pre + composed_key(c, eff[c["id"]]) for c in order if c["obligation"] != "defined"}
    seen = {k for k in checked if k.startswith(pre + "composed.")}
    if missing := expected - seen:
        raise SystemExit(f"missing composed evidence: {sorted(missing)}")
    if stale := seen - expected:
        raise SystemExit(f"unexpected composed evidence: {sorted(stale)}")
    return raw, eff


def automatic_summary(meta, eff):
    rows = [c for c in meta["clauses"] if c.get("automatic")]
    proved = sum(eff[c["id"]] == "proved" for c in rows)
    refuted = sum(eff[c["id"]] == "refuted" for c in rows)
    return (f"Generated proofs (`auto.*`) account for {proved} proved and "
            f"{refuted} refuted clauses. Separate domain checks and blocked proofs are excluded.")
