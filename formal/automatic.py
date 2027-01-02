"""Propose kernel-checked proofs from arithmetic and scoped observations."""
from fractions import Fraction
import operator

from lean_emit import lean_str


class Unsupported(Exception):
    """No automatic evidence. The manual proof path stays available."""


ARITH = {"add": operator.add, "sub": operator.sub, "mul": operator.mul, "div": operator.truediv}
COMPARE = {"le": operator.le, "lt": operator.lt, "ge": operator.ge, "gt": operator.gt,
           "eq": operator.eq, "ne": operator.ne}


def projection(path, *, witness=False):
    """Render only projections of the generated right-associated Hyp."""
    if not isinstance(path, list) or any(type(i) is not int or i not in (1, 2) for i in path):
        raise Unsupported
    return ("body" if witness else "h") + "".join(f".{i}" for i in path)


def check_size(tree, *, two_sided=False):
    """Bound the expanded certificate, including repeated interval projections.

    A short chain of relations can reuse each endpoint several times. Its
    JSON and Lean term can be much larger than the source expression.
    """
    todo = [tree]
    for _ in range(4096):
        if not todo:
            return
        term = todo.pop()
        if isinstance(term, list):
            if two_sided and term and term[0] in ("upper", "exists_upper"):
                raise Unsupported
            todo.extend(term)
    if todo:
        raise Unsupported


