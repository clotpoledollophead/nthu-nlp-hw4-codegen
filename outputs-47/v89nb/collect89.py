"""Runs nb89_src.py with the saved answers. Every prompt of the new steps is looked up by its exact text in the experiment files (same model, same settings), so an answer is only reused for the identical prompt; prompts without an
answer are written to todo/MODE_NAME.jsonl under the hash of their text; fill89.sh answers them with the notebook's own workers into store/NAME.jsonl.
MODE test  = the notebook itself: tmp89_test/submission.csv, reuse89/NAME_out.jsonl (the notebook reads them as its own answers).
MODE orig  = the same steps 8-12, unchanged, for the 128 labelled train/dev tasks with their own sentences (all of them count as own wording; a task is never its own example).
MODE style = the same for these tasks with the exact sentences of the validation set (all of them count as exact).
MODE short2 = the 344 exact test descriptions turned back into short sentences (E308, practice set; its label is version 89's own answer for the exact description).
MODE exact2 = exact sentences that Qwen3-8B wrote for programs whose results are known (E350, practice set; its label is the program's result; all of them count as exact).
MODE pairs2 = one comparison for each of these sentences: the results of the program behind it against the most frequent other results (E350, third version, pairs350.py).
Every mode writes the single signals of all comparisons to cache/comp_MODE.json and the comparisons between rivals to cache/duels_MODE.json (scored by score89.py). Usage: collect89.py [MODE] [strict]    strict = stop if any answer is missing. Env SRC and TAG: collect for another version of the source (own todo, tmp and comp files). Written with Claude."""
import csv, hashlib, json, os, re, shutil, sys, time
from pathlib import Path
MODE = next((a for a in sys.argv[1:] if a in ("test", "orig", "style", "short2", "exact2", "pairs2")), "test"); LAB = MODE != "test"; H = Path(__file__).resolve().parent; O = H.parent; R = O.parent; TAG = os.environ.get("TAG", ""); SRC = H / os.environ.get("SRC", "nb89_src.py"); T = H / f"tmp89_{MODE}{TAG}"; T.mkdir(exist_ok=True); (H / f"todo{TAG}").mkdir(exist_ok=True)  # TAG and SRC: another version of the source, kept apart
J = lambda p: [json.loads(l) for l in open(p)] if Path(p).exists() else []; csv.field_size_limit(10**9)
[f.unlink() for f in T.glob("*")]; [shutil.copyfile(f, T / f.name) for f in (O / "v88nb/reuse88").glob("*") if not f.name.startswith("picks")]; (T / "wording_out.json").write_text((H / "reuse89/wording_out.json").read_text())
flip = lambda p: {"a": p["b"], "b": p["a"], "both": p["neither"], "neither": p["both"]}  # E254's files say which result is wrong, the notebook which one is correct
SOURCES = {"plain": [("e233/raw_in", "e233/raw_7b", 0)], "plain_qwen35": [("e233/raw_test_own_in", "e233/raw_test_q35", 0), ("e233/raw_in", "e233/raw_q35", 0)], "plain_qwen3": [("e233/raw_test_own_in", "e233/raw_test_q3", 0), ("e233/raw_in", "e233/raw_q3", 0)],
           "choose": [("e268/choose_in", "e268/choose_q35", 0), ("e281/choose_in", "e281/choose_q35", 0)],
           "with_rules": [(f"{e}/j_in_{p}", f"{e}/{n}_{p}", 1) for e, n in (("e268", "j268"), ("e281", "j281")) for p in ("test", "lab")], "without_rules": [(f"{e}/j_in_{p}", f"{e}/{n}_{p}", 1) for e, n in (("e280", "free"), ("e281", "j281")) for p in ("test", "lab")],
           "think": [("e268/t_in", "e268/t_q35", 0)], "hand_qwen3_think": [("e303/in303", "e303/out_q3", 0)], "hand_qwen35_think": [("e303/in303", "e303/out_q35", 0)], "rival_choose": [("e264/b_choose_in", "e264/b_choose_q35", 0)], "rival_think": [("e264/b_in", "e264/b_q35", 0)],
           "direct_think": [(f"e292/in_{a}", f"e292/out_{a}.{i}", 0) for a in ("test", "lab") for i in (0, 1)], "direct_coder": [(f"e292/in_{a}", f"e292/out_{a}.7b", 0) for a in ("test", "lab")], "longer_think": [("e294/in_test", "e294/out_test.0", 0), ("e294/in_test", "e294/out_test.1", 0), ("e294/in_lab", "e294/out_lab.0", 0)],
           "readings_think": [("e297/in_test", "e297/raw_test.0", 0), ("e297/in_test", "e297/raw_test.1", 0), ("e297/in_lab", "e297/raw_lab", 0)], "names_think": [(f"e315/in_{a}", f"e315/raw_{a}.q35", 0) for a in ("test", "lab")], "names_coder": [(f"e315/in_{a}", f"e315/raw_{a}.7b", 0) for a in ("test", "lab")], "guided_think": [(f"e317/in_{a}", f"e317/out_{a}", 0) for a in ("test", "lab")], "nocalls_coder": [("e324/in_nocalls", "e324/raw_nocalls", 0)], "cpp_coder": [("e324/in_cpp", "e324/raw_cpp", 0)], "types_coder": [("e328/in_types", "e328/raw_types", 0)], "namescpp_coder": [("e328/in_namescpp", "e328/raw_namescpp", 0)]}  # var17.py
