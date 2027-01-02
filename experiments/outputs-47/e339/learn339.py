"""E339: Qwen3.5-9B writes general reading rules for short descriptions from the practice comparisons that it got wrong, and only rules that prove themselves stay (idea: Auto-Rubric 2510.17314 and TRAN 2310.15746; both report that rules without such a check hardly help).
Practice set = E308: exact test descriptions turned into short sentences by Qwen3.5-9B; "right" = version 89's answer for the exact description. No gold label of the test and none of train/dev is used to write or to choose a rule. The practice tasks are split into two
halves; a practice comparison is always judged with the rules of the other half, so the score on the practice set is honest. Train/dev (orig) and the short test descriptions get the rules of both halves.
Stages (GPU work in between is done by plainchat.py and compare_worker.py, see job339):
  dump MODE     pairs_MODE.json: everything needed to build the notebook's comparison prompts (runs collect89.py; MODE short2, orig or test)
  write         write_in.jsonl: the wrong or undecided practice comparisons -> prompts for the writer
  own           own_in.jsonl: every rule on the comparison that it comes from
  near          near_in.jsonl: rules that repair it, on the most similar comparisons that were judged right (same half)
  select        rules.json: rules that break none of these, without repetitions
  choose        choose_in.jsonl: which learned rule fits which comparison (the notebook's question, with the learned rules only)
  judge         judge_in.jsonl: the comparison once more with the chosen learned rule next to the old ones
  score         writes the new signal ("learned") into copies of the comparison files (tag + "l") and prints the results
Rules are only written from practice tasks without forms that the test's own short descriptions practically never have (e308/filter308.py, 12-24 23:46). Env DIR339: other folder for the data, KEPT339: other list of tasks (tests). Generative AI usage: written with Claude."""
import ast, json, os, random, re, sys
from collections import Counter
HOME = os.path.dirname(os.path.abspath(__file__)); H = os.environ.get("DIR339", HOME); O = f"{HOME}/.."; NB = f"{O}/v89nb"; STAGE, *REST = sys.argv[1:]; ORDERS = ("old first", "new first"); PER_PAIR, NEAR, MOST = 2, 6, 24
J = lambda p: [json.loads(l) for l in open(f"{H}/{p}")] if os.path.exists(f"{H}/{p}") else []
def put(p, rows): open(f"{H}/{p}", "w").write("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)); print(p, len(rows), "prompts", flush=True)
def load(m): return json.load(open(f"{H}/pairs_{m}.json"))
def block(rules): return "\n\nHow such phrases are meant in this collection of tasks, each with an example from another task:\n" + "\n".join(rules) if rules else ""
half = lambda task: int(task.split("/")[1]) * 7919 % 100 < 50  # a fixed split of the practice tasks

if STAGE == "dump":
    import runpy
    MODE, SRC = REST; os.environ.update(TAG="_e339", SRC=SRC, OPENBLAS_NUM_THREADS="1"); sys.argv = ["collect89.py", MODE]; os.chdir(NB); sys.path.insert(0, NB); g = runpy.run_path(f"{NB}/collect89.py", run_name="__main__")["g"]
    comp = json.load(open(f"{NB}/cache/comp_{MODE}_e339.json")); L = json.load(open(f"{NB}/cache/lab89.json")).get(MODE, {}); T = {r["task_id"]: r for r in map(json.loads, open(f"{O}/../data/test.jsonl"))}; out = {}; line = lambda i: f"- {g['RULES'][i][1]} Example: {g['RULES'][i][2]}"
    for k, p in g["PAIRS"].items():
        t = p["row"]["task_id"]
        if t not in g["OWN_WORDING"]: continue
        c = comp[k]; rules = g["CHOSEN"][k]; heads = {o: g["compare_head"](p, o, []) for o in ORDERS}
        x = {"task": t, "heads": heads, "texts": {o: g["compare_text"](p, o) for o in ORDERS}, "rules": [line(i) for i in rules], "sentence": g["description"](p["row"]), "name": p["row"]["entry_point"], "words": sorted(g["words"](g["description"](p["row"]))), "calls": [p["row"]["entry_point"] + re.sub(r",\s*\)$", ")", i.strip()) for i in p["row"]["inputs"]],  # as shown_calls of version 92, which version 89's source does not have

             "new": c["new"], "old": c["old"], "J": c["with"] if c["with"] is not None else c["without"], "forms": {s: {str(i): v for i, v in p[s].items()} for s in ("old", "new")}}
        for o in ORDERS: assert x["heads"][o] + block(x["rules"]) + "\n\n" + g["COMPARE"].format(open=g["OPEN_WITH_RULES"] if rules else g["OPEN_POINTS"]) == g["compare_prompt"](p, o, rules)[0]["content"], k
        if MODE in ("short2", "orig"): x["ref"] = L[t]["ref"]; x["answer"] = L[t]["answer"]
        if MODE == "short2": x["exact"] = T[t]["prompt"].split("\n\nImplement")[0].strip()
        out[k] = x
    json.dump({"pairs": out, "COMPARE": g["COMPARE"], "OPEN_WITH_RULES": g["OPEN_WITH_RULES"], "OPEN_POINTS": g["OPEN_POINTS"], "CHOOSE": g["CHOOSE"]}, open(f"{H}/pairs_{MODE}.json", "w"), ensure_ascii=False); print(MODE, len(out), "comparisons of short descriptions; J known for", sum(x["J"] is not None for x in out.values())); sys.exit()

def judge_prompt(D, x, order, rules): return [{"role": "user", "content": x["heads"][order] + block(rules) + "\n\n" + D["COMPARE"].format(open=D["OPEN_WITH_RULES"] if rules else D["OPEN_POINTS"])}]
def K(s):
    """A result in the form in which the vote compares it (as in the notebook)."""
    return json.dumps(json.loads(s) if isinstance(s, str) else s, sort_keys=True)
def truth(x):
    """1 if only the other result is right, -1 if only the present answer is, 0 otherwise."""
    r = K(x["ref"]); return (K(x["new"]) == r) - (K(x["old"]) == r)
def verdict(A, key):
    v = [(p["b"] - p["a"]) * (1 if o == "old first" else -1) for o in ORDERS for p in A.get(f"{key}|{o}", {"p": []})["p"]]; return sum(v) / len(v) if v else None

WRITE = """The sentence above is a short summary of a finished function, so it can leave open what the function really does. The author's own function returns Result {right}. This is what it does exactly:
"{exact}"
A careful reader who only knew the short sentence chose Result {wrong}.

Write one general rule for reading short descriptions of this collection, so that a reader who meets the same kind of wording in another task chooses the right result there. The rule says in which case it applies (which kind of phrase, and what is left open) and what the author's functions do then. It must not speak about this task: no names, values or topics from it. If the short sentence simply lost a detail that nobody could guess, write "Rule: none".

First say in one line at which point the two results differ. Then end with one line of at most 45 words in the form
Rule: If a description ..., the function ..."""
FORM = re.compile(r"(?im)^\W*rule\W*:\W*(if\b.+)$")
def parsed(text, x):
    """The rule in an answer, or None if it has not the form: one sentence that starts with "If", 8 to 60 words, without the name of the function and without a value from the calls."""
    m = FORM.findall(text); r = m[-1].strip().strip("*`").strip() if m else ""; n = len(r.split())
    if not 8 <= n <= 60 or x["name"].lower() in r.lower(): return None
    values = {v for call in x["calls"] for v in re.findall(r"'([^']{3,})'|\"([^\"]{3,})\"|(\d{2,})", call) for v in v if v}
    return None if any(re.search(r"(?<!\w)" + re.escape(v) + r"(?!\w)", r) for v in values) else r[0].upper() + r[1:]
def example(x):
    """What the rule means in the task that it comes from: the sentence, one call and both results."""
    right, wrong = ("new", "old") if truth(x) > 0 else ("old", "new"); i = min(x["forms"][right], key=lambda i: len(x["calls"][int(i)]) + len(x["forms"][right][i]) + len(x["forms"][wrong][i]))
    cut = lambda s, n=160: s if len(s) <= n else s[:n * 2 // 3] + " ... " + s[-n // 3:]; return f"\"{cut(x['sentence'], 220)}\": {cut(x['calls'][int(i)])} returns {cut(x['forms'][right][i])}, not {cut(x['forms'][wrong][i])}."

if STAGE == "write":
    D = load("short2"); P = D["pairs"]; bad = {}; FORM_KEPT = set(json.load(open(os.environ.get("KEPT339", f"{O}/e308/kept308_form.json"))))  # filter308.py: no rules about forms that the test's own short descriptions practically never have
    for k, x in P.items():
        y = truth(x)
        if y and x["J"] is not None and x["J"] * y < 0.15 and x["task"] in FORM_KEPT: bad.setdefault(x["task"], []).append((x["J"] * y, k))
    chosen = [k for t, L in bad.items() for _, k in sorted(L)[:2]]; print(sum(map(len, bad.values())), "comparisons wrong or undecided in", len(bad), "tasks;", sum(truth(x) != 0 for x in P.values()), "with exactly one right result"); rows = []
    for k in chosen:
        x = P[k]; right = "B" if truth(x) > 0 else "A"  # "old first": A is the present answer
        rows.append({"id": k, "messages": [{"role": "user", "content": x["texts"]["old first"] + "\n\n" + WRITE.replace("{right}", right).replace("{wrong}", "A" if right == "B" else "B").replace("{exact}", x["exact"])}], "n": 8})
    put("write_in.jsonl", rows)

if STAGE == "own":
    D = load("short2"); P = D["pairs"]; R = {}; none = form = 0
    for r in J("write_out.jsonl"):
        for text in r["texts"]:
            rule = parsed(text, P[r["id"]]); none += bool(re.search(r"(?im)^\W*rule\W*:\W*none", text)); form += rule is None
            if rule and rule.lower() not in {q["rule"].lower() for q in R.values()}: R[f"r{len(R)}"] = {"from": r["id"], "rule": rule}
    json.dump(R, open(f"{H}/written.json", "w"), ensure_ascii=False, indent=1); print(len(R), "different rules from", len({q["from"] for q in R.values()}), "comparisons;", none, "answers say none,", form - none, "without the form")
    put("own_in.jsonl", [{"id": f"{n}|{o}", "messages": judge_prompt(D, P[q["from"]], o, P[q["from"]]["rules"] + [f"- {q['rule']}"])} for n, q in R.items() for o in ORDERS])

if STAGE == "near":
    D = load("short2"); P = D["pairs"]; R = json.load(open(f"{H}/written.json")); A = {r["id"]: r for r in J("own_out.jsonl")}; by = {}; rows = []
    for n, q in R.items():
        v = verdict(A, n); y = truth(P[q["from"]])
        if v is not None and v * y >= 0.3: by.setdefault(q["from"], []).append((v * y, n))
    good = {k: x for k, x in P.items() if truth(x) and x["J"] is not None and x["J"] * truth(x) >= 0.2}; kept = {}
    for k, L in by.items():
        x = P[k]; w = set(x["words"]); near = sorted((j for j, z in good.items() if z["task"] != x["task"] and half(z["task"]) == half(x["task"])), key=lambda j: (-len(w & set(good[j]["words"])) / max(1, len(w | set(good[j]["words"]))), j)); seen, pick = set(), []
        for j in near:
            if good[j]["task"] not in seen: seen.add(good[j]["task"]); pick.append(j)
            if len(pick) == NEAR: break
        for v, n in sorted(L, reverse=True)[:PER_PAIR]:
            kept[n] = {**R[n], "own": v, "near": pick}
            rows += [{"id": f"{n}|{j}|{o}", "messages": judge_prompt(D, good[j], o, good[j]["rules"] + [f"- {R[n]['rule']}"])} for j in pick for o in ORDERS]
    json.dump(kept, open(f"{H}/repair.json", "w"), ensure_ascii=False, indent=1); print(len(by), "comparisons repaired by at least one rule;", len(kept), "rules go on"); put("near_in.jsonl", rows)

if STAGE == "select":
    D = load("short2"); P = D["pairs"]; R = json.load(open(f"{H}/repair.json")); A = {r["id"]: r for r in J("near_out.jsonl")}; ok = []
    for n, q in R.items():
        d = [(verdict(A, f"{n}|{j}") or 0) * truth(P[j]) for j in q["near"]]; old = [P[j]["J"] * truth(P[j]) for j in q["near"]]
        if all(v > 0 for v in d): ok.append((q["own"] + sum(d) - sum(old), n))
    out, used = [], set(); bag = lambda s: set(re.findall(r"[a-z]{4,}", s.lower()))
    for s, n in sorted(ok, reverse=True):
        q = R[n]
        if q["from"] in used or any(half(P[q["from"]]["task"]) == half(P[z["from"]]["task"]) and len(bag(q["rule"]) & bag(z["rule"])) / max(1, len(bag(q["rule"]) | bag(z["rule"]))) >= 0.5 for z in out): continue
        used.add(q["from"]); out.append({"name": n, "rule": q["rule"], "from": q["from"], "half": half(P[q["from"]]["task"]), "example": example(P[q["from"]]), "score": round(s, 3)})
    out = [z for h in (True, False) for z in [z for z in out if z["half"] == h][:MOST]]; json.dump(out, open(f"{H}/rules.json", "w"), ensure_ascii=False, indent=1); print(len(ok), "of", len(R), "rules break nothing;", len(out), "kept:", Counter(z["half"] for z in out)); [print("  -", z["rule"]) for z in out]

def usable(mode, x, rules): return [z for z in rules if mode != "short2" or (z["half"] != half(x["task"]) and z["from"].split("|")[0] != x["task"])]
MODES = [m for m in ("short2", "orig", "test") if os.path.exists(f"{H}/pairs_{m}.json")]
if STAGE == "choose":
    rules = json.load(open(f"{H}/rules.json")); rows = []
    for m in MODES:
        D = load(m)
        for k, x in D["pairs"].items():
            U = usable(m, x, rules)
            for o in ORDERS if U else ():
                L = U if o == "old first" else U[::-1]; rows.append({"id": f"{m}|{k}|{o}", "messages": [{"role": "user", "content": x["texts"][o] + "\n\n" + D["CHOOSE"].format(rules="\n".join(f"{i}. {z['rule']}" for i, z in enumerate(L, 1)))}]})
    put("choose_in.jsonl", rows)

def learned(A, m, k, U):
    """The learned rule that most of the four answers name, if at least half of them do."""
    named, answers = Counter(), 0
    for o in ORDERS:
        L = U if o == "old first" else U[::-1]
        for text in A.get(f"{m}|{k}|{o}", {"texts": []})["texts"]:
            line = re.findall(r"(?im)^\W*rules\W*:\W*(.*)$", text)
            if line: named.update([L[n - 1]["name"] for n in dict.fromkeys(int(n) for n in re.findall(r"\d+", line[-1])) if 1 <= n <= len(L)][:2]); answers += 1
    best = [n for n, c in named.most_common(1) if c * 2 >= answers]; return best[0] if best else None
if STAGE == "judge":
    rules = json.load(open(f"{H}/rules.json")); A = {r["id"]: r for r in J("choose_out.jsonl")}; rows, used = [], {}
    for m in MODES:
        D = load(m); used[m] = {}
        for k, x in D["pairs"].items():
            U = usable(m, x, rules); n = learned(A, m, k, U)
            if n: used[m][k] = n
        if m == "test":  # the user's rule: nothing that serves only one or two tasks
            tasks = {n: len({k.split("|")[0] for k, z in used[m].items() if z == n}) for n in set(used[m].values())}; used[m] = {k: n for k, n in used[m].items() if tasks[n] >= 3}; print("test: learned rules chosen for how many tasks:", tasks)
        by = {z["name"]: z for z in rules}
        for k, n in used[m].items(): rows += [{"id": f"{m}|{k}|{o}", "messages": judge_prompt(D, D["pairs"][k], o, D["pairs"][k]["rules"] + [f"- {by[n]['rule']} Example: {by[n]['example']}"])} for o in ORDERS]
        print(m, "learned rule chosen for", len(used[m]), "of", len(D["pairs"]), "comparisons")
    json.dump(used, open(f"{H}/used.json", "w"), indent=1); put("judge_in.jsonl", rows)

if STAGE == "score":
    A = {r["id"]: r for r in J("judge_out.jsonl")}; used = json.load(open(f"{H}/used.json")); tags = dict(zip(("short2", "orig", "test"), REST)); C_ = f"{NB}/cache"; OUT = os.environ.get("OUT339", C_); S = {}
    for m, tag in tags.items():
        D = load(m)["pairs"]; E = {}; changed = []
        for k, x in D.items():
            v = verdict(A, f"{m}|{k}") if k in used[m] else None; E[x["task"], x["new"], x["old"]] = x["J"] if v is None else v; S[m, k] = (x["J"], x["J"] if v is None else v)
            if v is not None and x["J"] is not None and (v > 0) != (x["J"] > 0): changed.append((x["task"][5:], round(x["J"], 2), round(v, 2), {1: "other right", -1: "answer right", 0: "?"}[truth(x)] if m != "test" else "", used[m][k]))
        f = f"{C_}/comp_{m}{tag}.json"
        if os.path.exists(f):
            comp = json.load(open(f)); n = 0
            for k, c in comp.items():
                e = E.get((k.split("|")[0], c["new"], c["old"]))
                if e is not None: c["learned"] = e; n += 1
            q = f"{OUT}/comp_{m}{tag}l.json"; json.dump(comp, open(q + ".new", "w")); os.replace(q + ".new", q); du = f"{C_}/duels_{m}{tag}.json"; open(f"{OUT}/duels_{m}{tag}l.json", "w").write(open(du).read() if os.path.exists(du) else "{}"); print(m, f"signal stored for {n} of {len(comp)} comparisons as tag {tag}l")
        print(m, "comparisons whose verdict turned:", len(changed), changed[:60])
    BE = {"MBPP/" + t for t in re.search(r'BEHIND = \{"MBPP/" \+ t for t in "([\d ]+)"', open(f"{O}/e257/make257.py").read())[1].split()}; KEPT = set(json.load(open(f"{O}/e308/kept308.json"))); FORM_KEPT = set(json.load(open(os.environ.get("KEPT339", f"{O}/e308/kept308_form.json"))))
    def auc(m, i, keep):
        D = load(m)["pairs"]; a = [S[m, k][i] for k, x in D.items() if keep(x) and truth(x) > 0 and S[m, k][i] is not None]; b = [S[m, k][i] for k, x in D.items() if keep(x) and truth(x) < 0 and S[m, k][i] is not None]
        return (sum((p > q) + (p == q) / 2 for p in a for q in b) / (len(a) * len(b)) if a and b else float("nan")), len(a), len(b)
    for name, m, keep in (("practice set, filtered", "short2", lambda x: x["task"] in FORM_KEPT), ("  half 1", "short2", lambda x: x["task"] in FORM_KEPT and half(x["task"])), ("  half 2", "short2", lambda x: x["task"] in FORM_KEPT and not half(x["task"])), ("practice set, kept sentences", "short2", lambda x: x["task"] in KEPT), ("  half 1", "short2", lambda x: x["task"] in KEPT and half(x["task"])), ("  half 2", "short2", lambda x: x["task"] in KEPT and not half(x["task"])), ("train/dev", "orig", lambda x: True), ("train/dev without rule tasks", "orig", lambda x: x["task"] not in BE)):
        if m in tags and os.path.exists(f"{H}/pairs_{m}.json"): x, y = auc(m, 0, keep), auc(m, 1, keep); print(f"{name:32} separation J {x[0]:.3f} -> with learned rules {y[0]:.3f}   (other right {x[1]}, answer right {x[2]})")