def proposal(gen, key, hypotheses=(), *, guard=None, point=None, pick=None):
    """Expand resolved references into arithmetic data, never tactic text."""
    # A point substitutes concrete readings. When checking an input, pick
    # one end of an outer existential. The target may never choose its own
    # existential witness in order to claim a refutation.
    at_sample = point is not None
    witness = None
    budget = 4096
    order, active = {}, set()
    given, bounds = {}, {}
    windows = []
    observed = bool(gen.inlined_obs(key)) if guard is None else guard["observed"]

    def observable(e, sc):
        if e["op"] == "neg":
            inner = observable(e["arg"], sc)
            return ("neg", inner) if inner else None
        if e["op"] == "ref" and e["target"]["kind"] == "quantity":
            # An alias of a pin projects the same Obs field in Hyp.
            t = e["target"]
            r = gen.clauses[gen.quantity_key(sc, t)]
            if not r["params"]:
                return observable(r["expr"], r["scope"])
        if (e["op"] != "ref" or e["target"]["kind"] not in ("pin", "net", "port")
                or e["target"]["prop"] not in ("voltage", "current")):
            return None
        acc = dict(obs=set(), cites=set())
        gen.tr(e, sc, {}, acc)
        if len(acc["obs"]) != 1:
            raise Unsupported
        return next(iter(acc["obs"]))

    def upper_facts(e, sc, path, env, inner):
        """An existential only supplies a bound uniform in its witness.
        Save the exact projection to use inside the elimination proof.
        """
        nonlocal budget
        budget -= 1
        if budget < 0:
            raise Unsupported
        op = e["op"]
        if op == "and":
            upper_facts(e["lhs"], sc, path, env, inner + [1])
            upper_facts(e["rhs"], sc, path, env, inner + [2])
        elif op == "in":
            upper_facts(dict(op="le", lhs=e["value"], rhs=e["hi"]), sc, path, env, inner + [2])
        elif op in ("le", "ge"):
            a, b = (e["lhs"], e["rhs"]) if op == "le" else (e["rhs"], e["lhs"])
            obs = observable(a, sc)
            if obs:
                try:
                    term = visit(b, sc, env)
                    check_size(term, two_sided=True)
                    enclosure(term, ())
                except (Unsupported, ZeroDivisionError):
                    return
                bounds.setdefault(obs, ["exists_upper", path, inner, term])

    def facts(e, sc, path):
        """Only project conjunctions. Guards and disjunctions supply no facts."""
        nonlocal budget
        budget -= 1
        if budget < 0:
            raise Unsupported
        op = e["op"]
        if op == "and":
            facts(e["lhs"], sc, path + [1])
            facts(e["rhs"], sc, path + [2])
        elif op == "ref" and e["target"]["kind"] == "clause":
            t = e["target"]
            owner = (gen.clause_scope(sc, t), t["name"])
            if owner in gen.clauses and owner not in given:
                given[owner] = path
                r = gen.clauses[owner]
                facts(r["expr"], r["scope"], path)
        elif op == "in":
            obs = observable(e["value"], sc)
            if obs:
                windows.append((obs, e, sc, path))
        elif op == "exists":
            try:
                lo, hi = visit(e["lo"], sc, {}), visit(e["hi"], sc, {})
            except (Unsupported, ZeroDivisionError):
                return
            if isinstance(lo, str) and isinstance(hi, str) and Fraction(lo) <= Fraction(hi):
                env = {e["var"]: ["witness", lo, hi]}
                upper_facts(e["body"], sc, path, env, [])
        elif op in ("le", "ge"):
            a, b = (e["lhs"], e["rhs"]) if op == "le" else (e["rhs"], e["lhs"])
            obs = observable(a, sc)
            if obs:
                try:
                    upper = visit(b, sc, {})
                except (Unsupported, ZeroDivisionError):
                    return
                if isinstance(upper, str):
                    bounds.setdefault(obs, ["upper", upper, path])

    def resolve_windows():
        """Project interval relations in dependency order. A cycle alone
        supplies no endpoints, even if every observable is mentioned.
        """
        pending = windows
        for _ in range(8):
            unresolved = []
            for obs, e, sc, path in pending:
                try:
                    lo, hi = visit(e["lo"], sc, {}), visit(e["hi"], sc, {})
                    # Defer one-sided bounds until another premise yields
                    # an actual interval for the upstream observation.
                    check_size([lo, hi], two_sided=True)
                except (Unsupported, ZeroDivisionError):
                    unresolved.append((obs, e, sc, path))
                    continue
                if isinstance(lo, str) and isinstance(hi, str):
                    if Fraction(lo) <= Fraction(hi):
                        bounds[obs] = ["range", lo, hi, path]
                elif obs not in bounds or bounds[obs][0] in ("upper", "exists_upper"):
                    bounds[obs] = ["transfer", lo, hi, path]
            if not unresolved or len(unresolved) == len(pending):
                return
            pending = unresolved

    def expand(k, args):
        r = gen.clauses[k]
        if not r["ok"] or k in active or len(args) != len(r["params"]):
            raise Unsupported
        active.add(k)
        try:
            term = visit(r["expr"], r["scope"], dict(zip(r["params"], args)))
        finally:
            active.remove(k)
        if r["kind"] != "quantity":
            order[k] = None
        return term

    def visit(e, sc, env):
        nonlocal budget, witness
        budget -= 1
        if budget < 0:
            raise Unsupported
        op = e["op"]
        sub = lambda k: visit(e[k], sc, env)
        if op in ("lit", "num"):
            return str(Fraction(e["value"]))
        if op in ("resistance_between", "series_resistance", "resistor_tolerance_between"):
            name = gen.path_terms.get((sc["lean"], id(e)))
            if not name:
                raise Unsupported
            return str(gen.consts[name][0])
        if op in ("ref", "call"):
            t = e["target"]
            kind = t["kind"]
            if kind == "bound":
                return env[t["name"]]
            if kind == "clause":
                owner = gen.clause_scope(sc, t), t["name"]
                if owner in given:
                    return ["given", given[owner]]
                return expand(owner, [])
            if kind == "quantity":
                return expand(gen.quantity_key(sc, t), [visit(a, sc, env) for a in e.get("args", [])])
            if kind in ("spec", "generic"):
                rec, field = gen.spec_ref(sc, t)
                return str(gen.consts[rec["designator"] + "." + field][0])
            if kind == "pin" and t["prop"] == "resistance":
                ref = gen.inst_rec(sc, t["via"])["designator"]
                field = t["pin"] + ".resistance"
                return str(gen.consts[ref + "." + field][0])
            obs = observable(e, sc)
            if at_sample and obs in point:
                return ["probe"] if point[obs] is None else str(Fraction(point[obs]))
            if obs in bounds:
                return bounds[obs]
            raise Unsupported
        if op == "neg":
            obs = observable(e, sc)
            if obs in bounds:
                return bounds[obs]
            arg = sub("arg")
            return str(-Fraction(arg)) if isinstance(arg, str) else ["neg", arg]
        if op in ARITH:
            a, b = sub("lhs"), sub("rhs")
            if isinstance(a, str) and isinstance(b, str):
                v = ARITH[op](Fraction(a), Fraction(b))
                if max(v.numerator.bit_length(), v.denominator.bit_length()) > 2048:
                    raise Unsupported
                return str(v)
            if op == "sub" and a == b and isinstance(a, list) and a[0] == "var":
                return ["cancel"]
            return [op, a, b]
        if op == "exists" and pick and e is gen.clauses[key]["expr"]:
            lo, hi = sub("lo"), sub("hi")
            if not isinstance(lo, str) or not isinstance(hi, str) or Fraction(lo) > Fraction(hi):
                raise Unsupported
            value = hi if pick == "hi" else lo
            witness = dict(name=e["var"], unit=e.get("var_unit", "Number"), value=value)
            return visit(e["body"], sc, {e["var"]: value})
        if op == "forall":
            lo, hi = sub("lo"), sub("hi")
            if (not isinstance(lo, str) or not isinstance(hi, str) or Fraction(lo) > Fraction(hi)
                    or e["var"] in env or len(env) >= 8):
                raise Unsupported
            inner = {**env, e["var"]: ["var", len(env)]}
            return [op, lo, hi, visit(e["body"], sc, inner)]
        if op == "in":
            x = sub("value")
            return ["and", ["le", sub("lo"), x], ["le", x, sub("hi")]]
        if op in ("eq", "ne") and e["lhs"].get("unit") == "Bool":
            raise Unsupported
        if op == "eq" and not at_sample:
            left = observable(e["lhs"], sc)
            if left is not None and left == observable(e["rhs"], sc):
                return ["refl"]
        if op == "and" or op in COMPARE:
            return [op, sub("lhs"), sub("rhs")]
        raise Unsupported

    try:
        if observed and not at_sample:
            # The goal's Hyp is ∧ over these clauses in this order. Do not
            # consult facts from Flat or from an unadmitted sibling.
            for i, owner in enumerate(hypotheses):
                path = [2] * i + ([1] if i + 1 < len(hypotheses) else [])
                given[owner] = path
                r = gen.clauses[owner]
                facts(r["expr"], r["scope"], path)
            resolve_windows()
            order.clear()
        if guard is not None:
            tree = visit(guard["expr"], gen.clauses[key]["scope"], {})
        else:
            tree = ["given", given[key]] if key in given else expand(key, [])
        check_size(tree)
        plan = dict(tree=tree, unfold=list(reversed(order)), observed=observed)
        if pick:
            if witness:
                plan["witness"] = witness
        elif at_sample:
            bad = violation(tree)
            if not observed or not bad:
                return None
            plan["origin"] = witness_origin(gen, key, tree, bad[1], point=point)
            plan["at_sample"] = True
        elif guard is None and not observed:
            if bad := violation(tree):
                plan["origin"] = witness_origin(gen, key, tree, bad[1])
        return plan
    except (Unsupported, ZeroDivisionError, RecursionError):
        return None