SOURCES.update({f"plain_{k}": [(f"{e}/in_{k}", f"{e}/raw_{k}", 0)] for e, ks in (("e368", ("header", "page", "recite")), ("e370", ("middle", "cpp"))) for k in ks})  # E368, E370 (var72.py)
SOURCES.update({"exact_think": [("val63/rw_in", "val63/rw_out", 0)], "shorten": [("e308/in308", "e308/out308", 0)]})  # examples of both wordings (var84.py)
STRENGTH = (O / "e329/strength.txt").read_text().strip() if (O / "e329/strength.txt").exists() else ""  # E329: programs in which the description counts more
SOURCES.update({f"more_{m}_{seed}_think": [("e359/in_exact", f"e359/out_exact_{q}.{x}", 0)] for m, q in (("qwen3", "q3"), ("qwen35", "q35")) for seed, x in ((2027, "a"), (2028, "b"))})  # E359, step 8d (var66.py)
SOURCES["anchor_coder"] = [("e329/in_messages", f"e329/out_{a}.{STRENGTH}", 0) for a in ("test", "lab")] if STRENGTH else []
text = lambda r: json.dumps(r["messages"]) + ("\0" + r["text"] if "text" in r else "") if "messages" in r else (r["prefix"] if "prefix" in r else r["text"]) + "\0" + r.get("target", "")
mark = lambda r: hashlib.sha1(text(r).encode()).hexdigest()[:20]
def known(name):
    """{hash of the prompt: answer} from the experiment files and from the notebook's own workers."""
    D = {}; name = {"choose_first": "choose"}.get(name, name)  # the first choice of rules (var17.py, part "rules") asks the same prompts
    for a, b, f in SOURCES.get(name, []):
        A = {r["id"]: r for r in J(O / f"{b}.jsonl")}
        for r in J(O / f"{a}.jsonl"):
            if r["id"] in A: x = A[r["id"]]; D.setdefault(mark(r), {k: ([flip(p) for p in x["p"]] if k == "p" and f else x[k]) for k in ("texts", "p", "ll", "cut") if k in x and not (name.endswith("think") and k == "p")})
    for s in ("", "_a", "_b"):
        for r in J(H / f"store/{name}{s}.jsonl"): D[r["id"]] = {k: v for k, v in r.items() if k != "id"}
    for f in sorted((H / "store").glob(f"{name}@*.jsonl")):  # answers for other versions of the source (other89.sh)
        for r in J(f): D.setdefault(r["id"], {k: v for k, v in r.items() if k != "id"})
    for f in filter(None, os.environ.get("FIN", "").split(",")):  # E334: comparison answers that were continued until their verdict take the place of the cut ones
        for r in J(O / f): D.update({r["id"]: {k: v for k, v in r.items() if k != "id"}} if r["id"] in D else {})
    return D
