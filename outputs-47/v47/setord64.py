"""V64 idea 2: set order. The assignment's harness (ANSWER_RUNNER.normalize, in the template notebook) turns a returned
set into a list sorted by each element's JSON text ("[10, 11]" before "[8, 9]"). So when the reference returns a set,
the expected output is in that order; a candidate that returns sorted(...) or a list in another order gives the same
elements in a different order, and lands in another vote group.
set_like(o)   : every call's output is a list without duplicates, already in JSON-text order (what a set would give)
same_elems(a,b): the two candidates' outputs hold the same elements per call, in some order
Usage: python setord64.py scan POOL.json   (vote47 --dump)"""
# Generative AI usage: written with help from Claude (Anthropic).
import json, re, sys

js = lambda v: json.dumps(v, sort_keys=True)


def set_like(o):
    ok = False
    for v in o:
        if not isinstance(v, list):
            return False
        t = [js(x) for x in v]
        if len(set(t)) != len(t) or t != sorted(t):
            return False
        ok = ok or len(v) > 1
    return ok  # at least one call with 2+ elements, so the order says something


def same_elems(a, b):
    return len(a) == len(b) and all(isinstance(x, list) and isinstance(y, list) and
                                    sorted(map(js, x)) == sorted(map(js, y)) for x, y in zip(a, b))


SET_CUE = re.compile(r"\b(set|sets|distinct|unique)\b", re.I)

if __name__ == "__main__" and sys.argv[1] == "scan":
    T = {json.loads(l)["task_id"]: json.loads(l) for l in open("/home/S115065538/nthu-nlp-hw4-codegen/data/test.jsonl")}
    pool = json.load(open(sys.argv[2]))
    for tid, grp in pool.items():
        if len(grp) < 2:
            continue
        w = json.loads(grp[0][0])
        for x in grp[1:]:
            o = json.loads(x[0])
            if same_elems(w, o) and set_like(o) != set_like(w):
                d = T[tid]["prompt"].split("\n\nImplement")[0] if tid in T else "(dev)"
                print(f"{tid} win {grp[0][1]:.0f} set_like={set_like(w)} | alt {x[1]:.0f} set_like={set_like(o)} | "
                      f"cue={bool(SET_CUE.search(d))}\n  {d}\n  W {grp[0][0][:140]}\n  A {x[0][:140]}")