def refutation_at_sample(gen, key, plan, trusted):
    """A finite point can only supply a counterexample."""
    # A direct alias has a local proof by projecting the cited output.
    # That proof is useless if the output itself is refuted. In this case
    # try the actual observation before falling back to the projection.
    if plan is not None and plan["tree"][0] != "given":
        try:
            certificate(plan["tree"])
            return plan
        except (Unsupported, ZeroDivisionError, RecursionError):
            pass
    return proposal(gen, key, point=gen.sample) or vary_reading(gen, key, trusted) or plan


def input_trials(gen, owner, point):
    """Evaluate a trusted input, trying the upper and lower existential witnesses."""
    outer = gen.clauses[owner]["expr"]["op"]
    for pick in (("hi", "lo") if outer == "exists" else ("plain",)):
        trial = proposal(gen, owner, point=point, pick=pick)
        if trial:
            yield trial


def endpoints(tree):
    """Suggest boundaries of a direct comparison with a single signed probe."""
    todo = [tree]
    while todo:
        op, *args = todo.pop()
        if op == "and":
            todo.extend(args)
        elif op in COMPARE:
            for value, bound in (args, reversed(args)):
                if isinstance(bound, str):
                    if value == ["probe"]:
                        yield Fraction(bound)
                    elif value == ["neg", ["probe"]]:
                        yield -Fraction(bound)