MISSING, ASKED = {}, {}
def collect(name, kind, prompts, model=None, n=2, limits={}):
    form = {"plain": lambda x: {"prefix": x}, "long plain": lambda x: {"prefix": x}, "reverse": lambda x: {"prefix": x[0], "target": x[1]}, "choices": lambda x: {"messages": x[0], "text": x[1]}}.get(kind, lambda x: {"messages": x}); f = T / f"{name}_out.jsonl"
    old = {r["id"]: r for r in J(f)} if name == "plain" and not LAB else {}; D = {} if old or (name == "plain" and MODE == "pairs2") else known(name); out, todo = {}, {}  # pairs2: only the two given results are compared, no other rivals
    for i, x in prompts.items():
        r = old.get(i) or D.get(mark(form(x)))
        if r: out[i] = {**r, "id": i}
        else: todo[mark(form(x))] = {"id": mark(form(x)), **form(x), **({"n": n, **limits.get(i, {})} if kind == "think" else {})}; out[i] = {"id": i, "none": 1, "texts": [""] * (40 if kind in ("plain", "long plain", "programs") else n), "p": {"a": 0, "b": 0} if kind == "choices" else [{"a": 0, "b": 0, "both": 0, "neither": 0}] * 2, "ll": 0.0, "cut": [False] * 2}
    if name in os.environ.get("DUMP", "").split(","): (H / f"cache/dump_{name}_{MODE}{TAG}.jsonl").write_text("".join(json.dumps({"key": i, "id": mark(form(x)), **form(x), **{k: out[i][k] for k in ("texts", "p") if k in out[i]}}) + "\n" for i, x in prompts.items() if "none" not in out[i]))  # all prompts with their answers (E334)
    if name == "think": (H / f"cache/think_all_{MODE}{TAG}.jsonl").write_text("".join(json.dumps({"id": mark(form(x)), **form(x), "n": n}) + "\n" for x in prompts.values())); ASKED.update({i: mark(form(x)) for i, x in prompts.items()})  # for other judges (E284)
    if name == "reverse" and TAG: f2 = H / f"cache/reverse_ids{TAG}.json"; D2 = json.load(open(f2)) if f2.exists() else {}; D2[MODE] = {i: mark(form(x)) for i, x in prompts.items()}; f2.write_text(json.dumps(D2))
    bad = sum("none" in r for r in out.values()); print(f"{name}: {len(prompts) - bad} of {len(prompts)} answers known", flush=True); MISSING[name] = bad
    if not old and not LAB and (not TAG or os.environ.get("REUSE")): (H / os.environ.get("REUSE", "reuse89") / f"{name}_out.jsonl").write_text("".join(json.dumps(r) + "\n" for r in out.values() if "none" not in r))
    t = H / f"todo{TAG}/{MODE}_{name}.jsonl"; t.write_text("".join(json.dumps(r) + "\n" for r in todo.values())) if todo else t.unlink(missing_ok=True)
    assert not (todo and "strict" in sys.argv), name; return out
os.environ.update(HW4_SKIP_INSTALL="1", HW4_DATA_DIR=str(R / "data"), HW4_OUTPUT_DIR=str(T), HF_HUB_OFFLINE="1", CUDA_VISIBLE_DEVICES=""); os.environ.pop("HW4_REUSE_DIR", None); g = {"__name__": "nb", "POOL_FILE": str(H / "cache/pool302.json"), "POOL_FROM_FILE": LAB}
store = lambda name: H / f"cache/{name}_{MODE}.json"; load = lambda p: json.load(open(p)) if p.exists() else {}; TC = load(store("typed")); RC = load(store("runs")); n0 = len(TC), len(RC); cells = [c for c in re.split(r"(?m)^# %%", SRC.read_text())[1:] if not c.startswith(" [markdown]")]; t0 = time.time()
PATCH = [("run_compare", lambda f: collect), ("run_qwen", lambda f: lambda name, model, prompts, extra_context, required=True: collect(name, "think", {i: m for i, m, *_ in prompts}, n=max([p[2] for p in prompts], default=2), limits={p[0]: p[3] for p in prompts if len(p) > 3}) if name.endswith("think") else f(name, model, prompts, extra_context, required))]  # replaced as soon as they are defined
def cached(f):
    def python_form(row, code, i):
        k = f"{row['task_id']}|{i}|{code}"
        if k not in TC: TC[k] = f(row, code, i)
        return TC[k]
    return python_form
