"""E419: the question of E418 (would the organisers have kept or rewritten this description if a given result were the right one?), now with many of their own
decisions as examples instead of twelve. Examples: test tasks only (kept sentences on which all programs agree; pairs of a model-shortened sentence and the
organisers' precise one), with our own answers, never reference answers. A task never sees itself: five folds. The labelled references are used only for scoring.
Every prompt = one long shared part (cached by the engine) + the case. Generative AI usage: written with help from Claude."""
import json, os, random, sys, zlib
H19 = os.path.dirname(os.path.abspath(__file__)); O19 = os.path.dirname(H19); sys.path.insert(0, f"{O19}/e418")
from make418 import TEST, LABELLED, OWN, LAB, SUB, SHORTENED, RULE, ASK, load, val, norm, sentence, shown
FOLDS = 5; fold = lambda t: zlib.crc32(t.encode()) % FOLDS
C = {"test": load("test", "_v101"), "orig": load("orig", "_v101"), "short2": load("short2", "_ek")}
disputed = {k.split("|")[0] for k in C["test"]}
KEPT = sorted(t for t in TEST if OWN[t] and t not in disputed); NEW = sorted(t for t in TEST if t in SHORTENED)
def example(t, kept):
    if kept: return shown("test", t, TEST[t]["prompt"], SUB[t]) + "\nDecision: kept"
    return shown("test", t, LAB["short2"][t]["prompt"], SUB[t]) + f"\nDecision: rewritten\nNew description: {sentence(TEST[t]['prompt'])}"
def prefix(f, n, r):
    rng = random.Random(f"{f}|{n}|{r}"); a = rng.sample([t for t in KEPT if fold(t) != f], n // 2); b = rng.sample([t for t in NEW if fold(t) != f], n // 2)
    e = [example(t, True) for t in a] + [example(t, False) for t in b]; rng.shuffle(e); return f"{RULE}\n\nReviewed exercises:\n\n" + "\n\n".join(e) + "\n\nThe next exercise:\n\n"
def cases():
    todo = [("test", t, TEST[t]["prompt"], SUB[t]) for t in TEST if OWN[t]] + [("short2", t, LAB["short2"][t]["prompt"], val(LAB["short2"][t]["ref"])) for t in NEW] + [("orig", t, x["prompt"], val(x["ref"])) for t, x in LAB["orig"].items()]
    for m in C:
        for k, c in C[m].items():
            t = k.split("|")[0]
            if m == "test" and not OWN[t] or m == "short2" and t not in SHORTENED: continue
            p = TEST[t]["prompt"] if m == "test" else LAB[m][t]["prompt"]; todo += [(m, t, p, val(c["old"])), (m, t, p, val(c["new"]))]
    seen = {}
    for m, t, p, r in todo:
        if r is not None: seen.setdefault(f"{m}|{t}|{norm(r)}", (t, shown(m, t, p, r)))
    return seen
if __name__ == "__main__":
    S = cases(); print(len(KEPT), "kept and", len(NEW), "rewritten tasks for examples;", len(S), "cases", {m: sum(k.startswith(m + "|") for k in S) for m in C})
    for n, repeats in ((40, 3), (120, 3)):
        rows = [{"id": f"{r}|{k}", "messages": [{"role": "user", "content": P + f"{case}\n\n{ASK}"}]} for r in range(repeats) for f in range(FOLDS) for P in [prefix(f, n, r)] for k, (t, case) in S.items() if fold(t) == f]
        for r in range(repeats):
            part = [x for x in rows if x["id"].startswith(f"{r}|")]
            with open(f"{H19}/in_n{n}_{r}.jsonl", "w") as f: f.writelines(json.dumps(x) + "\n" for x in part)
        print(n, "examples:", len(rows), "prompts, longest", max(len(x["messages"][0]["content"]) for x in rows), "characters")
