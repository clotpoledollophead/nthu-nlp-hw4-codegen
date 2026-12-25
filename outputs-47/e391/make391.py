"""E391: every one of the 40 plain completions of Coder-7B (step 8) gets its own eight solved examples. So far all 40 samples of a task (and all six forms) see the same eight most similar ones, so whatever these eight suggest by accident is in every sample.
Averaging over six forms of the prompt helped (E368/E370); this averages over the choice of the examples: DIVERSE (Li et al., arXiv:2206.02336) and PEDAL (Prabhu, arXiv:2408.08869) use different examples per sample for the same reason.
rand: 40 sets of eight, drawn once from the solved training tasks, the same 40 sets for every task;   near: eight drawn from the task's 32 most similar ones, the most similar last, new for every sample.
Everything else is the notebook's prompt (prompt233: same heading, header, order). A labelled task never sees its own solution. Tasks and ids as in E389. Usage: make391.py -> in_rand.jsonl, in_near.jsonl. Written with Claude."""
import json, os, random, sys; HERE391 = os.path.dirname(os.path.abspath(__file__)); sys.argv = ["x"]; sys.path.insert(0, f"{HERE391}/../e389")
from make389 import *
HEAD = "# Python functions of one collection. Every function does exactly what its task says.\n\n"
def shown(e):
    code = e["code"].replace("\r\n", "\n").strip("\n"); return header(ROW[e["task_id"]], clean(RAW[e["task_id"]]["prompt"])) + code + "\n" if len(code) < 1200 else None
TRAIN_SHOWN = {e["task_id"]: x for e in g["TRAIN"] if (x := shown(e))}; NAMES = sorted(TRAIN_SHOWN, key=number); rng = random.Random(391)
SETS = [rng.sample(NAMES, 9) for _ in range(40)]  # the ninth one replaces the task itself if it is in the set
def rand(row): return [HEAD + "\n\n".join(TRAIN_SHOWN[t] for t in [x for x in s if x != row["task_id"]][:8]) + "\n\n" + header(row, clean(row["prompt"])) for s in SETS]
def near(row):
    pool = [x for e in g["similar_examples"](row, 45) if (x := shown(e))][:32]; r = random.Random(f"391 {row['task_id']}")
    return [HEAD + "\n\n".join(pool[i] for i in sorted(r.sample(range(len(pool)), 8), reverse=True)) + "\n\n" + header(row, clean(row["prompt"])) for _ in range(40)]
if __name__ == "__main__":
    print(len(NAMES), "training tasks can be examples; how often each is drawn:", sorted((sum(t in s[:8] for s in SETS) for t in NAMES), reverse=True)[:5], "...")
    for name, f in (("rand", rand), ("near", near)):
        L = [{"id": f"raw|{s}|{t}", "prompts": f(r)} for s, t, r in jobs]
        for (s, t, r), x in zip(jobs, L):
            assert len(x["prompts"]) == 40 and all(p.count("# Task: ") == 9 and p.endswith(header(r, clean(r["prompt"]))) for p in x["prompts"]), (s, t)
            if s != "short2": assert all(clean(RAW[t]["prompt"]) not in p.rsplit("# Task:", 1)[0] for p in x["prompts"]), (s, t)
        open(f"{HERE391}/in_{name}.jsonl", "w").write("".join(json.dumps(x) + "\n" for x in L)); n = [len(p) for x in L for p in x["prompts"]]
        print(name, len(L), "tasks,", len(n), "prompts, different:", len({p for x in L for p in x["prompts"]}), "| characters: mean", sum(n) // len(n), "longest", max(n))