def flat_at(gen, trusted, obs, point):
    """Recheck every affected input. Unchanged projections are reused by
    definitional equality against the full Flat at the proposed observation.
    """
    proofs = []
    for owner in trusted:
        if obs not in gen.inlined_obs(owner):
            proofs.append(None)
            continue
        for trial in input_trials(gen, owner, point):
            try:
                if certificate(trial["tree"]) != "by decide +kernel":
                    continue
            except (Unsupported, ZeroDivisionError, RecursionError):
                continue
            proof = dict(clause=gen.clauses[owner]["id"], unfold=trial["unfold"])
            if "witness" in trial:
                proof["witness"] = trial["witness"]
            proofs.append(proof)
            break
        else:
            return None
    return proofs


def reading_key(reading):
    if reading["unit"] == "Voltage":
        return ("v", reading["net"])
    if reading["unit"] == "Current":
        return ("i", reading["ref"], reading["pin"])
    raise Unsupported


def validate_variation(key, plan, trusted):
    """The public witness must describe exactly the new Flat proof inputs."""
    origin = plan.get("origin", {})
    if "variation" not in origin and "flat_inputs" not in plan:
        return
    change = origin.get("variation", {})
    proofs = plan.get("flat_inputs", [])
    message = f"{key}: inconsistent observation change"
    if not (plan.get("at_sample") and plan.get("observed") and change
            and len(proofs) == len(trusted) and any(proofs)):
        raise SystemExit(message)
    affected, witnesses = [], {}
    for name, p in zip(trusted, proofs, strict=True):
        if p is None:
            continue
        if p.get("clause") != name or not p.get("unfold") or ".".join(p["unfold"][0]) != name:
            raise SystemExit(message)
        affected.append(name)
        if "witness" in p:
            witnesses[name] = p["witness"]
    changed = [r for r in origin["readings"] if list(reading_key(r)) == change.get("field")]
    if (len(changed) != 1 or Fraction(changed[0]["value"]) == Fraction(change["original"])
            or change.get("proposed_by") not in affected or change.get("rechecked") != affected
            or change.get("witnesses") != witnesses):
        raise SystemExit(message)


def vary_reading(gen, key, trusted):
    """Find a second point when the board's consistency sample satisfies
    the goal. Absence of a feasible endpoint gives no verdict.
    """
    observations = gen.inlined_obs(key)
    if len(observations) > 8 or len(trusted) > 64:
        return None
    seen = set()
    for obs in sorted(observations):
        original = Fraction(gen.sample[obs])
        for owner in trusted:
            if obs not in gen.inlined_obs(owner):
                continue
            for trial in input_trials(gen, owner, {**gen.sample, obs: None}):
                for value in endpoints(trial["tree"]):
                    if value == original or (obs, value) in seen:
                        continue
                    if len(seen) == 32:
                        return None
                    seen.add((obs, value))
                    point = {**gen.sample, obs: value}
                    plan = proposal(gen, key, point=point)
                    if not plan:
                        continue
                    origin = plan["origin"]
                    if not any(reading_key(r) == obs for r in origin["readings"]):
                        continue
                    proofs = flat_at(gen, trusted, obs, point)
                    if not proofs:
                        continue
                    plan["flat_inputs"] = proofs
                    origin["variation"] = dict(
                        field=list(obs), original=str(original), proposed_by=gen.clauses[owner]["id"],
                        rechecked=[p["clause"] for p in proofs if p],
                        witnesses={p["clause"]: p["witness"] for p in proofs if p and "witness" in p})
                    return plan
    return None


def rat(s):
    return f"({Fraction(s)} : Rat)"


