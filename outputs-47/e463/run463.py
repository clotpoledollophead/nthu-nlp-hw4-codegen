"""E463: is a program recited from memory?  Runs the stored continuations of Coder-7B without example code (E368 header / page / recite, E370 middle / cpp) and keeps for every program its result, the kinds of unusual layout and its bare text.
Usage: run463.py MODES OUT.json   MODES e.g. orig,short2.  Generative AI usage: written with help from Claude."""
import ast, hashlib, io, json, keyword, os, re, sys, tokenize
from collections import Counter
MODES, OUT = sys.argv[1].split(","), os.path.abspath(sys.argv[2]); sys.argv = ["x"]; H = os.path.dirname(os.path.abspath(__file__)); O = os.path.dirname(H); os.environ.setdefault("TAG", "_v101"); sys.path[:0] = [f"{O}/v89nb", H]
FORMS = {"header": "e368/out_header", "page": "e368/out_page", "recite": "e368/out_recite", "middle": "e370/out_middle", "cpp": "e370/out_cpp"}
from layout463 import main_function, unusual, bare
if __name__ == "__main__":
    from score89 import V
    sys.path[:0] = [f"{O}/{x}" for x in ("e241", "e213", "e221", "e216")]; os.chdir(f"{O}/e244"); from common213 import ROW, g; from imports241 import add_imports
    cut = lambda x: add_imports(re.split(r"\n(?:# (?:Task|Function|Call):|```)", x)[0].strip("\n"))
    def key(o):
        try: return V.K(o) if o and not V.none(o) else None
        except (OverflowError, ValueError, TypeError): return None
    def same(code):  # programs that differ only in layout or comments run once
        try: return ast.dump(ast.parse(code))
        except (SyntaxError, ValueError, RecursionError, MemoryError): return code
    D, jobs = {}, {}
    for form, f in FORMS.items():
        for r in map(json.loads, open(f"{O}/{f}.jsonl")):
            m, t = r["id"].split("|")[-2:]
            if m not in MODES: continue
            for x in r["texts"]:
                c = cut(x); h = hashlib.sha1(same(c).encode("utf-8", "replace")).hexdigest()[:16]; jobs.setdefault((t, h), c); src = main_function(x, ROW[t]["entry_point"]); D.setdefault(f"{m}|{t}", []).append((h, form, unusual(src), hashlib.sha1((bare(src) or "").encode("utf-8", "replace")).hexdigest()[:12] if src else None))
    todo = sorted(jobs); print(len(D), "tasks,", sum(map(len, D.values())), "programs,", len(todo), "different ones to run", flush=True)
    K = dict(zip(todo, map(key, g["sandbox_pool"].map(lambda j: g["collect_outputs"](ROW[j[0]], jobs[j]) if jobs[j] else None, todo))))
    json.dump({k: [(K[k.split("|")[1], h], form, u, b) for h, form, u, b in v] for k, v in D.items()}, open(OUT + ".new", "w")); os.replace(OUT + ".new", OUT); print("written:", OUT, "| programs with a result:", round(sum(x[0] is not None for v in [[(K[k.split('|')[1], h],) for h, *_ in v] for k, v in D.items()] for x in v) / sum(map(len, D.values())), 3))
