"""How many plain completions give no result, and why? Usage: broken241.py. Written with Claude."""
from eval241 import *
import ast, re
if __name__ == "__main__":
    for m in RAWS:
        txt = {tuple(json.loads(l)["id"].split("|")[1:]): json.loads(l) for l in open(O / f"e233/raw_{m}.jsonl")}; why, n, bad, low = Counter(), 0, 0, []
        for (s, t), r in txt.items():
            outs = RAWS[m][s][t]; row = Q3.ROWS[s][t]; b = 0
            for x, c, o in zip(r["texts"], r["cut"], outs):
                n += 1
                if o and not all(v is None for v in o): continue
                bad += 1; b += 1; code = re.split(r"\n(?:# (?:Task|Function|Call):|```)", x)[0].strip("\n")
                try: T_ = ast.parse(code); names = [f.name for f in T_.body if isinstance(f, ast.FunctionDef)]; k = "other function name" if row["entry_point"] not in names else "runs but no value"
                except SyntaxError: k = "cut at the length limit" if c else "syntax error"
                why[k] += 1
            if b >= 20: low.append(f"{s}:{t[5:]}({b})")
        print(f"{NAMES[m]}: {bad} of {n} completions without a result: {dict(why)} | tasks with at least 20 of 40: {' '.join(low)}")
    m = "7b"; txt = {tuple(json.loads(l)["id"].split("|")[1:]): json.loads(l) for l in open(O / f"e233/raw_{m}.jsonl")}; k = 0
    for (s, t), r in txt.items():
        for x, c, o in zip(r["texts"], r["cut"], RAWS[m][s][t]):
            if (not o or all(v is None for v in o)) and k < 6 and hash(t) % 5 == 0: k += 1; print("-----", s, t, "cut" if c else "", "\n" + x[:420]); break
