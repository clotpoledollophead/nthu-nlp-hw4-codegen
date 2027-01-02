"""E427, second part: the quick comparisons (step 9) of the same close cases four more times: 8 answers per order instead of 2. Takes the prompts that the collecting script wrote (dump_with_rules / dump_without_rules, tag _m16) and the list of close cases (tmp89_MODE_m16/many.json).
Usage: make427.py -> in_j.jsonl (ids MODE|TASK|NUMBER|ORDER|REPEAT). Generative AI usage: written with help from Claude."""
import json, os, re
H27 = os.path.dirname(os.path.abspath(__file__)); O27 = os.path.dirname(H27); rows = []
for m in ("test",):  # only the test: these answers decide nothing in the main file
    wide = set(json.load(open(f"{O27}/v89nb/tmp89_{m}_m16/many.json"))); got = {}
    if m == "short2": keep = set(json.load(open(f"{O27}/e308/kept308_form.json"))); wide = {k for k in wide if k.split("|")[0] in keep}
    chosen = {k: c["chosen"] for k, c in json.load(open(f"{O27}/v89nb/cache/comp_{m}_m16.json")).items()}
    for n in ("with_rules", "without_rules"):
        p = f"{O27}/v89nb/cache/dump_{n}_{m}_m16.jsonl"
        for r in map(json.loads, open(p)) if os.path.exists(p) else []:
            k = r["key"].rsplit("|", 1)[0]
            if k in wide and bool(chosen.get(k)) == (n == "with_rules"): got[r["key"]] = r["messages"]
    print(m, len(wide), "comparisons,", len(got), "prompts"); rows += [{"id": f"{m}|{k}|{i}", "messages": x} for k, x in got.items() for i in range(4)]
T27 = {r["task_id"]: r["entry_point"] for r in map(json.loads, open(f"{O27}/../data/test.jsonl"))}; names = {T27[t] for t in json.load(open(f"{O27}/e308/kept308_form.json"))}; looks = []
for m, n in (("test", 8), ("orig", 2), ("short2", 2)):  # the slower looks: 16 answers per comparison of the test, 4 (as in step 11) for the labelled and the practice comparisons that step 11 did not ask
    L = [json.loads(l) for l in open(f"{O27}/v89nb/todo_m16/{m}_many_think.jsonl")]; L = [r for r in L if m != "short2" or any(re.search(r"\bdef " + re.escape(x) + r"\(", r["messages"][0]["content"]) for x in names)]; print(m, len(L), "slower looks,", n, "answers each"); looks += [{**r, "n": n} for r in L]
open(f"{H27}/in_t.jsonl", "w").write("".join(json.dumps(r) + "\n" for r in sorted(looks, key=lambda r: (-r["n"], r["id"])) if r["n"] == 8)); open(f"{H27}/in_t2.jsonl", "w").write("".join(json.dumps(r) + "\n" for r in sorted(looks, key=lambda r: r["id"]) if r["n"] == 2))
open(f"{H27}/in_j.jsonl", "w").write("".join(json.dumps(r) + "\n" for r in rows)); print(len(rows), "prompts")
