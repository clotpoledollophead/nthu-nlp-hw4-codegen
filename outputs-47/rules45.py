"""V45: more general description-phrase -> output-shape checks for V31 (E197: V31's losses to 53h were output shapes).

Same contract as spec_check.py: violations(desc, inputs, outs) names the rules a candidate's outputs break. Every rule
fires on wording in the task description and checks only the form of the outputs (length, nesting, membership in the
input), never a specific value. Used by vote31.py --rules: a breaking candidate gets weight 0 if another candidate passes.
"""
# Generative AI usage: written with help from Claude (Anthropic).
import ast
import re

RULES = []


def rule(pat, flags=re.I):
    rx = re.compile(pat, flags)
    def deco(f):
        RULES.append((f.__name__, rx, f)); return f
    return deco


def _args(inputs):
    out = []
    for s in inputs:
        try:
            a = ast.literal_eval(s)
            out.append(a if isinstance(a, tuple) else (a,))
        except Exception:
            out.append(None)
    return out


def _seq(x):
    return isinstance(x, (list, tuple))


@rule(r"^(?!.*\b(?:largest|maximum|max|minimum|smallest|longest|shortest|count|number of|no adjacent)\b)"
      r".*(?:\badjacent (?:element|item|value|number)s? (?:concatenation|sums?|products?|differences?)\b"
      r"|\b(?:concatenation|sums?|products?|differences?) of (?:the |each )?adjacent\b)")
def adjacent_pairs(m, desc, args, outs):
    """'adjacent element concatenation / sums / products' of one sequence -> a sequence one shorter than the input."""
    for a, o in zip(args, outs):
        if a is None or len(a) != 1 or not _seq(a[0]) or len(a[0]) < 2:
            continue
        if not _seq(o) or len(o) != len(a[0]) - 1:
            return False
    return True


@rule(r"\[\s*\{\s*(\w+)\s*:\s*\{\s*(\w+)\s*:\s*(\w+)\s*\}\s*\}")
def literal_nested_dicts(m, desc, args, outs):
    """A literal shape like [{id:{name:value}}] -> a list of one-key dicts whose value is a one-key dict.
    V48: the inner dict has one key too, and the keys are values, not the placeholder words themselves (id, name)."""
    m = m or re.search(r"\[\s*\{\s*(\w+)\s*:\s*\{\s*(\w+)\s*:\s*(\w+)\s*\}\s*\}", desc)
    names = {w.lower() for w in m.groups()}
    for o in outs:
        if not isinstance(o, list) or not o:
            return False
        for d in o:
            if not (isinstance(d, dict) and len(d) == 1):
                return False
            (k, v), = d.items()
            if not (isinstance(v, dict) and len(v) == 1) or str(k).lower() in names \
                    or str(next(iter(v))).lower() in names:
                return False
    return True


@rule(r"\((?=[^()]*\.\.\.)[^()]*,[^()]*\)\s*tuples")
def flat_tuple_spec(m, desc, args, outs):
    """A tuple spec with '...' such as (key,distinct_values...,count) -> each returned tuple is flat (no nested lists)."""
    for o in outs:
        if not _seq(o):
            return False
        for t in o:
            if not _seq(t) or any(_seq(x) or isinstance(x, dict) for x in t):
                return False
    return True


@rule(r"^(?!.*\b(?:indices|indexes|positions|index of)\b).*\breturn (?:the |a )?[\w-]*\s*pair\b")
def pair_of_input_values(m, desc, args, outs):
    """'return the ... pair' over a list of numbers (no mention of indices) -> the two returned numbers occur in it."""
    for a, o in zip(args, outs):
        if a is None or not a or not isinstance(a[0], (list, tuple)) or not a[0]:
            continue
        if not all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in a[0]):
            continue
        if not (_seq(o) and len(o) == 2 and all(isinstance(x, (int, float)) for x in o)):
            continue
        if not all(x in a[0] for x in o):
            return False
    return True


def violations(desc, inputs, outs):
    if not outs:
        return []
    args = _args(inputs); bad = []
    for name, rx, f in RULES:
        if rx.search(desc):
            try:
                if not f(None, desc, args, outs): bad.append(name)
            except Exception:
                pass
    return bad


def fires(desc):
    return [name for name, rx, f in RULES if rx.search(desc)]
