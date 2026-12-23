"""E248: how often do the sources and the versions agree with the blind reading of the 151 disputed test tasks with rewritten descriptions? The reading (verdict248.json) only compares whole methods.
Usage: eval248.py [ANSWERS.csv ...]. Written with Claude."""
import csv, json, os, sys; ARG8 = [os.path.abspath(p) for p in sys.argv[1:]]; sys.argv = sys.argv[:1]; H8 = os.path.dirname(os.path.abspath(__file__)); os.chdir(os.path.join(H8, "../e241")); sys.path[:0] = [os.getcwd(), "../e216", "../e213"]
import schemes213 as V
from collections import Counter
csv.field_size_limit(10**9); O8 = os.path.dirname(H8); TB = json.load(open(f"{O8}/e214/tb.jsonl.options.json")); KEY = {**json.load(open(f"{H8}/key248.json")), **json.load(open(f"{H8}/key248b.json"))}; VD = {**json.load(open(f"{H8}/verdict248.json")), **json.load(open(f"{H8}/verdict248b.json"))}; read = lambda p: {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open(p))}
OK = {t: {V.K(TB[t]["options"][KEY[t][j - 1]]) for j in VD[t[5:]]} for t in KEY}; READ = [t for t in OK if OK[t]]
def right(ans): return {t for t in READ if t in ans and ans[t] is not None and V.K(ans[t]) in OK[t]}
def fav(L): c = Counter(V.K(o) for o in L if o and not V.none(o)); k = c.most_common(1)[0][0] if c else None; return next((o for o in L if o and V.K(o) == k), None)
if __name__ == "__main__":
    print(len(KEY), "tasks read,", len(READ), "with a fitting option"); PL = json.load(open("outs_imp_test_7b.json")); S = {"7B, normal programs": {t: fav(V.TEST[t]["c7"]) for t in READ}, "7B, plain completions": {t: fav(PL[t]) for t in READ}, "Qwen3-8B before self-repair": {t: fav(V.TEST[t]["q3first"]) for t in READ}, "Qwen3-8B": {t: fav(V.TEST[t]["q3"]) for t in READ}, "Qwen3.5-9B": {t: fav(V.TEST[t]["q35"]) for t in READ}}
    for v in ("87", "88", "85", "80", "77"): S["V" + v] = read(f"{O8}/submission-v{v}.csv")
    for p in ARG8: S[os.path.basename(p)] = read(p)
    base = right(S["V87"])
    for n, a in S.items(): r = right(a); print(f"{n:30s} fits the reading on {len(r)} of {len(READ)} | than V87 better: {' '.join(sorted((t[5:] for t in r - base), key=int)) or '-'} | worse: {' '.join(sorted((t[5:] for t in base - r), key=int)) or '-'}"[:700])
    print("V87 does not fit:", " ".join(sorted((t[5:] for t in READ if t not in base), key=int)))
