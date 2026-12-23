"""E247: is a description written in the collection's own wording (like the homework's train/dev descriptions) or was it rewritten? A language model gives the log-probability of the description after a list of 45
random train/dev descriptions and after a list of 45 random test descriptions (6 lists each; a description is only scored with lists that do not contain it). The difference is the evidence for the collection's own
wording. The same measure for every task; no hand-made list of tasks and no answer is used. Usage: word247.py MODEL REVISION NAME [LIMIT]. Writes word_NAME.json {task: [log-probability per token after own lists,
after test lists, tokens]}. Written with Claude."""
import json, random, re, sys, time
from pathlib import Path
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, DynamicCache
H = Path(__file__).resolve().parent; MODEL, REV, NAME = sys.argv[1:4]; LIMIT = int(sys.argv[4]) if len(sys.argv) > 4 else 0; DEV = "cuda" if torch.cuda.is_available() else "cpu"; J = lambda p: [json.loads(l) for l in open(H.parents[1] / "data" / p)]
clean = lambda r: re.sub(r"\s*https?://\S+|\s*geeksforgeeks\S+", "", " ".join(r["prompt"].split("\n\nImplement")[0].split()))
OWN = {r["task_id"]: clean(r) for f in ("train.jsonl", "dev.jsonl") for r in J(f)}; TEST = {r["task_id"]: clean(r) for r in J("test.jsonl")}; ALL = {**OWN, **TEST}; B, LISTS, SIZE = 16, 6, 45
if __name__ == "__main__":
    t0 = time.time(); tok = AutoTokenizer.from_pretrained(MODEL, revision=REV); model = AutoModelForCausalLM.from_pretrained(MODEL, revision=REV, dtype=torch.bfloat16 if DEV == "cuda" else torch.float32).to(DEV).eval(); S = {}
    for which, pool in (("own", OWN), ("test", TEST)):
        for c in range(LISTS if not LIMIT else 1):
            ids = random.Random(f"{which}{c}").sample(sorted(pool), SIZE if not LIMIT else 5); head = tok.encode("Task descriptions of one collection:\n" + "".join(f"- {pool[t]}\n" for t in ids) + "-", add_special_tokens=False)
            items = [(t, tok.encode(" " + d + "\n", add_special_tokens=False)) for t, d in ALL.items() if t not in ids]; items = items[::len(items) // LIMIT] if LIMIT else items; items.sort(key=lambda x: len(x[1]))
            with torch.inference_mode():
                past = model(input_ids=torch.tensor([head], device=DEV), use_cache=True, logits_to_keep=1); first = past.logits[0, -1].float().log_softmax(-1).cpu(); keep = [(l.keys, l.values) for l in past.past_key_values.layers]
                for s in range(0, len(items), B):
                    b = items[s:s + B]; n = max(len(x) for _, x in b); cache = DynamicCache()
                    for i, (k, v) in enumerate(keep): cache.update(k.expand(len(b), -1, -1, -1), v.expand(len(b), -1, -1, -1), i)
                    x = torch.tensor([y + [y[-1]] * (n - len(y)) for _, y in b], device=DEV); out = model(input_ids=x, attention_mask=torch.ones(len(b), len(head) + n, dtype=torch.long, device=DEV), past_key_values=cache, use_cache=True).logits[:, :-1].float().log_softmax(-1).gather(-1, x[:, 1:, None])[..., 0].cpu()
                    for i, (t, y) in enumerate(b): S.setdefault(t, {}).setdefault(which, []).append((first[y[0]].item() + out[i, :len(y) - 1].sum().item()) / len(y)); S[t]["n"] = len(y)
            print(f"{which} list {c + 1}: {time.time() - t0:.0f} s", flush=True)
    m = lambda v: sum(v) / len(v); R = {t: [m(v["own"]), m(v["test"]), v["n"]] for t, v in S.items() if "own" in v and "test" in v}
    if not LIMIT: json.dump(R, open(H / f"word_{NAME}.json", "w"))
    auc = lambda f: (lambda a, b: round(sum((x > y) + .5 * (x == y) for x in a for y in b) / len(a) / len(b), 3))([f(R[t]) for t in OWN if t in R], [f(R[t]) for t in TEST if t in R])
    print("AUC train/dev against test: log-probability after own lists", auc(lambda r: r[0]), "| difference per token", auc(lambda r: r[0] - r[1]), "| difference of the whole description", auc(lambda r: (r[0] - r[1]) * r[2]))
