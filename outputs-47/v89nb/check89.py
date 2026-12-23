"""Runs the code cells of nb89_src.py with the saved answers and compares prompts and pairs with the experiment files. Usage: check89.py [full]: without "full" it stops before the rule choice is read. Written with Claude."""
import json, os, re, shutil, sys, time
from pathlib import Path
H = Path(__file__).resolve().parent; O = H.parent; R = O.parent; T = H / "tmp89"; T.mkdir(exist_ok=True); FULL = "full" in sys.argv; J = lambda p: [json.loads(l) for l in open(p)]
[f.unlink() for f in T.glob("*")]; [shutil.copyfile(f, T / f.name) for d in (O / "v88nb/reuse88", H / "reuse89") for f in d.glob("*") if not f.name.startswith("picks")]
lm = json.load(open(O / "e247/split247lm.json")); lab_ids = [json.loads(l)["task_id"] for n in ("train", "dev") for l in open(R / f"data/{n}.jsonl", encoding="utf-8-sig") if l.strip()]
if not (T / "wording_out.json").exists(): (T / "wording_out.json").write_text(json.dumps({**{t: {"own": [lm["cut"]], "test": [0.0]} for t in lab_ids}, **{t: {"own": [v], "test": [0.0]} for t, v in lm["test"].items()}}))  # E247's scores; the border is E247's
for m in ("q35", "q3"):  # plain completions of the other two models for the short wording (empty until their run has finished)
    f = O / f"e233/raw_test_{m}.jsonl"; X = {r["id"].split("|")[-1]: r["texts"] for r in J(f)} if f.exists() else {}; own = [t for t, v in lm["test"].items() if v >= lm["cut"]]; print(f"plain completions of {m}: {sum(t in X for t in own)} of {len(own)}")
    (T / f"plain_{ {'q35': 'qwen35', 'q3': 'qwen3'}[m] }_out.jsonl").write_text("".join(json.dumps({"id": t, "texts": X.get(t, [""] * 40)}) + "\n" for t in own))
os.environ.update(HW4_SKIP_INSTALL="1", HW4_DATA_DIR=str(R / "data"), HW4_OUTPUT_DIR=str(T), HF_HUB_OFFLINE="1", CUDA_VISIBLE_DEVICES=""); os.environ.pop("HW4_REUSE_DIR", None); g = {"__name__": "nb"}
cells = [c for c in re.split(r"(?m)^# %%", (H / "nb89_src.py").read_text())[1:] if not c.startswith(" [markdown]")]; t0 = time.time()
for i, c in enumerate(cells):
    stop = "CHOICES = run_compare(" in c and not FULL; part = c[:c.index("CHOICES = run_compare(")] if stop else c
    exec(compile(part, f"cell{i}", "exec"), g); print(f"[cell {i} done, {time.time() - t0:.0f} s]", flush=True)
    if "def run_codes(" in c: g["executed"].update({(t, x): o for p in (O / "v85nb/cache").glob("*.jsonl") for t, x, o, *_ in J(p)}); print("results known before:", len(g["executed"]))
    if stop: break
ok = lambda name, good, more="": print(("OK   " if good else "WRONG"), name, more); key = g["answer_key"]
ok("own wording", g["OWN_WORDING"] == {t for t, v in lm["test"].items() if v >= lm["cut"]}, len(g["OWN_WORDING"]))
P9 = {k: v for p in ("test_rw", "test_all") for k, v in json.load(open(O / f"e242/{p}.jsonl.pairs.json")).items() if lm["test"][k.split("|")[1]] < lm["cut"]}; T9 = json.load(open(O / "e258/typed258.json"))
mine = {(k.split("|")[0], p["key"]): k for k, p in g["PAIRS"].items() if k.split("|")[0] not in g["OWN_WORDING"]}; theirs = {(k.split("|")[1], key(v["other"])): k for k, v in P9.items() if k in T9}
print("pairs, exact wording:", len(mine), "here,", len(theirs), "in the experiments; only here", len(set(mine) - set(theirs)), "only there", len(set(theirs) - set(mine))); print("  only here:", " ".join(f"{t[5:]}" for t, _ in sorted(set(mine) - set(theirs)))[:600]); print("  only there:", " ".join(f"{theirs[x].split('|', 1)[1][5:]}" for x in sorted(set(theirs) - set(mine)))[:600])
both = set(mine) & set(theirs); CI = {r["id"]: r["messages"] for r in J(O / "e268/choose_in.jsonl")}; JI = {r["id"]: r["messages"] for r in J(O / "e268/j_in_test.jsonl")}; FI = {r["id"]: r["messages"] for r in J(O / "e280/j_in_test.jsonl")}; CH = json.load(open(O / "e268/cards268.json")); name = {"old first": "vo", "new first": "ov"}
def compare(title, want, make):
    bad = []; n = 0
    for x in both:
        k = theirs[x]
        for o, s in name.items():
            if f"{k}|{s}" in want: n += 1; m = make(g["PAIRS"][mine[x]], o, k); m != want[f"{k}|{s}"] and bad.append((f"{k}|{s}", m, want[f"{k}|{s}"]))
    ok(f"{title}: {n} prompts", not bad, f"different: {len(bad)}")
    if bad:
        i, a, b = bad[0]; a, b = a[0]["content"], b[0]["content"]; p = next((p for p, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b))); print("   first:", i, "at", p, repr(a[max(p - 80, 0):p + 120]), "\n   wanted", repr(b[max(p - 80, 0):p + 120])); print("   tasks:", " ".join(sorted({x[0].split('|')[1][5:] for x in bad}, key=int))[:400])
compare("rule choice", CI, lambda p, o, k: g["choose_prompt"](p, o)); compare("comparison with rules", JI, lambda p, o, k: g["compare_prompt"](p, o, CH[k])); compare("comparison without rules", FI, lambda p, o, k: g["compare_prompt"](p, o, []))
