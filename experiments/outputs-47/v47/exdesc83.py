"""E209: do the models guess unstated conventions better when the prompt shows how the course words its exact descriptions? The 10 most similar of the 313 reworded test
descriptions (never the task itself; descriptions only, no answers) are added to the prompt. Three sets: V = vague titles of reworded tasks (yardstick: V80's answer to the exact
description), L = train + dev tasks with their original wording (true answers from the given reference programs), T = contested test tasks with the original wording.
exdesc83.py prep | eval ANSWERS.jsonl OUT.json | show. Written with Claude."""
import csv, json, math, re, sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
CMD = sys.argv[1:]; sys.argv = [sys.argv[0], "none"]
import vague83 as VG, try73 as T, style79 as S
g, ROWS, D = VG.g, VG.ROWS, Path("../e209"); EXTRA = ["MBPP/" + x for x in open("../v83/ids2.txt").read().split()]; REW = list(dict.fromkeys(VG.REW + EXTRA)); csv.field_size_limit(10**9)
LAB = {r["task_id"]: r for r in g["TRAIN"] + g["DEV"] if r["inputs"]}
TITLE = {}
for f in ("short", "short2"):
    for l in open(f"../v83/{f}.jsonl"): x = json.loads(l); t = " ".join(x["texts"][0].replace("**", "").strip().strip('"').split()); TITLE[x["id"]] = t if t.endswith(".") else t + "."
desc = lambda r: " ".join(r["prompt"].split("\n\nImplement")[0].split()); STOP = set("write a python function to the of in given and from for an or is with by that which using it its if be are as on each".split())
def toks(d, s):
    name, par = re.match(r"(\w+)\((.*)\)", s).groups(); w = re.findall(r"[a-z]+|\d+", d.lower()) + re.findall(r"[a-z]+", re.sub(r"([a-z])([A-Z])", r"\1 \2", name).replace("_", " ").lower())
    return {re.sub(r"(?<=\w{3})s$", "", x) for x in w if x not in STOP} | {"p:" + p.split("=")[0].split(":")[0].strip().lower() for p in par.split(",") if p.strip()}
POOL = {t: toks(desc(ROWS[t]), VG.sig(ROWS[t])) for t in REW}; df = Counter(w for v in POOL.values() for w in v); idf = lambda w: math.log((len(POOL) + 1) / (df[w] + .5)); norm = lambda v: math.sqrt(sum(idf(w) ** 2 for w in v)) or 1
def similar(row, k=10):
    q = toks(desc(row), VG.sig(row)); s = sorted(((-sum(idf(w) ** 2 for w in q & v) / norm(q) / norm(v), t) for t, v in POOL.items() if t != row["task_id"])); return [t for _, t in s[:k]]
def block(row):
    ex = "\n".join(f"- {VG.sig(ROWS[t])}: {re.sub(r'^Write a (?:python )?function ', '', desc(ROWS[t]))}" for t in similar(row))
    return ("Below are other exercises of the same set with their exact descriptions. They show the set's conventions, for example what is returned when nothing is found, fixed words and "
            f"their capital letters, order, counting and the structure of the result.\n\n{ex}\n\nIf the description of your exercise leaves such a detail open, use the convention of the most "
            "similar exercises above. Otherwise follow the description exactly.")
def think(row, ex): return [{"role": "user", "content": g["with_calls"](row) + ("\n\n" + block(row) if ex else "") + "\n\n" + g["QWEN3_TASK"].format(entry=row["entry_point"])}]
def coder(row, ex): m = g["chat_coder"](row); m[-1] = {"role": "user", "content": m[-1]["content"] + ("\n\n" + block(row) if ex else "")}; return m
VAG = {t: VG.vague(ROWS[t], TITLE[t]) for t in REW}; F = {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open("../submission-v80.csv"))}; KK = lambda k: T.K(json.loads(k))
def contested(share=.8):
    P = json.load(open("../v77/pool_test.json")); out = []
    for t in ROWS:
        if t in POOL or t not in P: continue
        c = Counter(); [c.update({KK(k): w}) for s, w in (("c7", 1), ("q3", 10), ("q35", 10)) for k, *_ in P[t][s] if k]
        if c[T.K(F[t])] < share * sum(c.values()): out.append(t)
    return out
def rowof(i): s, t = i.split("|"); return VAG[t] if s[0] == "V" else LAB[t] if s[0] == "L" else ROWS[t]
if CMD[0] == "prep":
    first = [json.loads(l)["id"] for l in open("../v83/inq_a.jsonl")][:64]; tar = contested(); dev = [r["task_id"] for r in g["DEV"] if r["task_id"] in LAB]; tr = [r["task_id"] for r in g["TRAIN"] if r["task_id"] in LAB]
    W = lambda p, rows: Path(p).write_text("".join(json.dumps(x) + "\n" for x in rows)); q = lambda i, ex: {"id": i, "messages": think(rowof(i), ex), "n": 4}; c = lambda i, ex: {"id": i, "messages": coder(rowof(i), ex)}
    W(D / "q.jsonl", [q("V1|" + t, 1) for t in first] + [q("T1|" + t, 1) for t in tar] + [q("L1|" + t, 1) for t in dev] + [x for t in tr for x in (q("L0|" + t, 0), q("L1|" + t, 1))])
    W(D / "c7.jsonl", [c("V1|" + t, 1) for t in REW] + [x for t in dev + tr for x in (c("L0|" + t, 0), c("L1|" + t, 1))] + [c("T1|" + t, 1) for t in tar])
    print("V", len(first), "of", len(REW), "| T", len(tar), [t[5:] for t in tar], "| L", len(dev), "dev +", len(tr), "train"); print(think(rowof("T1|MBPP/22"), 1)[0]["content"]); print("---- chosen for others"); [print(t, similar(ROWS["MBPP/" + t], 5)) for t in ("411", "387", "544", "613")]
if CMD[0] == "eval":
    A = [json.loads(l) for l in open(CMD[1])]; J = [(x["id"], s) for x in A for s in x["texts"]]
    def one(j): r = rowof(j[0]); c = g["clean_code"](j[1], r); o = g["collect_outputs"](r, c) if c else None; return g["output_key"](o) if o else ""
    with ThreadPoolExecutor(14) as ex: K = list(ex.map(one, J))
    res = {}; [res.setdefault(i, []).append(k) for (i, _), k in zip(J, K)]; json.dump(res, open(CMD[2], "w")); print(len(res), "prompts,", sum(not k for k in K), "of", len(K), "samples failed")
if CMD[0] == "ref":
    R = {t: g["collect_outputs"](r, r["code"]) for t, r in LAB.items()}; json.dump({t: o for t, o in R.items() if o}, open(D / "ref.json", "w")); print(len(LAB), "labelled tasks,", sum(bool(o) for o in R.values()), "with reference answers")
