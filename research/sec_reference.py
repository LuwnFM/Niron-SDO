"""SEC executable reference model; not a Genesis or production compiler dependency.

Fixed-width modular integers, finite event schedule, immutable value classes.
The production port must replace Python containers with statically bounded topos.
"""
from dataclasses import dataclass
from itertools import product
from math import prod


def affine(c, terms, mask):
    return ("affine", c & mask, tuple(sorted((k, v & mask)
            for k, v in terms.items() if v & mask)))


def normalized(expr, bits):
    if not 1 <= bits <= 64:
        raise ValueError("unsupported bit width")
    mask = (1 << bits) - 1
    if not isinstance(expr, tuple) or not expr:
        raise ValueError("invalid expression")
    op = expr[0]
    if op == "const" and len(expr) == 2 and type(expr[1]) is int:
        return affine(expr[1], {}, mask)
    if (op == "var" and len(expr) == 3 and isinstance(expr[1], str)
            and type(expr[2]) is int and expr[2] >= 0):
        return affine(0, {(expr[1], expr[2]): 1}, mask)
    if op not in ("add", "mul", "shl", "xor", "and", "or") or len(expr) != 3:
        raise ValueError("unsupported expression")
    a = normalized(expr[1], bits)
    b = normalized(expr[2], bits)

    def is_const(x):
        return x[0] == "affine" and not x[2]

    def scale(x, n):
        if x[0] == "affine":
            return affine(x[1] * n, {k: v * n for k, v in x[2]}, mask)
        if n == 0:
            return affine(0, {}, mask)
        if n == 1:
            return x
        return ("mul", *sorted((x, affine(n, {}, mask)), key=repr))

    if op == "shl":
        # Shift count must be a syntactic literal and in range, not wrapped.
        if (expr[2][0] != "const" or type(expr[2][1]) is not int
                or not 0 <= expr[2][1] < bits):
            raise ValueError("invalid shift count")
        return scale(a, 1 << expr[2][1])
    if is_const(a) and is_const(b):
        x, y = a[1], b[1]
        val = {"add": x + y, "mul": x * y, "xor": x ^ y,
               "and": x & y, "or": x | y}[op]
        return affine(val, {}, mask)
    if op == "add" and a[0] == b[0] == "affine":
        terms = dict(a[2])
        for k, v in b[2]:
            terms[k] = terms.get(k, 0) + v
        return affine(a[1] + b[1], terms, mask)
    if op == "mul":
        if is_const(a):
            return scale(b, a[1])
        if is_const(b):
            return scale(a, b[1])
    if a == b:
        if op == "xor":
            return affine(0, {}, mask)
        if op in ("and", "or"):
            return a
    return (op, *sorted((a, b), key=repr))


def variables(expr):
    if expr[0] == "var":
        return {(expr[1], expr[2])}
    if expr[0] == "const":
        return set()
    return variables(expr[1]) | variables(expr[2])


def evaluate(expr, bits, env):
    mask = (1 << bits) - 1
    op = expr[0]
    if op == "const":
        return expr[1] & mask
    if op == "var":
        value = env[(expr[1], expr[2])]
        if type(value) is not int or not 0 <= value <= mask:
            raise ValueError("input outside bit width")
        return value
    x = evaluate(expr[1], bits, env)
    y = evaluate(expr[2], bits, env)
    if op == "shl":
        return (x << expr[2][1]) & mask
    return {"add": x + y, "mul": x * y, "xor": x ^ y,
            "and": x & y, "or": x | y}[op] & mask


@dataclass(frozen=True)
class Node:
    name: str
    expr: tuple
    bits: int
    start: int
    end: int
    requires: frozenset = frozenset()
    pure: bool = True
    immutable: bool = True
    gradient: bool = False
    cost: int = 1

    @property
    def eligible(self):
        return self.pure and self.immutable and not self.gradient

    @property
    def size(self):
        return (self.bits + 7) // 8


def proof_key(node):
    return (node.bits, normalized(node.expr, node.bits))


def is_constant(key):
    return key[1][0] == "affine" and not key[1][2]


def peak(nodes, aliases):
    """Conservative sum of simultaneously live materialized bytes, inclusive events."""
    groups = {}
    for n in nodes:
        groups.setdefault(aliases[n.name], []).append(n)
    deltas = {}
    for members in groups.values():
        start = min(n.start for n in members)
        end = max(n.end for n in members)
        size = members[0].size
        deltas[start] = deltas.get(start, 0) + size
        deltas[end + 1] = deltas.get(end + 1, 0) - size
    live = result = 0
    for event in sorted(deltas):
        live += deltas[event]
        result = max(result, live)
    return result