PATCH.append(("python_form", cached))
PATCH.append(("run_anchored", lambda f: lambda name, prompts: collect(name, "programs", {i: full for i, (full, bare) in prompts.items()})))
for i, c in enumerate(cells):
    parts = [c]
    for name, make in PATCH:  # split the cell behind the function, so that the replacement is in place when the rest of the cell runs
        new = []
        for p in parts:
            m = re.search(rf"(?ms)^def {name}\(.*?\n(?=\S)", p) if isinstance(p, str) else None
            new += [p[:m.end()], (name, make), p[m.end():]] if m else [p]
        parts = new
    for p in parts:
        if isinstance(p, tuple): g[p[0]] = p[1](g[p[0]])
        else: exec(compile(p, f"cell{i}", "exec"), g)
    if "def run_codes(" in c: g["executed"].update({(t, x): o for p in (O / "v85nb/cache").glob("*.jsonl") for t, x, o, *_ in J(p)}); g["executed"].update({tuple(k.split("\0", 1)): o for k, o in RC.items()}); base = set(g["executed"])
    if "OWN_WORDING = {" in c and LAB:
        L = json.load(open(H / "cache/lab89.json"))[MODE]; ROW = {r["task_id"]: r for r in g["TRAIN"] + g["DEV"] + g["TEST"]}; [g["executed"].pop(k) for k in list(g["executed"]) if k[0] in L]; g["executed"].update({tuple(k.split("\0", 1)): o for k, o in {**load(H / "cache/lab_runs.json"), **RC}.items()}); base = set(g["executed"])
        g["TEST"] = [dict(ROW[t], prompt=m["prompt"]) for t, m in L.items()]; g["OWN_WORDING"] = set(L) if MODE in ("orig", "short2") else set(); g["FINAL"] = {t: ("", m["answer"] or []) for t, m in L.items()}
        for name, n in (("CODER_CODES", "c7"), ("QWEN3_CODES", "q3"), ("QWEN3_FIRST", "q3first"), ("QWEN35_CODES", "q35")): g[name] = {t: m[n] for t, m in L.items()}
        if "CUT" in g: g["CUT"] = g["Counter"]({json.loads(l)["id"].split("|")[1]: 4 for l in open(O / "e294/in_lab.jsonl")} if MODE == "style" else {})  # var17.py, part "longer": the labelled tasks with at least four cut answers (make294.py)
    if "OWN_WORDING = {" in c and (os.environ.get("CHECKS") or os.environ.get("CHECKS7")):  # new programs as sources of rivals; files separated by commas, ids C|MODE|TASK or MODE|TASK; one source per folder (experiment) and model
        rows = {r["task_id"]: r for r in g["TEST"]}  # CHECKS: reasoning programs, every one counts; CHECKS7: 40 programs of the 7B per experiment, a result needs a tenth of them
        g["PLAIN_EXACT_TASKS"] = {k.split("|")[0] for k in json.load(open(H / f"cache/comp_{MODE}_v.json"))} if any((H / "store").glob("plain_exact_qwen3@*.jsonl")) else set()  # E295
        for env, name in (("CHECKS", "NEW_REASONING"), ("CHECKS7", "NEW_CODER")):
            A = {}
            for p in filter(None, os.environ.get(env, "").split(",")):
                source = p.split("/")[0] + (" q3" if p.endswith("q3") else "")
                for r in J(O / f"{p}.jsonl"):
                    a = r["id"].split("|"); a = a[1:] if a[0] == "C" else a
                    if a[0] == MODE and a[1] in rows: A.setdefault(source, {}).setdefault(a[1], []).extend(r["texts"])
            g[name] = {s: {t: [x for x in (g["clean_code"](y, rows[t]) for y in v) if x] for t, v in D.items()} for s, D in A.items()}
            for s, D in g[name].items(): print(f"new programs ({env}, {s}):", len(D), "tasks,", sum(map(len, D.values())), "programs", flush=True)
    print(f"[cell {i} done, {time.time() - t0:.0f} s]", flush=True)
RC.update({"\0".join(k): o for k, o in g["executed"].items() if k not in base})
def keep(name, D):
    """Adds the new entries to a shared cache file. Other versions may read or write it at the same time, so the new file takes the place of the old one in one step."""
    f = store(name); new = f.with_name(f"{f.name}.{os.getpid()}"); new.write_text(json.dumps({**load(f), **D})); os.replace(new, f)