def enclosure(term, ends):
    """Return lower/upper bounds and a term proving both on the whole interval."""
    # Leave coefficients as holes. Lean infers the original expressions
    # from the goal, so no folded number from Python enters a positive proof.
    if isinstance(term, str):
        return Fraction(term), Fraction(term), "(point _)"
    op, *args = term
    if op == "range":
        lo, hi, path = args
        h = projection(path)
        return Fraction(lo), Fraction(hi), f"(Within.mk {h}.1 {h}.2)"
    if op == "transfer":
        left, right, path = args
        lo, _, p = enclosure(left, ends)
        _, hi, q = enclosure(right, ends)
        h = projection(path)
        return lo, hi, f"(transfer {p} {q} {h}.1 {h}.2)"
    if op in ("upper", "exists_upper"):
        raise Unsupported
    if op == "witness":
        return Fraction(args[0]), Fraction(args[1]), "(Within.mk wl wh)"
    if op == "var":
        i, = args
        if type(i) is not int or not 0 <= i < len(ends):
            raise Unsupported
        return *ends[i], f"(Within.mk hlo{i} hhi{i})"
    if op == "cancel":
        return Fraction(0), Fraction(0), "(cancel _)"
    if op == "neg":
        lo, hi, p = enclosure(args[0], ends)
        return -hi, -lo, f"(neg {p})"
    a, b = args
    lo, hi, p = enclosure(a, ends)
    low, high, q = enclosure(b, ends)
    if op == "add":
        return lo + low, hi + high, f"(add {p} {q})"
    if op == "sub":
        return lo - high, hi - low, f"(sub {p} {q})"
    if op == "mul" and isinstance(a, str):
        bounds = lo * low, lo * high
        proof = f"(leftScale _ {q})"
    elif op == "mul" and isinstance(b, str):
        bounds = lo * low, hi * low
        proof = f"(scale {p} _)"
    elif op == "div" and isinstance(b, str) and low:
        bounds = lo / low, hi / low
        proof = f"(divide {p} _ (by decide +kernel))"
    elif op == "mul":
        bounds = lo * low, lo * high, hi * low, hi * high
        proof = f"(mul {p} {q})"
    elif op == "div" and (0 < low or high < 0):
        bounds = lo / low, lo / high, hi / low, hi / high
        proof = f"(ratio {p} {q} (by decide +kernel))"
    else:
        raise Unsupported
    return min(bounds), max(bounds), proof


def affine_certificate(op, lhs, rhs, ends):
    """Keep one repeated variable correlated across both sides.

    Python only predicts success. The Affine lemmas reconstruct both
    expressions and the minimum difference from the actual Lean terms.
    """
    variable = None

    def form(term):
        nonlocal variable
        if isinstance(term, str):
            return 0, Fraction(term), "(Affine.literal _)"
        kind, *args = term
        if kind in ("var", "range", "transfer"):
            if variable is not None and term != variable:
                raise Unsupported
            variable = term
            return 1, 0, "(Affine.input _)"
        if kind == "cancel":
            return 0, 0, "(Affine.cancel _)"
        if kind == "neg":
            a, b, p = form(args[0])
            return -a, -b, f"(Affine.neg {p})"
        if kind in ("add", "sub"):
            a, b, p = form(args[0])
            c, d, q = form(args[1])
            return ARITH[kind](a, c), ARITH[kind](b, d), f"(Affine.{kind} {p} {q})"
        if kind == "mul" and isinstance(args[0], str):
            a, b, p = form(args[1])
            k = Fraction(args[0])
            return a * k, b * k, f"(Affine.leftScale _ {p})"
        if kind in ("mul", "div") and isinstance(args[1], str):
            a, b, p = form(args[0])
            k = Fraction(args[1])
            if kind == "mul":
                return a * k, b * k, f"(Affine.scale {p} _)"
            if k:
                return a / k, b / k, f"(Affine.divide {p} _ (by decide +kernel))"
        raise Unsupported

    a, b, p = form(lhs)
    c, d, q = form(rhs)
    if variable is None:
        raise Unsupported
    lo, hi, proof = enclosure(variable, ends)
    delta = [(c - a) * x + (d - b) for x in (lo, hi)]
    if op == "ne":
        # A sign change gives a zero in the interior even if both ends differ.
        ok = min(delta) > 0 or max(delta) < 0
    else:
        ok = all(COMPARE[op](0, value) for value in delta)
    if not ok:
        raise Unsupported
    return f"Affine.{op} {proof} {p} {q} (by decide +kernel)"


