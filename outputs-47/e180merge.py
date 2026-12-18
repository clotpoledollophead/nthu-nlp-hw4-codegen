"""E180: merged pools: routed tasks (precise_router.detect finds a qualifier) take the new pool, other tasks keep the
53c pool. Writes raw-21_{out}-{sc,c7}-s{seed}.jsonl. Usage: e180merge.py NEWTAG OUTTAG SEED ..."""
# Generative AI usage: written with help from Claude (Anthropic).
import json, sys
sys.path.insert(0, "/home/S115065538/nthu-nlp-hw4-codegen/outputs-47"); from precise_router import detect
R = "/home/S115065538/nthu-nlp-hw4-codegen/outputs-21/"
new, out, seeds = sys.argv[1], sys.argv[2], sys.argv[3:]
P = {}
for f in ("test", "train", "dev"):
    for l in open(f"/home/S115065538/nthu-nlp-hw4-codegen/data/{f}.jsonl"):
        r = json.loads(l); P[r["task_id"]] = bool(detect(r["prompt"].split("\n\nImplement")[0]))
for s in seeds:
    for m in ("sc", "c7"):
        old = {json.loads(l)["task_id"]: l for l in open(R + f"raw-21_v21t-{m}-s{s}.jsonl")}
        nw = {json.loads(l)["task_id"]: l for l in open(R + f"raw-21_{new}-{m}-s{s}.jsonl")}
        n = 0
        with open(R + f"raw-21_{out}-{m}-s{s}.jsonl", "w") as fo:
            for t, l in old.items():
                use = P.get(t) and t in nw; n += bool(use); fo.write(nw[t] if use else l)
        print(s, m, "routed tasks taken from", new, ":", n, "of", len(old))
