"""E307: plain completions of the 7B (evidence P) with more solved tasks in front: the 8 most similar exact test descriptions on whose result all programs of the three models agree (E302's pool of 162, each with its most common program),
then the usual 8 similar train/dev tasks and the header of the new task. No answer key is involved; the same form for every task. Reason: P is the best evidence for the author's habits, but only 132 solved tasks exist.
Usage: make307.py lab | test -> in307_lab.jsonl (disputed labelled tasks, both wordings) / in307_test.jsonl (disputed short test descriptions). Written with Claude."""
import json, os, sys; WHAT = sys.argv[1]; sys.argv = ["x"]; HERE = os.path.dirname(os.path.abspath(__file__)); O7 = os.path.dirname(HERE); os.chdir(f"{O7}/e240"); sys.path[:0] = [f"{O7}/e240", f"{O7}/e233", f"{O7}/e213", f"{O7}/e221", f"{O7}/e216"]
from prep240 import *
POOL = json.load(open(f"{O7}/v89nb/cache/pool302.json")); words_ = g["words"]; TESTROW = {t: ROW[t] for t in POOL}
def agreed(row, k=8):
    """The most similar agreed test tasks (never the task itself), the most similar one last."""
    target = words_(clean(row["prompt"])); score = lambda t: (-len(target & words_(POOL[t][0])) / max(len(target | words_(POOL[t][0])), 1), int(t[5:]))
    near = sorted((t for t in POOL if t != row["task_id"] and len(POOL[t][1]) < 1200), key=score)[:k]
    return [header(TESTROW[t], POOL[t][0]) + POOL[t][1].strip("\n") + "\n" for t in near][::-1]
def prompt307(row):
    text = prompt233(row); head = "# Python functions of one collection. Every function does exactly what its task says.\n\n"; assert text.startswith(head)
    return head + "\n\n".join(agreed(row)) + "\n\n" + text[len(head):]
if __name__ == "__main__":
    C = {m: json.load(open(f"{O7}/v89nb/cache/comp_{m}_v.json")) for m in ("test", "orig", "style")}; dis = lambda m: sorted({k.split("|")[0] for k, c in C[m].items() if m != "test" or c["own"]}, key=lambda t: int(t[5:]))
    jobs = [("test", t, ROW[t]) for t in dis("test")] if WHAT == "test" else [("orig", t, ROW[t]) for t in dis("orig")] + [("style", t, VAL[t]) for t in dis("style")]
    L = [{"id": f"raw|{s}|{t}", "text": prompt307(r)} for s, t, r in jobs]; f = f"{HERE}/in307_{WHAT}.jsonl"; open(f, "w").write("".join(json.dumps(x) + "\n" for x in L)); n = sorted(len(x["text"]) for x in L); print(f, len(L), "prompts, characters: median", n[len(n) // 2], "longest", n[-1]); print(L[3]["text"][:1500])
