"""E352: the judge compares two results on easier calls. Papers: S* (2502.14382) writes inputs that tell two programs apart and lets a model compare the results. Here the calls are written by Qwen3.5-9B for every pair of results ("differ for the same reason,
but as easy as possible to work out in the head"), the programs behind both results run on them, and the judge gets the usual question with the two easiest calls on which each side agrees with itself and the two sides differ.
Usage: run352.py MODE calls   -> calls_in_MODE.jsonl (prompts for the writer)
       run352.py MODE judge   -> reads calls_out.jsonl, runs the programs, writes judge_in_MODE.jsonl and pairs_MODE.json (the calls and results that the judge sees)
MODE test, orig, style, short2. Env SRC352: source with the judge text (default: version 92 with the text of E326), JUDGE: "facts" or "old" (name of the output), DIR352: other folder for the data (tests). Generative AI usage: written with Claude."""
import json, os, runpy, sys, time
HOME = os.path.dirname(os.path.abspath(__file__)); H = os.environ.get("DIR352", HOME); MODE, STAGE = sys.argv[1:3]; NB = f"{HOME}/../v89nb"; SRC = os.environ.get("SRC352", "cache/nb92_src_nf.py"); NAME = os.environ.get("JUDGE", "facts")
os.environ.update(TAG=f"_e352{NAME[0]}", SRC=SRC, OPENBLAS_NUM_THREADS="1"); sys.argv = ["collect89.py", MODE]; t0 = time.time(); os.chdir(NB); sys.path.insert(0, NB)
g = runpy.run_path(f"{NB}/collect89.py", run_name="__main__")["g"]; exec(compile(open(f"{HOME}/step352.py").read(), "step352", "exec"), g); P, CH, OWN = g["PAIRS"], g["CHOSEN"], g["OWN_WORDING"]; print(f"{MODE}: {len(P)} comparisons, {time.time() - t0:.0f} s", flush=True)
J = lambda p: [json.loads(l) for l in open(p)] if os.path.exists(p) else []
if STAGE == "calls":
    open(f"{H}/calls_in_{MODE}.jsonl", "w").write("".join(json.dumps({"id": f"{MODE}|{k}", "messages": g["easier_prompt"](p)}) + "\n" for k, p in P.items()))
else:
    T = {r["id"]: r["texts"] for r in J(f"{H}/calls_out.jsonl")}; by = {}
    for k, p in P.items(): by.setdefault(p["row"]["task_id"], []).append((k, p))
    CALLS = {t: g["written_calls"](L[0][1]["row"], [x for k, _ in L for x in T.get(f"{MODE}|{k}", [])]) for t, L in by.items()}
    todo = [(p["row"], c, CALLS[t]) for t, L in by.items() if CALLS[t] for c in dict.fromkeys(c for _, p in L for s in ("old", "new") for c in g["side_programs"](p["codes"][s])) for p in [L[0][1]]]
    print(f"{sum(map(len, CALLS.values()))} calls for {len(CALLS)} tasks, {sum(not c for c in CALLS.values())} tasks without; {len(todo)} programs to run", flush=True)
    ran = {(r["task_id"], c): o for (r, c, calls), o in zip(todo, g["sandbox_pool"].map(lambda x: g["call_forms"](*x), todo))}; print(f"programs done, {time.time() - t0:.0f} s", flush=True)
    E = {k: g["easier_pair"](p, CALLS[t], ran) for t, L in by.items() if CALLS[t] for k, p in L}; E = {k: e for k, e in E.items() if e["old"]}
    with open(f"{H}/judge_in_{MODE}_{NAME}.jsonl", "w") as f:
        for k, e in sorted(E.items(), key=lambda x: x[0].split("|")[0] in OWN):  # exact descriptions first
            rules = CH[k] if k.split("|")[0] in OWN else []  # short descriptions: with the chosen rules if there are any; exact ones: without rules
            for o in g["ORDERS2"]: f.write(json.dumps({"id": f"{MODE}|{k}|{o}", "messages": g["compare_prompt"](e, o, rules)}) + "\n")
    json.dump({k: {x: e[x] for x in ("old", "new", "same_way", "found")} | {"calls": e["row"]["inputs"]} for k, e in E.items()}, open(f"{H}/pairs_{MODE}.json", "w"), ensure_ascii=False)
    n = lambda own: (sum((k.split("|")[0] in OWN) == own for k in E), sum((k.split("|")[0] in OWN) == own for k in P)); print(f"comparisons with an easier call: exact {n(False)[0]} of {n(False)[1]}, short {n(True)[0]} of {n(True)[1]}; two calls: {sum(len(e['old']) == 2 for e in E.values())}; first call differs in the same way as a given one: {sum(e['same_way'][0] for e in E.values())}")
print(f"done, {time.time() - t0:.0f} s")
