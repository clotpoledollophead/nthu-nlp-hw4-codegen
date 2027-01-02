"""V76: programs that return nothing within the sandbox limits (2 s, 1e8 fuel for all calls of a task together) are run once
more with larger limits (--sec, --fuel). Only the answers are submitted, so a slow but correct program is as good as a fast one.
  python slow76.py test DIR OUT.json --who q3,q35|c7   (HW4_CLARIFY of DIR)      samples of a pipeline directory
  python slow76.py val  -   OUT.json --who q3,q35|c7   (HW4_VAL=...)             the validation samples
OUT: {task|md5: outputs} for the programs that now return answers; {} rows keep [] = still failing. Resumable."""
# Generative AI usage: written with help from Claude (Anthropic).
import argparse, hashlib, json, sys, time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, str(Path(__file__).parent.parent))
import common47 as C
g = C.g
ap = argparse.ArgumentParser(); ap.add_argument("set", choices=["test", "val"]); ap.add_argument("dir"); ap.add_argument("out")
ap.add_argument("--who", default="q3,q35"); ap.add_argument("--sec", type=float, default=20); ap.add_argument("--fuel", type=float, default=5e9)
ap.add_argument("--jobs", type=int, default=8); ap.add_argument("--budget", type=float, default=0, help="stop starting programs after this many seconds")
a = ap.parse_args(); who = a.who.split(","); P = Path("..")
J = lambda p: [json.loads(l) for l in open(p)] if Path(p).exists() else []
BY = {r["task_id"]: r for r in C.TASKS}; key = lambda t, c: t + "|" + hashlib.md5(c.encode()).hexdigest()
codes = {}


def add(t, text=None, code=None):
    if t in BY and BY[t]["inputs"]:
        c = code if code is not None else g["clean_code"](text, BY[t])
        if c: codes[key(t, c)] = (t, c)


D = P / "val63" if a.set == "val" else Path(a.dir)
if "c7" in who:
    for s in ("2026", "2027"):
        for x in J(D / f"s2_{s}.jsonl"):
            for t in x["samples"]: add(x["task_id"], t)
if "q3" in who:
    fix = {x["id"]: x["texts"][0] for x in J(D / "q5_out.jsonl")}
    for x in J(D / "q4_out.jsonl"):
        for j, t in enumerate(x["texts"]):
            add(x["id"], t); i = f"{x['id']}|{j}"
            if i in fix and x["id"] in BY:
                ok, c = C.has_program(fix[i], BY[x["id"]])
                if ok: add(x["id"], code=c)
if "q35" in who:
    for x in (J(D / "q35.jsonl") if a.set == "test" else [dict(x, id=x["id"][2:]) for x in J(P / "p65/q35.jsonl") if x["id"].startswith("V|")]):
        for t in x["texts"]: add(x["id"], t)
if a.set == "val" and "q3" in who:
    for x in J(P / "p65/q3.jsonl"):
        if x["id"].startswith("V|"):
            for t in x["texts"]: add(x["id"][2:], t)
runs = json.loads((P / f"v73/runs_{a.set}.json").read_text()); out = json.loads(Path(a.out).read_text()) if Path(a.out).exists() else {}
known = [k for k in codes if k in runs]; new = [k for k in codes if k not in runs]
for k, o in zip(new, g["sandbox_pool"].map(lambda k: g["collect_outputs"](BY[codes[k][0]], codes[k][1]), new)): runs[k] = o
todo = [k for k in codes if not runs[k] and k not in out]
print(f"{len(codes)} different programs, {sum(not runs[k] for k in codes)} without outputs, {len(todo)} to run again", flush=True)


def slow(k):
    t, c = codes[k]; r = BY[t]; t0 = time.time()
    res = g["run_in_sandbox"](["-c", g["ANSWER_RUNNER"], json.dumps([c, r["entry_point"], r["inputs"]], ensure_ascii=True)], deadline_s=a.sec,
                              fuel=int(a.fuel), memory_bytes=512 * 1024 * 1024, output_bytes=512 * 1024)
    v = []
    if res.exit_code == 0 and not res.trapped and not res.truncated:
        try: v = json.loads(res.stdout)
        except (ValueError, RecursionError): v = []
    return k, (v if type(v) is list and len(v) == len(r["inputs"]) else []), time.time() - t0


t0, longest = time.time(), 0
with ThreadPoolExecutor(a.jobs) as ex:
    it = iter(todo); run = {ex.submit(slow, k) for k in (next(it, None) for _ in range(a.jobs * 2)) if k}
    while run:
        f = next(as_completed(run)); run.remove(f); k, v, dt = f.result(); out[k] = v; longest = max(longest, dt)
        n = next(it, None)
        if n and not (a.budget and time.time() - t0 > a.budget): run.add(ex.submit(slow, n))
tmp = Path(a.out + ".tmp"); tmp.write_text(json.dumps(out)); tmp.replace(a.out)
good = [k for k in codes if out.get(k)]
print(f"{len(good)} programs now return answers ({time.time() - t0:.0f} s, longest {longest:.0f} s, not run {sum(k not in out for k in todo)}); tasks:", *sorted({codes[k][0][5:] for k in good}, key=int))
