"""Follow-up of yesno.py: the typical programs for tasks 871 and 768, every single form, the other two models, and the same count for the precise descriptions (first plain form, chat programs). Written with help from Claude."""
import csv, json, os, re, sys
from collections import Counter
HB = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.environ["TAG"] = "_v101"; sys.argv = ["x"]; sys.path.insert(0, f"{HB}/v89nb"); csv.field_size_limit(10**9)
from score89 import V
KB = lambda v: V.K(json.loads(v) if isinstance(v, str) else v); OB = json.load(open(f"{HB}/v89nb/own89.json")); SB = {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open(f"{HB}/submission-v101.csv"))}
SH = {n: json.load(open(f"{HB}/{f}.json")) for n, f in {**{f"near_{x}": f"e426/shares_{x}" for x in ("header", "page", "middle")}, **{x: f"e430/shares_{x}" for x in ("rand_header", "rand_page", "rand_middle", "quirk", "hundred")}, "chat 7B": "e424/shares_quick_7b", "chat 9B": "e424/shares_quick_q35", "chat 8B": "e424/shares_quick_q3"}.items()}
for t in ("MBPP/871", "MBPP/768"):
    b, i = KB(SB[t]), KB([int(x) for x in SB[t]]); print(t, "| 1/0 vs true/false by form:", " ".join(f"{n} {s.get(f'test|{t}', {}).get(i, 0):.2f}/{s.get(f'test|{t}', {}).get(b, 0):.2f}" for n, s in SH.items()))
def texts(f, t): return [x for l in open(f) if l.strip() and (r := json.loads(l))["id"].split("|")[-1] == t and "test" in r["id"].split("|") for x in r["texts"]]
for t in ("MBPP/871", "MBPP/768"):
    X = texts(f"{HB}/e430/raw_rand_header.jsonl", t); print("=" * 20, t, len(X), "programs; three most frequent kinds of return lines:"); print(Counter(" ; ".join(re.findall(r"return [^\n]*", x.split("\n```")[0]))[:110] for x in X).most_common(6)); print(X[0].split("\n```")[0][:500])
# precise descriptions: the notebook's own first plain form
P = {}
for l in open(f"{HB}/v101nb/run_nb/plain_out.jsonl"): r = json.loads(l); P[r["id"]] = r["texts"]
print(len(P), "tasks with plain completions; ids like", list(P)[:2]); both = Counter(); ones = []
for t, o in SB.items():
    if not (o and all(isinstance(x, bool) for x in o)) or t not in P: continue
    n1 = sum(bool(re.search(r"return\s*\(?\s*[01]\s*\)?\s*(?:$|\n|;|if)", x)) and not re.search(r"\b(True|False)\b", x) for x in P[t]); nb = sum(bool(re.search(r"\b(True|False)\b", x)) for x in P[t]); both["short" if OB[t] else "precise"] += 1
    if n1 >= 4: ones.append((round(n1 / len(P[t]), 2), round(nb / len(P[t]), 2), t, "short" if OB[t] else "precise"))
print("yes/no answers with plain completions:", dict(both), "| tasks in which a tenth of the programs return 1/0 and no True/False:", sorted(ones, reverse=True))