if len(TC) > n0[0]: keep("typed", TC)
if len(RC) > n0[1]: keep("runs", RC)
[shutil.copyfile(T / f"{w}_worker.py", H / f"store/{w}_worker.py") for w in ("compare", "qwen") if MODE == "test" and not TAG]; print("missing:", {k: v for k, v in MISSING.items() if v}); key, E, P = g["answer_key"], g["EVIDENCE"], g["PAIRS"]; C = {}  # E: only the rivals that are still possible
votes = lambda row, k: sum(w * (key(o) == k) for name, w in (("CODER_CODES", 1), ("QWEN3_CODES", 10), ("QWEN35_CODES", 10)) for o in g["run_codes"](row, g[name][row["task_id"]]) if o) / 120  # share of the votes of step 5 (E285)
def by(row, new, old):
    """Difference of the two results' shares among the programs of every single source (E309): the 7B's chat answers, the two reasoning models, and, for short descriptions, the plain completions of the other two models."""
    t = row["task_id"]; S = {"c7": g["CODER_CODES"][t], "q3": g["QWEN3_CODES"][t], "q35": g["QWEN35_CODES"][t], **{{"qwen35": "p35", "qwen3": "p3"}[n]: codes[t] for n, codes in g.get("OTHER_PLAIN", {}).items() if t in codes}}; D = {n: g["shares"](g["run_codes"](row, codes)) for n, codes in S.items()}
    return {n: round(d.get(new, 0) - d.get(old, 0), 4) for n, d in D.items()}
UNDECIDED = "0 if an answer names none" in (g["picked"].__doc__ or "")  # E365 (var68.py): answers without a choice count as 0
def looks(records, k, n):
    """The votes of a slower look: 1 for the other result, -1 for the answer of step 6."""
    votes = []
    for o in g["ORDERS2"]:
        if isinstance(records[f"{k}|{o}|{n}"], list): votes += [x if o == "old first" else -x for x in records[f"{k}|{o}|{n}"]]; continue  # E366 (var69.py): votes from -1 (A) to 1 (B)
        for text in records[f"{k}|{o}|{n}"]["texts"]:
            l = re.findall(r"(?i)answer\W{0,6}(?:result\W{0,3})?([AB])\b", text)
            if l or UNDECIDED: votes.append(0 if not l else 1 if (l[-1].upper() == "B") == (o == "old first") else -1)
    return votes
for k, p in P.items():
    t = k.split("|")[0]; pl = g["shares"](g["run_codes"](p["row"], g["PLAIN_CODES"][t])); th = {}; old_ = key(g["FINAL"][t][1]); one = pl.get(p["key"], 0) - pl.get(old_, 0)
    more = [(d.get(p["key"], 0) - d.get(old_, 0)) for d in (g["shares"](g["run_codes"](p["row"], codes)) for codes in g.get("RECALLED", {}).get(t, []))]  # var72.py: the other five prompt forms; "plain" is then the mean over all six
    if k in g["CLOSE"]:
        for n, rules in enumerate(g["rule_sets"](k)):
            th["rules" if rules else "none"] = looks(g["LOOKS"], k, n)
    C[k] = {"by": by(p["row"], p["key"], key(g["FINAL"][t][1])), "own": t in g["OWN_WORDING"], **({"agreed": True} if t in g.get("AGREED", {}) else {}), "votes": votes(p["row"], p["key"]) - votes(p["row"], key(g["FINAL"][t][1])), "chosen": g["CHOSEN"][k], "with": g["verdict"](g["WITH_RULES"], k) if g["CHOSEN"][k] else None, "without": g["verdict"](g["WITHOUT"], k) if f"{k}|old first" in g["WITHOUT"] else None, "plain": (one + sum(more)) / (1 + len(more)), **({"plain_first": one} if more else {}), **({x: g[y].get(k) for x, y in (("inputs35", "INPUTS35"), ("inputs7", "INPUTS7"))} if "INPUTS35" in g else {}),
            "reverse": g["REVERSE"].get(k), **({"shots": g["verdict"](g["WITH_SHOTS"], k)} if f"{k}|old first" in g.get("WITH_SHOTS", {}) else {}), **({"au_code": g["verdict"](g["AU_CODE"], k), "au_room": g["verdict"](g["AU_ROOM"], k), "au_think": g["picked"](g["AU_THINK"], k, 1)} if f"{k}|old first" in g.get("AU_CODE", {}) else {}), **({"tp": g["picked"](g["SHOT_LOOKS"], k, 1)} if k in g.get("SHOT_CLOSE", ()) else {}), **({"hand": g["hand_signal"](k), "by_hand": p.get("answers")} if "hand_signal" in g else {}), **({"hidden_with": g["verdict"](g["HIDDEN_WITH"], k) if g["CHOSEN"][k] else None, "hidden_without": g["verdict"](g["HIDDEN_WITHOUT"], k)} if k in g.get("HIDDEN_PAIRS", {}) else {}), "think": th, "asked": {i.split("|", 2)[2]: h for i, h in ASKED.items() if i.startswith(k + "|")}, "evidence": E.get(k), "new": p["key"], "old": key(g["FINAL"][t][1]), "outputs": p["outputs"], "show": [[p["old"][i], p["new"][i]] for i in list(p["old"])[:2]]}
