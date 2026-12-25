"""E389: the settings of the plain completions of Coder-7B (step 8), which have been temperature 0.8 and eight solved examples since E233 and were never varied, although they are one of the two strongest kinds of evidence for short descriptions.
TURN (Du et al., arXiv:2502.05234) picks the temperature for many samples from the model's entropy; for Qwen2.5-Coder-7B the best range is 0.7 to 1.1. It was measured by the share of solved tasks, not by how well the shares separate two results.
Settings: temperature 0.4, 0.6, 1.0, 1.2 with eight examples; 4, 16 and 32 examples with temperature 0.8. The prompt is the one of the notebook (plain_prompt), only the number of examples changes; the same for every task.
Tasks: the disputed ones of the labelled tasks (own sentences "orig", precise ones "style") and of the practice set ("short2"). Usage: make389.py -> in_kN.jsonl (ids raw|MODE|TASK). Written with Claude."""
import hashlib, json, os, sys; ARG = sys.argv[1:]; sys.argv = ["x"]; HERE = os.path.dirname(os.path.abspath(__file__)); O7 = os.path.dirname(HERE); os.chdir(f"{O7}/e240"); sys.path[:0] = [f"{O7}/e240", f"{O7}/e233", f"{O7}/e213", f"{O7}/e221", f"{O7}/e216"]
from prep240 import *
number = lambda t: int(t.split("/")[1]); SHORT = {r["task_id"]: r for r in map(json.loads, open(f"{O7}/e308/data/test.jsonl", encoding="utf-8-sig"))}; KEPT = set(json.load(open(f"{O7}/e308/kept308_form.json")))
C = {m: json.load(open(f"{O7}/v89nb/cache/comp_{m}_s8.json")) for m in ("orig", "style", "short2")}; dis = lambda m: sorted({k.split("|")[0] for k in C[m]} & (KEPT if m == "short2" else {k.split("|")[0] for k in C[m]}), key=number)
jobs = [("orig", t, ROW[t]) for t in dis("orig")] + [("style", t, VAL[t]) for t in dis("style")] + [("short2", t, SHORT[t]) for t in dis("short2")]
saved = set()
for f in os.listdir(f"{O7}/v89nb/store"):
    if f.startswith("plain") and "qwen3" not in f and "_page" not in f and "_header" not in f: saved |= {json.loads(l)["id"] for l in open(f"{O7}/v89nb/store/{f}")}
if __name__ == "__main__":
    from collections import Counter; print(dict(Counter(s for s, _, _ in jobs)))
    for k in (4, 8, 16, 32):
        L = [{"id": f"raw|{s}|{t}", "text": prompt233(r, k)} for s, t, r in jobs]; n = [x["text"].count("# Task: ") - 1 for x in L]
        for (s, t, r), x in zip(jobs, L):
            if s != "short2": assert clean(RAW[t]["prompt"]) not in x["text"].rsplit("# Task:", 1)[0], (s, t)  # a labelled task never sees its own solution
        if k == 8: print("prompts with eight examples that the notebook has asked already:", dict(Counter(s for (s, _, _), x in zip(jobs, L) if hashlib.sha1((x["text"] + "\0").encode()).hexdigest()[:20] in saved)))
        open(f"{HERE}/in_k{k}.jsonl", "w").write("".join(json.dumps(x) + "\n" for x in L)); print(k, "examples:", len(L), "prompts, examples shown", min(n), "to", max(n), "| characters: median", sorted(len(x["text"]) for x in L)[len(L) // 2], "longest", max(len(x["text"]) for x in L))
