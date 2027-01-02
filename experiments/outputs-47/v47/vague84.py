"""E210, second criterion: on the 128 vague titles, how often is the majority of 4 answers the same as V80's answer to the exact description? The new model must be right on at least 10 more
tasks than the model it would replace (Qwen3-8B 69, Qwen3.5-9B 60). Usage: vague84.py ANSWERS.jsonl [ANSWERS.jsonl ...]. CPU only. Written with Claude."""
import csv, json, sys
from collections import Counter
import audit85 as A, try73 as T
g = A.g; KK = A.KK; F = {r["task_id"]: r["outputs"] for r in csv.DictReader(open("../submission-v80.csv"))}; ids = json.load(open("../e210/vague_ids.json"))
def score(path):
    S = {}
    for l in open(path):
        r = json.loads(l)
        if r["id"] in set(ids): S.setdefault(r["id"], []).extend(r["texts"])
    J = [(t, s) for t in S for s in S[t]]; O = list(g["sandbox_pool"].map(lambda j: json.dumps(g["collect_outputs"](A.rows[j[0]], g["clean_code"](j[1], A.rows[j[0]]))), J)); K = {}
    for (t, _), o in zip(J, O): K.setdefault(t, []).append(KK(o) if o != "[]" else "")
    maj = lambda ks: (Counter(k for k in ks if k and not T.none(k)) or Counter(k for k in ks if k)).most_common(1)
    right = {t for t in K if maj(K[t]) and maj(K[t])[0][0] == T.K(json.loads(F[t]))}; print(f"{path}: {len(K)} of {len(ids)} titles answered | majority right {len(right)} | right at least once {sum(T.K(json.loads(F[t])) in K[t] for t in K)} | answers that fail {sum(o == '[]' for o in O)} of {len(O)}"); return right
if __name__ == "__main__":
    R = [score(p) for p in sys.argv[1:]]
    if len(R) > 1: print("only the first:", sorted(t[5:] for t in R[0] - R[1])[:40], "| only the second:", sorted(t[5:] for t in R[1] - R[0])[:40])
