"""E381 (a): the mean of the answers to several questions about the same pair of results as one judge ("criteria decomposition" of LLM-as-a-Verifier, arXiv 2607.05391): J (follow the description), EP (after similar solved tasks), JI (look at the inputs first), later ER and ES (which function did the author write).
Writes the mean to the field "crit" of comp_MODE{OUT}.json; choose369.py uses it in place of J with JFIELD=crit. Usage: crit381.py BASE OUT FIELD [FIELD ...]  (fields: prec look au_room au_code). Written with Claude."""
import json, os, sys
BASE, OUT, *FIELDS = sys.argv[1:]; C = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../v89nb/cache/")
for m in ("short2", "orig", "test"):
    comp = json.load(open(f"{C}comp_{m}{BASE}.json")); n = 0
    for c in comp.values():
        v = [c["with"] if c.get("with") is not None else c.get("without"), *(c.get(f) for f in FIELDS)]
        if all(x is not None for x in v): c["crit"] = sum(v) / len(v); n += 1
    f = f"{C}comp_{m}{OUT}.json"; json.dump(comp, open(f + ".new", "w")); os.replace(f + ".new", f); open(f"{C}duels_{m}{OUT}.json", "w").write("{}"); print(m, len(comp), "comparisons,", n, "with the mean of", 1 + len(FIELDS), "questions")
