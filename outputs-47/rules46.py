"""V46: description sweep - more general phrase -> output-shape checks (on top of spec_check.py and rules45.py).

Same contract: violations(desc, inputs, outs) names the rules a candidate's outputs break; each rule fires on wording
in the description and checks only the form of the outputs (type, length, number of decimals, allowed literals),
never a specific value. Used by vote31.py --rules46 (veto only when another candidate passes).
"""
# Generative AI usage: written with help from Claude (Anthropic).
import ast
import re

RULES = []
WORDNUM = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6}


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


def _num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def _leaves(v):
    if isinstance(v, (list, tuple)):
        for x in v: yield from _leaves(x)
    elif isinstance(v, dict):
        for x in v.values(): yield from _leaves(x)
    else:
        yield v


@rule(r"round(?:ed|ing)? to (\d+|one|two|three|four|five|six) decimal|(\d+) decimal places?")
def rounded(m, desc, args, outs):
    """'rounded to N decimal places' -> every float in the output has at most N decimals."""
    g = next(x for x in m.groups() if x); n = int(g) if g.isdigit() else WORDNUM[g.lower()]
    return all(round(x, n) == x for o in outs for x in _leaves(o) if isinstance(x, float))


@rule(r"(?:\bor|\breturn|\belse|\botherwise)\W+-1\b|-1 (?:if|when|otherwise)")
def minus_one_not_none(m, desc, args, outs):
    """'or -1 if ...' and no mention of None -> outputs are never None / False."""
    if re.search(r"\bNone\b", desc): return True
    return all(o is not None and o is not False for o in outs)


@rule(r"\b(?:or|return|else|otherwise)\W+None\b|\bNone (?:if|when|otherwise)\b")
def none_not_sentinel(m, desc, args, outs):
    """'or None if ...' and no mention of False/empty -> no output is the sentinel False or '' (-1 can be a real
    value, e.g. 'largest negative', so it is not checked)."""
    if re.search(r"\bFalse\b|empty", desc): return True
    return not any(o is False or o == "" for o in outs)


@rule(r"\breturns? (?:a |the |its )?(?:new )?dictionary\b(?! (?:items|keys|values|entries))(?!.*string)")
def returns_dict(m, desc, args, outs):
    """'return a dictionary' (not its string form) -> each output is a dict."""
    return all(isinstance(o, dict) for o in outs)


@rule(r"^(?!.*\bor (?:False|True) if\b).*(?:\b(?:return|returns|returning) (?:True|False) (?:if|when)\b|\bTrue (?:or|/) False\b)")
def returns_bool(m, desc, args, outs):
    """'return True if ...' / 'True or False' -> each output is a bool."""
    return all(isinstance(o, bool) for o in outs)


@rule(r"^(?!.*\b(?:average|mean|ratio|percentage|percent|probability|area|volume|perimeter|float|decimal|sqrt|"
      r"root|distance|division|divide|fraction|rounded)\b).*\b(?:count|number of|how many)\b")
def count_is_int(m, desc, args, outs):
    """'count / number of / how many' (nothing fractional mentioned) -> a scalar numeric output is an int, not 5.0."""
    return all(not isinstance(o, float) for o in outs if _num(o))


@rule(r"\breturn (?:the )?first (n|k|m)\b|\b(?:the )?(?:n|k) (?:smallest|largest)\b")
def first_n_length(m, desc, args, outs):
    """'return the first n ...' / 'n smallest' -> a list output's length equals one of the integer arguments
    (or the input sequence's length, if shorter)."""
    for a, o in zip(args, outs):
        if a is None or not isinstance(o, list): continue
        ints = [x for x in a if isinstance(x, int) and not isinstance(x, bool)]
        seqs = [len(x) for x in a if isinstance(x, (list, tuple))]
        if ints and len(o) not in ints and not any(len(o) == s < max(ints) for s in seqs):
            return False
    return True


@rule(r"\b(?:return|returns|as) (?:a |the )?list of tuples\b")
def list_of_tuples(m, desc, args, outs):
    """'return a list of tuples' -> each output is a list whose items are sequences."""
    return all(isinstance(o, list) and all(isinstance(t, (list, tuple)) for t in o) for o in outs)


@rule(r"return(?:s|ing)? (?:the string )?(['\"])[^'\"]{1,30}\1(?:\s*(?:,|or|and)\s*(?:the string )?(['\"])[^'\"]{1,30}\2)+")
def quoted_literals(m, desc, args, outs):
    """'return "Yes" or "No"' style (two or more quoted strings after return) -> a string output is one of them."""
    lits = set(re.findall(r"['\"]([^'\"]{1,30})['\"]", m.group(0)))
    return all(o in lits for o in outs if isinstance(o, str))


def violations(desc, inputs, outs):
    if not outs:
        return []
    args = _args(inputs); bad = []
    for name, rx, f in RULES:
        m = rx.search(desc)
        if m:
            try:
                if not f(m, desc, args, outs): bad.append(name)
            except Exception:
                pass
    return bad


def fires(desc):
    return [name for name, rx, f in RULES if rx.search(desc)]
