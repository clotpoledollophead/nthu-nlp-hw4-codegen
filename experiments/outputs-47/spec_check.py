"""E185: general description-phrase -> output-shape checks (no per-task answers).

violations(desc, inputs, outs) returns the names of the rules a candidate's outputs break. Each rule fires on a
phrase in the task description and checks only the form of the outputs (type, duplicates, order, allowed
literals), never a specific value. Used by sub142.py SPEC=1 to veto candidates when another candidate passes.
"""
import ast
import re


def _flat(v):
    return isinstance(v, (list, tuple)) and all(not isinstance(x, (list, tuple, dict)) for x in v)


def _args(inputs):
    out = []
    for s in inputs:
        try: out.append(ast.literal_eval(s))
        except Exception: out.append(None)
    return out


def _digits(x):
    if isinstance(x, (list, tuple)): return sum(_digits(y) for y in x)
    return len(str(abs(x))) if isinstance(x, int) else None


RULES = []


def rule(pat, flags=re.I):
    rx = re.compile(pat, flags)
    def deco(f):
        RULES.append((f.__name__, rx, f)); return f
    return deco


PLURAL_OK = False  # set by vote47 --rules69; off = the V45-V68 behaviour


@rule(r"python string representation|string representation of")
def string_repr(m, desc, args, outs):
    return all(isinstance(o, str) for o in outs)


@rule(r"\bstring tuples?\b|\btuples? of strings\b|\bas strings\b")
def string_items(m, desc, args, outs):
    if PLURAL_OK and re.search(r"\bstring tuples\b", desc, re.I):  # V69: 'string tuples' may also be a list of them
        flat = lambda v: isinstance(v, (list, tuple)) and all(isinstance(x, str) for x in v)
        return all(flat(o) or (isinstance(o, (list, tuple)) and all(flat(t) for t in o)) for o in outs if o is not None)
    return all(isinstance(o, (list, tuple)) and all(isinstance(x, str) for x in o) for o in outs if o is not None)


@rule(r"\bdistinct\b")
def distinct(m, desc, args, outs):
    # only flat list/tuple outputs; a 'distinct' that refers to something counted inside is left alone
    for o in outs:
        if _flat(o) and len(o) > 1:
            try:
                if len(set(o)) != len(o): return False
            except TypeError: pass
    return True


@rule(r"overlapping (?:positions|elements|entries) once")
def overlap_once(m, desc, args, outs):
    for a, o in zip(args, outs):
        seq = a[0] if isinstance(a, tuple) and a and isinstance(a[0], (list, tuple)) else None
        if seq is not None and _flat(seq) and len(set(seq)) == len(seq) and _flat(o) and len(set(o)) != len(o):
            return False
    return True


@rule(r"\bsort\w*\b[^.]*\bby (?:total |their )?(?:decimal )?(?:digit count|number of digits)")
def by_digit_count(m, desc, args, outs):
    for o in outs:
        if isinstance(o, str):
            try: o = ast.literal_eval(o)
            except Exception: continue
        if isinstance(o, (list, tuple)):
            ks = [_digits(x) for x in o]
            if None not in ks and ks != sorted(ks): return False
    return True


@rule(r"\breturn (?:either )?'([^']*)' or '([^']*)'")
def quoted_pair(m, desc, args, outs):
    ok = {m.group(1), m.group(2)}
    return all(o in ok for o in outs if isinstance(o, str)) and all(isinstance(o, str) for o in outs)


@rule(r"\bin ascending order\b|\bsorted ascending\b")
def ascending(m, desc, args, outs):
    for o in outs:
        if _flat(o):
            try:
                if list(o) != sorted(o): return False
            except TypeError: pass
    return True


def violations(desc, inputs, outs):
    if not outs: return []
    args = _args(inputs); bad = []
    for name, rx, f in RULES:
        m = rx.search(desc)
        if m:
            try:
                if not f(m, desc, args, outs): bad.append(name)
            except Exception: pass
    return bad


def fires(desc):
    return [name for name, rx, f in RULES if rx.search(desc)]
