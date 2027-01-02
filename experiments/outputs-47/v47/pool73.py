"""V73+: run every saved sample once and keep its outputs, so that voting rules can be compared in seconds.
  python pool73.py val  OUT.json   (HW4_VAL=../val63/rewrites.json)  validation tasks, with the reference outputs
  python pool73.py test OUT.json   (HW4_CLARIFY=72)                  dev + test tasks (V72's samples)
OUT: {task: {"ref": [...], SOURCE: [[outputs JSON or "", breaks a rule, cut], ...]}}. Sources: c7, q3 (repaired), q35 (the V72
pipeline) and every many-shot file ../v73/ms/NAME_SET.jsonl as m:NAME. Results are cached per program (../v73/runs_SET.json)."""
# Generative AI usage: written with help from Claude (Anthropic).
import hashlib, json, os, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, str(Path(__file__).parent.parent))
import common47 as C
import spec_check as _sc, rules45 as _r45, rules58 as _r58
g = C.g; SET, OUT = sys.argv[1], Path(sys.argv[2])
_r58.SET_ORDER = True; _sc.PLURAL_OK = True; R58 = ("main", "b", "c", "d", "e", "f", "g")
J = lambda p: [json.loads(l) for l in open(p)] if Path(p).exists() else []
BY = {r["task_id"]: r for r in C.TASKS}; DEV_IDS = {r["task_id"] for r in C.DEV}
P = Path("..")

SRC = {}
def add(name, tid, text, cut=False):
    SRC.setdefault(tid, {}).setdefault(name, []).append((text, bool(cut)))


def repaired(q4, q5, ids):
    fix = {x["id"]: x["texts"][0] for x in q5}
    for x in q4:
        if x["id"] in ids:
            for j, t in enumerate(x["texts"]):
                r = BY[x["id"]]; code = g["clean_code"](t, r); ok, c = C.has_program(fix[f"{x['id']}|{j}"], r) if f"{x['id']}|{j}" in fix else (False, "")
                add("q3", x["id"], ("CODE", c if ok else code), x["cut"][j]); add("q3raw", x["id"], ("CODE", code), x["cut"][j])


if SET == "val":
    assert C.VAL_MODE
    for s in ("2026", "2027"):
        for x in J(P / f"val63/s2_{s}.jsonl"):
            for t in x["samples"]: add("c7", x["task_id"], t)
    routed = {x["id"] for x in J(P / "val63/q4_out.jsonl")}
    repaired(J(P / "val63/q4_out.jsonl"), J(P / "val63/q5_out.jsonl"), routed)
    rest = [dict(x, id=x["id"][2:]) for x in J(P / "p65/q3.jsonl") if x["id"].startswith("V|") and x["id"][2:] not in routed]
    repaired(rest, [], {x["id"] for x in rest})
    for x in J(P / "p65/q35.jsonl"):
        if x["id"].startswith("V|"):
            for t, c in zip(x["texts"], x["cut"]): add("q35", x["id"][2:], t, c)
else:
    D = Path(os.environ.get("POOLDIR", "../v72"))
    for s in ("2026", "2027"):
        for x in J(D / f"s2_{s}.jsonl"):
            for t in x["samples"]: add("c7", x["task_id"], t)
    repaired(J(D / "q4_out.jsonl"), J(D / "q5_out.jsonl"), set(BY))
    for x in J(D / "q35.jsonl"):
        for t, c in zip(x["texts"], x["cut"]): add("q35", x["id"], t, c)
for f in sorted((P / "v73").glob(f"*/*_{SET}.jsonl")):
    name = f.name[: -len(f"_{SET}.jsonl")]
    if name == "in": continue
    for x in J(f):
        for t, c in zip(x["texts"], x.get("cut", [False] * 99)): add(f"m:{name}", x["id"], t, c)

cache_file = P / f"v73/runs_{SET}.json"; cache = json.loads(cache_file.read_text()) if cache_file.exists() else {}
todo, plan = {}, {}
for tid, srcs in SRC.items():
    r = BY.get(tid)
    if r is None or not r["inputs"]: continue
    for name, S in srcs.items():
        for t, cut in S:
            code = t[1] if isinstance(t, tuple) else g["clean_code"](t, r)
            k = tid + "|" + hashlib.md5(code.encode()).hexdigest()
            plan.setdefault(tid, {}).setdefault(name, []).append((k, cut))
            if code and k not in cache: todo[k] = (r, code)
print("programs to run", len(todo), "| cached", len(cache), flush=True)
ks = list(todo)
def save():
    t = cache_file.with_suffix(".tmp"); t.write_text(json.dumps(cache)); t.replace(cache_file)
for s in range(0, len(ks), 2000):  # saved every 2,000 programs, so an interrupted run continues where it stopped
    for k, o in zip(ks[s:s + 2000], g["sandbox_pool"].map(lambda k: g["collect_outputs"](*todo[k]), ks[s:s + 2000])):
        cache[k] = o
    save()


for f in filter(None, os.environ.get("SLOW", "").split(",")):  # V76: outputs of programs that needed larger limits (slow76.py)
    for k, v in json.loads(Path(f).read_text()).items():
        if v and not cache.get(k): cache[k] = v


def bad(r, o):
    d = r["prompt"].split("\n\nImplement")[0]
    return bool(_r58.violations(d, r["inputs"], o, R58) or _r45.violations(d, r["inputs"], o)
                or (r["task_id"] not in DEV_IDS and _sc.violations(d, r["inputs"], o)))


res = {}
for tid, srcs in plan.items():
    r = BY[tid]; d = r["prompt"].split("\n\nImplement")[0]; e = res.setdefault(tid, {})
    for name, S in srcs.items():
        e[name] = []
        for k, cut in S:
            o = cache.get(k) or []; o = _r58.normalize(d, o) if o else o
            e[name].append([json.dumps(o, sort_keys=True) if o else "", bool(o) and bad(r, o), cut])
if SET == "val":
    rs = [r for r in C.DEV if r["task_id"] in res]
    for r, o in zip(rs, g["sandbox_pool"].map(lambda r: g["collect_outputs"](r, r["code"]), rs)): res[r["task_id"]]["ref"] = o or []
else:
    for r in C.DEV:
        res[r["task_id"]]["ref"] = g["collect_outputs"](r, r["code"]) or []
OUT.write_text(json.dumps(res)); print("wrote", OUT, len(res), "tasks; sources", sorted({n for e in res.values() for n in e}))
