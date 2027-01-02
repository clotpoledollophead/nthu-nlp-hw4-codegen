"""E308, filter (12-24 23:46, before any answer of the judge on the practice set): the practice set consists of descriptions that somebody rewrote because the short sentence was not enough. Many of its errors are forms that only the exact description mentions: a text
such as 'Found a match!', the list returned as text, pi=3.1415, a rounded result. The test's own 256 short descriptions practically never have them (a "check" task is answered with a text in 1 of 43 short, but 9 of 37 exact descriptions), because such sentences were
rewritten. Decision rules and learned rules for the test's own short descriptions are therefore chosen on the practice tasks without these forms -> kept308_form.json. General text patterns, no task numbers. Usage: filter308.py. Written with Claude."""
import collections, json, re
from pathlib import Path
H = Path(__file__).resolve().parent; J = lambda p: [json.loads(l) for l in open(p, encoding="utf-8-sig") if l.strip()]; T = {r["task_id"]: r["prompt"].split("\n\nImplement")[0] for r in J(H.parent.parent / "data/test.jsonl")}
SHORT = json.load(open(H / "short308.json")); KEPT = json.load(open(H / "kept308.json"))
FORMS = {"a text in quotes": r"(?<![\w'\]])'[-A-Za-z0-9][^'\]\[]+'", "the result as text": r"string representation|decimal string", "a value of pi": r"\bpi\s*=", "a rounded result": r"\bround(ed|ing)?\b"}
def extra(task): return [n for n, p in FORMS.items() if re.search(p, T[task]) and not re.search(p, SHORT[task])]
if __name__ == "__main__":
    E = {t: extra(t) for t in KEPT}; out = [t for t in KEPT if not E[t]]; json.dump(out, open(H / "kept308_form.json", "w")); print(len(KEPT), "practice tasks ->", len(out), "| left out:", dict(collections.Counter(n for v in E.values() for n in v)))
    print("left out:", " ".join(t[5:] for t in KEPT if E[t]))