def certificate(tree, ends=()):
    """A conservative proof. Overlapping enclosures alone never imply falsity."""
    op, *args = tree
    if op == "given":
        return projection(args[0])
    if op == "refl":
        return "rfl"
    if op == "and":
        children = [certificate(child, ends) for child in args]
        if all(child == "by decide +kernel" for child in children):
            return "by decide +kernel"
        return "⟨" + ", ".join(children) + "⟩"
    if op == "forall":
        lo, hi, body = args
        i = len(ends)
        domain = (*ends, (Fraction(lo), Fraction(hi)))
        return f"fun _ hlo{i} hhi{i} => " + certificate(body, domain)
    if op not in COMPARE:
        raise Unsupported
    a, b = args
    if isinstance(a, str) and isinstance(b, str):
        if COMPARE[op](Fraction(a), Fraction(b)):
            return "by decide +kernel"
        raise Unsupported
    if op in ("ge", "gt"):
        a, b = b, a
        op = "le" if op == "ge" else "lt"
    if op == "le" and isinstance(a, list) and a[0] == "upper" and isinstance(b, str):
        if Fraction(a[1]) <= Fraction(b):
            return f"Rat.le_trans {projection(a[2])} (by decide +kernel)"
        raise Unsupported
    if op == "le" and isinstance(a, list) and a[0] == "exists_upper" and isinstance(b, str):
        _, path, inner, term = a
        _, high, p = enclosure(term, ())
        if high > Fraction(b):
            raise Unsupported
        given = projection(inner, witness=True)
        step = f"Rat.le_trans {given} (le {p} (point _) (by decide +kernel))"
        return f"forWitness {projection(path)} (fun _ wl wh body => {step})"
    if op == "eq":
        return affine_certificate(op, a, b, ends)
    l1, u1, p = enclosure(a, ends)
    l2, u2, q = enclosure(b, ends)
    separated = u1 < l2 or u2 < l1
    if not (separated if op == "ne" else COMPARE[op](u1, l2)):
        return affine_certificate(op, a, b, ends)
    return f"{op} {p} {q} (by decide +kernel)"


def violation(tree):
    """Only an actual specialization can refute a universal, never an enclosure."""
    budget = 4096
    has_interior = False

    def check(term, hyp, ends, path):
        nonlocal budget, has_interior
        if not budget:
            return None
        budget -= 1
        op, *args = term
        if op == "and":
            return check(args[0], hyp + ".1", ends, path + [1]) or check(args[1], hyp + ".2", ends, path + [2])
        if op == "forall":
            lo, hi = map(Fraction, args[:2])
            if lo > hi:
                raise Unsupported
            has_interior |= lo < hi
            samples = []
            if interior and lo < hi:
                if lo < 0 < hi:
                    samples.append(Fraction(0))
                samples.append((lo + hi) / 2)
            for end in dict.fromkeys([*samples, lo, hi]):
                if not budget:
                    break
                applied = f"({hyp} {rat(end)} (by decide +kernel) (by decide +kernel))"
                bad = check(args[2], applied, ends + [(end, end)], path)
                if bad:
                    return bad
            return None
        if op not in COMPARE:
            raise Unsupported
        left, right = (enclosure(a, ends)[0] for a in args)
        if not COMPARE[op](left, right):
            detail = dict(conjunct=path, lhs=str(left), op=op, rhs=str(right))
            detail["samples" if interior else "endpoints"] = [str(x) for x, _ in ends]
            return hyp, detail
        return None

    # Keep the original endpoint search first. Additional samples share its
    # budget. Exhaustion cannot itself produce either verdict.
    for interior in (False, True):
        bad = check(tree, "bad", [], [])
        if bad or not has_interior:
            return bad
    return None


def witness_values(detail):
    return detail["endpoints"] if "endpoints" in detail else detail["samples"]


