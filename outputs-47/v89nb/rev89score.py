"""The reverse scores of the notebook's own prompts (todo/reverse_in/out.jsonl) in the form of the experiments: e278/v_nb_test.jsonl, one signal per comparison pair, so that eval254.py and odds.sh can use them. Written with Claude."""
import json, math, re
from pathlib import Path
H = Path(__file__).resolve().parent; O = H.parent; s = (H / "nb89_src.py").read_text(); ns = {"json": json}; i = s.index("def as_floats(value):"); exec(s[i:s.index("def shares(", i)], ns); key = ns["answer_key"]
L = {r["id"]: r["ll"] for r in map(json.loads, open(H / "todo/reverse_out.jsonl"))}; E = json.load(open(H / "cache/evidence.json")); KEY = {(k.split("|")[0], key(v["new"])): k for k, v in E.items()}; P = {k: v for p in ("test_rw", "test_all") for k, v in json.load(open(O / f"e242/{p}.jsonl.pairs.json")).items()}; n = 0
with open(O / "e278/v_nb_test.jsonl", "w") as f:
    for k, v in P.items():
        t = k.split("|")[1]; m = KEY.get((t, key(v["other"])))
        if m in L and f"{t}|answer" in L: x = math.tanh((L[m] - L[f"{t}|answer"]) / 8); n += 1; f.write(json.dumps({"id": f"{k}|vo", "p": [{"a": (1 + x) / 2, "b": (1 - x) / 2, "both": 0, "neither": 0}]}) + "\n")
print(n, "pairs with a reverse score from the notebook's own prompts")