def plan(nodes, budget, hypotheses=()):
    """Greedy safe sharing within an existing linear extension of the event DAG.

    Equal prerequisite sets are a conservative proxy for equal causal gates.
    Original logical event gates remain intact; no effect nodes are removed.
    Budget here covers materialized result bytes only, not a full executable.
    """
    nodes = tuple(nodes)
    if type(budget) is not int or budget < 0:
        raise ValueError("invalid budget")
    by_name = {}
    keys = {}
    for n in nodes:
        if (n.name in by_name or not 0 <= n.start <= n.end or n.cost < 0):
            raise ValueError("invalid schedule or duplicate node")
        by_name[n.name] = n
        keys[n.name] = proof_key(n)
    aliases = {n.name: n.name for n in nodes}
    markers = {n.name: "R0" if n.eligible and is_constant(keys[n.name])
               else "unclassified" for n in nodes}
    initial = peak(nodes, aliases)
    current = initial
    candidates = {}
    # Same event: cheapest representative first. No moving a future value earlier.
    for n in sorted(nodes, key=lambda x: (x.start, x.cost, x.name)):
        if not n.eligible:
            continue
        key = (keys[n.name], n.requires)
        reps = candidates.setdefault(key, [])
        for rep in reps:
            trial = dict(aliases)
            trial[n.name] = rep.name
            trial_peak = peak(nodes, trial)
            # Do not accept a peak increase beyond budget. Require a modeled benefit.
            saved = 0 if is_constant(keys[n.name]) else n.cost
            if (trial_peak <= max(current, budget)
                    and (saved > 0 or trial_peak < current)):
                aliases, current = trial, trial_peak
                if markers[n.name] != "R0":
                    markers[n.name] = markers[rep.name] = "R1"
                break
        else:
            reps.append(n)
    if current > budget:
        raise ValueError("no feasible plan found by conservative planner")
    guesses = []
    for a, b in hypotheses:
        if a not in by_name or b not in by_name:
            raise ValueError("unknown hypothesis node")
        guesses.append((a, b, "R3"))  # no authority to alter aliases
    before = sum(n.cost for n in nodes)
    after = sum(n.cost for n in nodes if aliases[n.name] == n.name
                and markers[n.name] != "R0")
    return {"aliases": aliases, "markers": markers, "hypotheses": tuple(guesses),
            "gates": {n.name: n.requires for n in nodes},
            "before_work": before, "after_work": after,
            "before_peak": initial, "after_peak": current}


def freeze_guard(guard, limit):
    """Snapshot bounded concrete domains; reject ambiguous values before dedup."""
    if type(limit) is not int or limit < 1 or type(guard) is not dict:
        return None
    if not guard or len(guard) > limit:
        return None
    frozen = {}
    for key, values in guard.items():
        if type(values) not in (tuple, list, set, frozenset):
            return None
        if not values or len(values) > limit:
            return None
        snapshot = tuple(values)
        if not snapshot or len(snapshot) > limit or any(type(v) is not int for v in snapshot):
            return None
        frozen[key] = tuple(sorted(set(snapshot)))
    return frozen


def conditional_proof(a, b, guard, limit=4096):
    """R2 only when a finite exhaustive proof succeeds; otherwise no rewrite.

    guard maps immutable (name, epoch) keys to allowed unsigned values.
    The reference deliberately excludes gradient/effect/linear resource cases.
    """
    ka, kb = proof_key(a), proof_key(b)
    if (a.bits != b.bits or not a.eligible or not b.eligible
            or a.requires != b.requires or a.start != b.start):
        return "R3"
    keys = sorted(variables(a.expr) | variables(b.expr))
    guard = freeze_guard(guard, limit)
    if not guard or not set(guard) <= set(keys):
        return "R3"
    mask = (1 << a.bits) - 1
    domains = []
    for k in keys:
        if k in guard:
            vals = tuple(sorted(set(guard[k])))
            if not vals or any(type(v) is not int or not 0 <= v <= mask for v in vals):
                return "R3"
            domains.append(vals)
        else:
            domains.append(range(mask + 1))
    # Do not call len(range(2**64)): it overflows on standard Python.
    cardinalities = [len(d) if not isinstance(d, range) else d.stop for d in domains]
    if prod(cardinalities) > limit:
        return "R3"
    for vals in product(*domains):
        env = dict(zip(keys, vals))
        if evaluate(a.expr, a.bits, env) != evaluate(b.expr, b.bits, env):
            return "R3"
    return "R2"


def guarded_evaluate(a, b, guard, env):
    """Reference guarded dispatch: proof first, check guard, otherwise compute both."""
    guard = freeze_guard(guard, 4096)
    marker = conditional_proof(a, b, guard)
    if marker == "R2" and all(env[k] in values for k, values in guard.items()):
        # Validate all inputs even if one candidate will be removed.
        for k in variables(a.expr) | variables(b.expr):
            if type(env[k]) is not int or not 0 <= env[k] < (1 << a.bits):
                raise ValueError("input outside bit width")
        chosen = a if a.cost <= b.cost else b
        value = evaluate(chosen.expr, chosen.bits, env)
        return (value, value, 1)
    return (evaluate(a.expr, a.bits, env), evaluate(b.expr, b.bits, env), 2)