def witness_origin(gen, key, tree, detail, *, point=None):
    """Follow the selected comparison back through alias and quantity calls.

    Source information is diagnostic. Lean separately checks the chosen values,
    the actual operands, the comparison and the physical lookup equalities.
    """
    clause = gen.clauses[key]
    e = clause["expr"]
    path, bindings = [clause["id"]], []
    choices = iter(detail["conjunct"])
    while True:
        op = e["op"]
        if op == "ref" and e["target"]["kind"] == "clause":
            t = e["target"]
            clause = gen.clauses[gen.clause_scope(clause["scope"], t), t["name"]]
            path.append(clause["id"])
            e = clause["expr"]
        elif op == "forall":
            bindings.append(dict(clause=clause["id"], name=e["var"], unit=e.get("var_unit", "Number"),
                                 lo=tree[1], hi=tree[2], value=witness_values(detail)[len(bindings)]))
            e, tree = e["body"], tree[3]
        elif op == "and":
            which = next(choices)
            e, tree = e["lhs" if which == 1 else "rhs"], tree[which]
        elif op == "in":
            which = next(choices)
            left, right = (e["lo"], e["value"]) if which == 1 else (e["value"], e["hi"])
            tree = tree[which]
            break
        elif op in COMPARE:
            left, right = e["lhs"], e["rhs"]
            break
        else:
            raise Unsupported
    if tree[0] != detail["op"] or len(bindings) != len(witness_values(detail)) or next(choices, None):
        raise Unsupported
    # Resolve only the offending comparison, excluding unrelated conjuncts.
    acc = dict(obs=set(), cites=set(), terms=set(), specs=set())
    env = {b["name"]: "_" for b in bindings}
    for operand in (left, right):
        gen.tr(operand, clause["scope"], env, acc)
    quantities = set(acc["cites"])
    for key in acc["cites"]:
        quantities.update(gen.clauses[key]["uses"])
    for k in quantities:
        r = gen.clauses[k]
        for field in ("terms", "specs", "obs"):
            acc[field].update(r[field])
        for field in ("voltage_pins", "current_pins"):
            acc.setdefault(field, {}).update(r[field])
    origin = dict(clauses=path, span=clause["span"], unit=left.get("unit", "Number"), bindings=bindings,
                  quantities=sorted(gen.clauses[k]["id"] for k in quantities),
                  resistances=sorted(acc["terms"]), specs=sorted(acc["specs"]))
    if point is not None:
        readings = []
        for obs in sorted(acc["obs"]):
            value = str(Fraction(point[obs]))
            if obs[0] == "v":
                pins = sorted(p for p, net in acc.get("voltage_pins", {}).items() if net == obs[1])
                readings.append(dict(unit="Voltage", net=obs[1], pins=pins, value=value))
            else:
                _, ref, pin = obs
                net = acc["current_pins"][ref + "." + pin]
                readings.append(dict(unit="Current", ref=ref, pin=pin, net=net, value=value))
        if not readings:
            raise Unsupported
        origin["readings"] = readings
    return origin


def observation_term(field, point):
    tag, *names = field
    if (tag, len(names)) not in {("v", 1), ("i", 2)}:
        raise Unsupported
    return f"{point}.{tag} " + " ".join(map(lean_str, names))


def sample_equations(plan, point="sample"):
    terms = []
    for r in plan["origin"]["readings"]:
        expr = observation_term(reading_key(r), point)
        terms.append(f"{expr} = {rat(r['value'])}")
    if change := plan["origin"].get("variation"):
        expr = observation_term(change["field"], "sample")
        terms.append(f"{expr} = {rat(change['original'])}")
    if not terms:
        raise Unsupported
    return " ∧ ".join(terms)


