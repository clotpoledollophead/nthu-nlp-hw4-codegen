"""V64 convention tie-break, part 1: which vote groups differ only by an output convention.
diff(a, b) compares two candidates' outputs call by call and returns the set of convention dimensions they differ on,
or None if they differ in any other way (a logic difference):
  num     : same number as int vs float (3 vs 3.0)
  boolint : True/False vs 1/0
  sent    : two different "nothing" values (None, -1, False, "", [])
  strlist : a string vs the list of its characters
Usage: python conv64.py scan POOL.json [RATIO]   (pool dump from vote47 --dump)"""
# Generative AI usage: written with help from Claude (Anthropic).
import json, sys

SENT = (None, -1, False, "", [])


def is_sent(v):
    return any(type(v) is type(s) and v == s for s in SENT if s is not None) or v is None


def diff(a, b, dims=None):
    dims = set() if dims is None else dims
    if type(a) is type(b) and not isinstance(a, (list, dict)):
        return dims if a == b else (dims | {"sent"} if is_sent(a) and is_sent(b) else None)
    if isinstance(a, bool) != isinstance(b, bool) and all(isinstance(x, (int, bool)) for x in (a, b)):
        return dims | {"boolint"} if int(a) == int(b) else (dims | {"sent"} if is_sent(a) and is_sent(b) else None)
    if all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in (a, b)):
        return dims | {"num"} if a == b else None
    if is_sent(a) and is_sent(b):
        return dims | {"sent"}
    if isinstance(a, str) and isinstance(b, list) or isinstance(b, str) and isinstance(a, list):
        s, l = (a, b) if isinstance(a, str) else (b, a)
        return dims | {"strlist"} if list(s) == l else None
    if isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            return None
        for x, y in zip(a, b):
            dims = diff(x, y, dims)
            if dims is None:
                return None
        return dims
    if isinstance(a, dict) and isinstance(b, dict):
        if a.keys() != b.keys():
            return None
        return diff([a[k] for k in sorted(a)], [b[k] for k in sorted(b)], dims)
    return None


if __name__ == "__main__" and sys.argv[1] == "scan":
    pool = json.load(open(sys.argv[2])); ratio = float(sys.argv[3]) if len(sys.argv) > 3 else 0.2
    n = 0
    for tid, grp in pool.items():
        grp = [x for x in grp if not all(v is None for v in json.loads(x[0]))]
        if len(grp) < 2 or grp[1][1] < ratio * grp[0][1]:
            continue
        for x in grp[1:]:
            if x[1] < ratio * grp[0][1]:
                break
            d = diff(json.loads(grp[0][0]), json.loads(x[0]))
            if d:
                n += 1
                print(f"{tid} {sorted(d)} win {grp[0][1]:.0f} vs {x[1]:.0f}\n  W {grp[0][0][:150]}\n  R {x[0][:150]}")
    print(f"{n} convention-only runner-up groups")


# Part 2: preferences the 134 train/dev reference programs support (12-22 count):
#  - every reference for an average, median or element-wise division returns a float even when the value is whole
#    (MBPP/615, 618, 622); no such reference returns an int;
#  - every "check ..." reference (17) returns True/False, none returns 1/0.
# No reference returns -1, and none settles string vs character list, so "sent" and "strlist" get no preference.
import re as _re
FLOAT_CUE = _re.compile(r"\b(average|mean|median|divide|division)\b", _re.I)
BOOL_CUE = _re.compile(r"\bcheck\b", _re.I)


def _has(v, pred):
    return pred(v) or (isinstance(v, list) and any(_has(x, pred) for x in v)) or \
        (isinstance(v, dict) and any(_has(x, pred) for x in v.values()))


def prefer(desc, win, alt):
    """True if outputs alt should replace win: they differ only by a convention and the references favour alt's."""
    d = diff(win, alt)
    if not d:
        return False
    isf = lambda o: _has(o, lambda x: type(x) is float)
    isb = lambda o: _has(o, lambda x: type(x) is bool)
    if d == {"num"} and FLOAT_CUE.search(desc):
        return isf(alt) and not isf(win)
    if d == {"boolint"} and BOOL_CUE.search(desc):
        return isb(alt) and not isb(win)
    return False
