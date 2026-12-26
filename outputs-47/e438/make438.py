"""E438: version 101's comparisons of the short descriptions once more with the description in Chinese (translated by Qwen3.5-9B in E437, the same prompt for all sentences). Nothing else in the question changes. Usage: make438.py -> in_a.jsonl, in_b.jsonl (one half per GPU; ids MODE|TASK|NUMBER|ORDER).
Generative AI usage: written with help from Claude."""
import importlib.util, json, os, random, sys
H38 = os.path.dirname(os.path.abspath(__file__)); O38 = os.path.dirname(H38); sys.argv = ["x", "none"]
spec = importlib.util.spec_from_file_location("make426", f"{O38}/e426/make426.py"); E = importlib.util.module_from_spec(spec); spec.loader.exec_module(E)
Z = {}
for r in map(json.loads, open(f"{O38}/e437/in_trans.jsonl")): Z[r["id"]] = r["messages"][0]["content"].split("<description>\n")[-1].split("\n</description>")[0]
ZH = {(i.split("|")[0], e): None for i, e in Z.items()}
for r in map(json.loads, open(f"{O38}/e437/zh.jsonl")): ZH[r["id"].split("|")[0], Z[r["id"]]] = " ".join(r["text"].split())
MARK = "\n\nImplement this Python function:\n"; L, lost = [], []
for m, tag in (("test", "_v101"), ("orig", "_v101"), ("short2", "_ek")):
    comp = json.load(open(f"{O38}/v89nb/cache/comp_{m}{tag}.json")); P = {r["key"]: r for w in ("with", "without") for r in map(json.loads, open(f"{O38}/v89nb/cache/dump_{w}_rules_{m}_e405.jsonl"))}
    for k, c in comp.items():
        if not c["own"]: continue
        for o in ("old first", "new first"):
            r = P.get(f"{k}|{o}")
            if r is None: lost.append((m, k)); continue
            text = r["messages"][0]["content"]; english, rest = text.split(MARK, 1); t = k.split("|")[0]; zh = ZH.get((t, E.clean_(english)))
            assert zh, (m, k, english[:80]); assert E.clean_(english) not in rest, (m, k); L.append({"id": f"{m}|{k}|{o}", "messages": [{"role": "user", "content": zh + MARK + rest}]})
print(len(L), "prompts; comparisons without a saved prompt:", len(set(lost)), sorted({x[0] for x in lost})); random.Random(438).shuffle(L)
for name, part in (("a", L[::2]), ("b", L[1::2])): open(f"{H38}/in_{name}.jsonl", "w").write("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in part)); print(name, len(part))
print(L[0]["id"]); print(L[0]["messages"][0]["content"][:700])