def varied_sample(plan, name, ns, quote):
    """Build the updated Obs and an explicit proof of its entire Flat."""
    field = tuple(plan["origin"]["variation"]["field"])
    reading, = [r for r in plan["origin"]["readings"] if reading_key(r) == field]
    tag, *keys = field
    params = ["n"] if tag == "v" else ["r", "p"]
    test = " && ".join(f"{x} == {lean_str(y)}" for x, y in zip(params, keys, strict=True))
    value = rat(reading["value"])
    args = " ".join(params)
    definition = [f"open {ns} in", f"def {name} : CohdlVerify.Obs :=",
                  f"  {{ sample with {tag} := fun {args} => if {test} then {value} else sample.{tag} {args} }}"]
    proofs = []
    inputs = plan["flat_inputs"]
    for i, p in enumerate(inputs):
        if p is None:
            path = ".2" * i + (".1" if i + 1 < len(inputs) else "")
            proofs.append(f"{ns}.flat_sample{path}")
            continue
        names = " ".join(f"{quote(sc)}.{quote(nm)}" for sc, nm in p["unfold"])
        step = "decide +kernel"
        if w := p.get("witness"):
            step = f"exact ⟨{rat(w['value'])}, by decide +kernel, by decide +kernel, by decide +kernel⟩"
        proofs.append(f"(by unfold {names}; {step})")
    flat = proofs[0] if len(proofs) == 1 else "⟨" + ", ".join(proofs) + "⟩"
    return definition, flat


def automatic_check(c, ns, base, quote, *, consistent, operating, flat_sample=False):
    if c["obligation"] == "defined":
        stem = c["check"] + "_domain"
        guards = [stem] if c.get("domain") else []
        guards.extend(f"{stem}_{i}" for i in range(len(c.get("scoped_domains", []))))
        guard = "True.intro" if not guards else guards[0] if len(guards) == 1 else "⟨" + ", ".join(guards) + "⟩"
        return [f"theorem auto.{c['check']}_defined : {ns}.{base}.Defined := {guard}"]
    plan = c.get("auto")
    if not plan or c["obligation"] != "proof":
        return []
    try:
        # Violating a local enclosure need not be feasible. A reading
        # needs a proof of Flat at the very same point.
        sampled = plan.get("at_sample", False)
        bad = violation(plan["tree"]) if sampled or not plan.get("observed") else None
        if sampled and not (bad and flat_sample and plan.get("observed")):
            return []
        if bad and not (consistent and c["refutable"]):
            return []
        proof = None if bad else certificate(plan["tree"])
    except Unsupported:
        return []
    names = " ".join(f"{quote(sc)}.{quote(nm)}" for sc, nm in plan["unfold"])
    verdict = "refuted" if bad else "proved"
    header = [f"open {ns} ContractBounds in",
              f"theorem auto.{c['check']}_{verdict} : {ns}.{base}.{verdict.title()} := by"]
    if proof:
        tactic = "decide +kernel" if proof == "by decide +kernel" else f"exact {proof}"
        intro = "  intro _ h" if plan.get("observed") else "  intro _ _"
        unfold = [f"  unfold {names}"] if names else []
        return header + [intro, *unfold, f"  {tactic}"]
    flat = "h.1" if operating else "h"
    # Make the rational comparison printed for repair part of the proof.
    # Both reported sides must reduce to the specialization of the source.
    expr, detail = bad
    operands = f"{rat(detail['lhs'])} {rat(detail['rhs'])}"
    contradiction = f"  exact fun bad => refute {expr} {operands} " + " ".join(["(by decide +kernel)"] * 3)
    if sampled:
        point = f"auto.{c['check']}_at_sample"
        extra, obs, admitted, flat = [], "sample", f"{ns}.sample", f"{ns}.flat_sample"
        if "flat_inputs" in plan:
            obs = admitted = f"auto.{c['check']}_observation"
            extra, flat = varied_sample(plan, obs, ns, quote)
        return [*extra, header[0], f"theorem {point} :",
                f"    ({sample_equations(plan, obs)}) ∧ Flat {obs} ∧ ¬ {ns}.{base} {obs} := by",
                f"  refine ⟨by decide +kernel, {flat}, ?_⟩",
                f"  unfold {names}", contradiction, *header,
                f"  exact ⟨{admitted}, {point}.2⟩"]
    return header + [f"  obtain ⟨o, h⟩ := {ns}.consistent",
                     f"  refine ⟨o, {flat}, ?_⟩", f"  unfold {names}",
                     contradiction]
