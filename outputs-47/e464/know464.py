"""E464, first question: with the right word in the sentence, does any of the three models solve the training task 603?  Usage: know464.py.  Generative AI usage: written with help from Claude."""
import contextlib, io, json, os, re, sys
from collections import Counter
H = os.path.dirname(os.path.abspath(__file__)); O = os.path.dirname(H); os.environ["TAG"] = "_v101"; sys.argv = ["x"]; sys.path.insert(0, f"{O}/v89nb")
with contextlib.redirect_stdout(io.StringIO()):
    from score89 import V, L
    sys.path[:0] = [f"{O}/{x}" for x in ("e241", "e213", "e221", "e216")]; os.chdir(f"{O}/e244"); from common213 import ROW, g; from imports241 import add_imports
def key(o):
    try: return V.K(o) if o and not V.none(o) else None
    except (OverflowError, ValueError, TypeError): return None
T = "MBPP/603"; REF = V.K(L["orig"][T]["ref"]); print("reference:", REF[:120])
for model in ("q35", "q3", "7b"):
    f = f"{H}/know_{model}.jsonl"
    if not os.path.exists(f): print(model, "- no answers yet"); continue
    for r in map(json.loads, open(f)):
        codes = []
        for x in r["texts"]:
            b = [b.strip("\n") for b in re.findall(r"```(?:python|py)?[ \t]*\n(.*?)```", x, re.S) if "def " in b]
            try: codes.append(add_imports(b[-1]) if b else "")
            except SyntaxError: codes.append("")
        res = list(map(key, g["sandbox_pool"].map(lambda c: g["collect_outputs"](ROW[T], c) if c else None, codes))); c = Counter(x[:80] if x else "no result" for x in res); print(f"{model:4} {r['id'].split('|')[0]:7} right {sum(x == REF for x in res)} of {len(res)} | most frequent: {c.most_common(3)}")
        t = next((x for x, y in zip(r["texts"], res) if y != REF), r["texts"][0]); m = re.search(r"(?i)[^\n]*ludic[^\n]*(?:\n[^\n]+){0,5}", t); print("      how a wrong answer explains the term:" if any(y != REF for y in res) else "      explanation:", (m[0] if m else t)[:420].replace("\n", " / "))
