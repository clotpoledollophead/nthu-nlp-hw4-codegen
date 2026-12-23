"""V87's starting point: V85's saved model answers without the 24 tasks whose test description V85 had reworded by hand. The V87 notebook then answers these tasks again with the original
descriptions. Also checks that no other prompt differs between V85 and V87. Written with Claude."""
import sys
sys.path.insert(0, "../e213"); from common213 import *
E = Path(__file__).resolve().parent; D = O / "v85nb/run_gen4"; OUT = E / "reuse87"; OUT.mkdir(exist_ok=True)
changed = sorted((t for t, r in RAW.items() if g["clarify"](r["prompt"]) != r["prompt"]), key=lambda t: int(t.split("/")[1])); print("prompts V85 changed:", len(changed), " ".join(t[5:] for t in changed)); assert set(changed) == set(KNOWN), set(changed) ^ set(KNOWN)
n = {}
for p in sorted(D.glob("*.jsonl")):
    rows = [json.loads(l) for l in open(p)]; keep = [r for r in rows if (r.get("task_id") or r["id"].split("|")[0]) not in KNOWN]; (OUT / p.name).write_text("".join(json.dumps(r) + "\n" for r in keep)); n[p.name] = (len(rows), len(keep))
print(n)
