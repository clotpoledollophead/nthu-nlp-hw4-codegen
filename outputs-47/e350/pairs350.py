"""E350, third version of the practice set for the judge ("pairs2"): every one of the 231 sentences was written for a program whose results are known, so the judge can be asked directly: the results of this program, or the results that most of the other programs gave for the
short sentence? One comparison per task, no vote needed, about 200 comparisons with exactly one right result instead of 16. Which of the two results plays the part of "the present answer" is drawn at random (fixed seed).
Stages: build -> pairs350.json {task: {"sentence", "right", "other", "program", "other_program", "kind", "swap"}} and the entry "pairs2" in v89nb/cache/lab89.json (used by collect89.py pairs2);
        show FROM TO -> the pairs for blind reading (result 1 and 2 in random order, without saying which one belongs to the sentence);
        clean FILE -> pairs350_clean.json: the tasks where the blind reading {task number: 1 / 2 / 0 = the sentence does not decide} agrees with the program for which the sentence was written.
The set only compares methods; no answer, sentence or program of it goes into the pipeline or a submission. Written with Claude."""
import json, os, random, sys
from pathlib import Path
H = Path(__file__).resolve().parent; O = H.parent; sys.path.insert(0, str(H)); from same350 import same
J = lambda p: [json.loads(l) for l in open(p, encoding="utf-8-sig") if l.strip()]; W = sys.argv[1]; size = lambda r: sum(r[1].values()); T = {r["task_id"]: r for r in J(O.parent / "data/test.jsonl")}
whole = lambda v: int(v) if isinstance(v, float) and abs(v) < 1e15 and v == int(v) else [whole(x) for x in v] if isinstance(v, list) else {k: whole(x) for k, x in v.items()} if isinstance(v, dict) else v
if W == "build":
    E = json.load(open(H / "exact350_all.json")); P = json.load(open(H / "targets350.json")); Z = json.load(open(H / "pool350.json")); rng = random.Random(3503); out = {}
    for t in sorted(E, key=lambda t: int(t[5:])):
        rest = [r for r in Z[t]["results"] if not same(r[0], P[t]["out"])]
        if rest: r = max(rest, key=size); out[t] = {"sentence": E[t], "right": P[t]["out"], "other": r[0], "program": P[t]["program"], "other_program": r[2], "kind": P[t]["kind"], "support": [sum(P[t]["count"].values()), size(r)], "swap": rng.random() < 0.5}
    json.dump(out, open(H / "pairs350.json", "w")); LAB = O / "v89nb/cache/lab89.json"; S = json.load(open(LAB))
    S["pairs2"] = {t: {"prompt": p["sentence"] + "\n\nImplement" + T[t]["prompt"].split("\n\nImplement", 1)[1], "answer": p["right"] if p["swap"] else p["other"], "ref": p["right"], "c7": [p["program"], p["other_program"]], "q3": [], "q3first": [], "q35": []} for t, p in out.items()}
    tmp = LAB.with_suffix(".new3503"); tmp.write_text(json.dumps(S)); os.replace(tmp, LAB); print(len(out), "pairs;", {k: sum(p["kind"] == k for p in out.values()) for k in ("usual", "other")}, "| the right result plays the present answer in", sum(p["swap"] for p in out.values()))
if W == "show":
    D = json.load(open(H / "pairs350.json")); rng = random.Random(77); a, b = int(sys.argv[2]), int(sys.argv[3]); cut = lambda x, n: x if len(x) <= n else x[:n] + "…"
    for i, (t, p) in enumerate(D.items()):
        first = rng.random() < 0.5; one, two = (p["right"], p["other"]) if first else (p["other"], p["right"]); I = T[t]["inputs"]
        if not a <= i < b: continue
        diff = sorted((j for j in range(len(one)) if j < len(two) and not same(one[j], two[j])), key=lambda j: len(str(I[j])) + len(json.dumps(one[j])))[:2]
        print(f"{t[5:]}: {p['sentence']}"); [print(f"   {T[t]['entry_point']}{cut(str(I[j]), 170)} -> 1: {cut(json.dumps(whole(one[j])), 150)} | 2: {cut(json.dumps(whole(two[j])), 150)}") for j in diff]
if W == "clean":
    D = json.load(open(H / "pairs350.json")); R = {k: int(v) for k, v in json.load(open(sys.argv[2])).items()}; rng = random.Random(77); good, against, open_ = [], [], []
    for t, p in D.items():
        right = 1 if rng.random() < 0.5 else 2; v = R.get(t[5:]); (good if v == right else open_ if v in (0, None) else against).append(t)
    json.dump(good, open(H / "pairs350_clean.json", "w")); print(len(good), "clean pairs |", len(against), "read the other way:", " ".join(t[5:] for t in against), "|", len(open_), "undecided:", " ".join(t[5:] for t in open_)); print({k: sum(D[t]["kind"] == k for t in good) for k in ("usual", "other")})
