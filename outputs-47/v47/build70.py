"""V70 = V69 + rules70 (JSON set order for "return distinct X") + clarify70 level 70 (652, 218); V71 = V70 + level 71 (838,
899, 907). Same three models as V69 (7B, Qwen3-8B, Qwen3.5-9B). Only the tasks whose prompt changed are generated again, once
for both versions (the V70 wording is the same at level 71); everything else is V69's saved generations. Stages:
  ids      (HW4_CLARIFY=71) tasks whose prompt differs from V69's -> new/ids.txt
  prep4    (71) step-4 prompts for both Qwen models -> new/q4_in.jsonl
  prep5    (71) step-5 prompts for the new Qwen3 samples -> new/q5_in.jsonl
  merge V  (V)  DIR of version V: new samples for the tasks V rewords, V69's for the rest
  redo7 V  (V)  step-7 checks again for tasks whose voted program or prompt differs from V69's
V72 = V71 with clearer wording for 838 and 907: the same stages with BASE=../v71 BASELEVEL=71 NEWDIR=../v72/new HW4_CLARIFY=72.
V74 = V72's samples with new wording for 838 and 907 and --rules73: BASE=../v72 BASELEVEL=72 NEWDIR=../v74/new HW4_CLARIFY=74.
Usage: HW4_CLARIFY=70|71|72|74 python build70.py STAGE [V]"""
# Generative AI usage: written with help from Claude (Anthropic).
import json, os, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import common47 as C
from clarify69 import clarify as clarify69
from clarify70 import clarify as clarify70
g, A, N = C.g, Path(os.environ.get("BASE", "../v69")), Path(os.environ.get("NEWDIR", "../v71/new")); N.mkdir(parents=True, exist_ok=True)
BL = int(os.environ.get("BASELEVEL", 1)); base_prompt = (lambda p: clarify70(p, BL)) if BL > 1 else clarify69
J = lambda p: [json.loads(l) for l in open(p)]
W = lambda p, xs: open(p, "w").write("".join(json.dumps(x) + "\n" for x in xs))
BY = {r["task_id"]: r for r in C.TASKS}
RAW = {r["task_id"]: r["prompt"] for f in ("dev", "test") for r in J(f"../../data/{f}.jsonl")}
NEW = [t for t, r in BY.items() if r["prompt"] != base_prompt(RAW[t])]
T = lambda i: i.split("|")[0]
cmd = sys.argv[1]
if cmd == "ids":
    (N / "ids.txt").write_text("\n".join(NEW) + "\n"); print("prompt changed:", *NEW)
elif cmd == "prep4":
    W(N / "q4_in.jsonl", [{"id": t, "messages": C.chat_q3(BY[t]), "n": 4} for t in NEW]); print("step-4 prompts", len(NEW))
elif cmd == "prep5":
    q = []
    for x in J(N / "q4_out.jsonl"):
        for j, t in enumerate(x["texts"]):
            c = g["clean_code"](t, BY[x["id"]])
            if c: q.append({"id": f"{x['id']}|{j}", "messages": C.chat_fix(BY[x["id"]], c), "n": 1})
    W(N / "q5_in.jsonl", q); print("step-5 prompts", len(q))
elif cmd == "merge":
    D = Path(f"../v{sys.argv[2]}"); D.mkdir(exist_ok=True); assert os.environ["HW4_CLARIFY"] == sys.argv[2]
    def mix(name, new, idf, out=None):
        rows = [x for x in J(A / name) if T(x[idf]) not in NEW]; add = [x for x in J(N / new) if T(x[idf]) in NEW]
        assert {T(x[idf]) for x in add} == set(NEW), (name, new); W(D / (out or name), rows + add)
        assert {T(x[idf]) for x in rows + add} == {T(x[idf]) for x in J(A / name)}, name
    for s in ("2026", "2027"): mix(f"s2_{s}.jsonl", f"s2_{s}_new.jsonl", "task_id")
    mix("q4_out.jsonl", "q4_out.jsonl", "id"); mix("q5_out.jsonl", "q5_out.jsonl", "id"); mix("q35.jsonl", "q35_out.jsonl", "id")
    W(D / "s1.jsonl", J(A / "s1.jsonl"))
    print(f"V{sys.argv[2]} rewords", *NEW)
    for t in NEW:  # what each model now answers
        r = BY[t]
        for name, rows, fld, key in (("7B", J(N / "s2_2026_new.jsonl") + J(N / "s2_2027_new.jsonl"), "samples", "task_id"),
                                     ("Qwen3-8B repaired", J(N / "q5_out.jsonl"), "texts", "id"), ("Qwen3.5-9B", J(N / "q35_out.jsonl"), "texts", "id")):
            S = [s for x in rows if T(x[key]) == t for s in x[fld]]; _, outs = g["run_candidates"](r, S)
            c = Counter(json.dumps(o) for o in outs if o and not all(v is None for v in o))
            print(f"  {t} {name} {len(S)}:", *[f"{n}x {k[:150]}" for k, n in c.most_common(3)], sep="\n      ")
elif cmd == "redo7":
    D = Path(f"../v{sys.argv[2]}"); assert os.environ["HW4_CLARIFY"] == sys.argv[2]
    a, b = ({x["task_id"]: x for x in J(p / "voted.jsonl")} for p in (A, D))
    ch = {t for t in b if a[t]["code"] != b[t]["code"]} | set(NEW)
    W(D / "q7_out.jsonl", [x for x in J(A / "q7_out.jsonl") if T(x["id"]) not in ch])
    W(D / "q7_redo.jsonl", [x for x in J(D / "q7_in.jsonl") if T(x["id"]) in ch]); print(f"checks again for {len(ch)}:", *sorted(ch))