for k in g.get("UNSURE", []):  # E363: the closest decisions were asked again (var65.py, one reading; var67.py, every reading of the pair): four more answers per order next to the first two; "first": the signals before
    c = C[k]; c["first"] = {"with": c["with"], "without": c["without"], "think": {n: list(v) for n, v in c["think"].items()}}
    for n, rules in enumerate(g["rule_sets"](k)):
        w = "with" if rules else "without"; c[w] = (c[w] + 2 * g["verdict"](g["MORE"], k if f"{k}|old first" in g["MORE"] else f"{k}|{n}")) / 3
        if k in g["STILL"]: c["think"].setdefault("rules" if rules else "none", []).extend(looks(g["MORE_LOOKS"], k, n))
if g.get("SECOND_PAIRS"):  # E387 (var76.py): the new answers against the remaining results
    (H / f"cache/round2_{MODE}{TAG}.json").write_text(json.dumps({k: {"signals": g["SIGNALS"][k], "sum": g["decision"](k), "possible": bool(g["possible"](k)), "present": p["present"], "new": p["key"], "chosen": g["CHOSEN"][k], "won": k in g["SECOND"].values(), "show": [[p["old"][i], p["new"][i]] for i in list(p["old"])[:3]]} for k, p in g["SECOND_PAIRS"].items()}))
if "NEUTRAL" in g: (H / f"cache/neutral_{MODE}{TAG}.json").write_text(json.dumps({t: r["prompt"] for t, r in g["NEUTRAL"].items() if r}))  # E315: the headers that the model wrote
U = {}
for k, p in g.get("DUELS", {}).items():  # sources with comparisons between rivals: two rivals of a task; votes: 1 for the second one
    a, b = k.split("~"); v = [1 if (l[-1].upper() == "B") == (o == "old first") else -1 for o in g["ORDERS2"] for x in g["DUEL_LOOKS"][f"{k}|{o}|0"]["texts"] if (l := re.findall(r"(?i)answer\W{0,6}(?:result\W{0,3})?([AB])\b", x))]
    U[k] = {"pair": [a, a.split("|")[0] + "|" + b], "rules": g["chosen_rules"](g["DUEL_CHOICES"], k), "votes": v, "show": [[p["old"][i], p["new"][i]] for i in list(p["old"])[:2]]}
json.dump(U, open(H / f"cache/duels_{MODE}{TAG}.json", "w")); json.dump(C, open(H / f"cache/comp_{MODE}{TAG}.json", "w")); json.dump({r["task_id"]: r["task_id"] in g["OWN_WORDING"] for r in g["TEST"]}, open(H / "own89.json", "w")) if not LAB and not TAG else None; print(len(g["changed"]), "answers replaced:", " ".join(sorted((t[5:] for t in g["changed"]), key=int)))
if LAB:
    ok = lambda A: {t for t, m in L.items() if A.get(t) and key(A[t]) == key(m["ref"])}; a, b = ok({t: m["answer"] for t, m in L.items()}), ok(g["ANSWERS"]); print(f"{MODE}: V87 {len(a)} -> {len(b)} of {len(L)} | better {' '.join(sorted(t[5:] for t in b - a))} | worse {' '.join(sorted(t[5:] for t in a - b))}")
