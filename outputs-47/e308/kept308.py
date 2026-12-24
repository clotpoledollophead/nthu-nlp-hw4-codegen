"""E308: which practice sentences were really shortened? A sentence that still has at least 85% of the exact sentence's content words is not a short description any more; such tasks are left out of the comparison of rules (decided before
any result). Writes kept308.json. Written with Claude."""
import json, os, re
H = os.path.dirname(os.path.abspath(__file__)); S = json.load(open(f"{H}/short308.json")); T = {r["task_id"]: r for r in map(json.loads, open(f"{H}/../../data/test.jsonl", encoding="utf-8-sig"))}
STOP = set("write a an the python function to of in and or is are if from by with for its it that which whether find return check given using use as on at be each all".split())
W = lambda x: {w for w in re.findall(r"[a-z0-9']+", x.lower()) if w not in STOP}; line = lambda t: " ".join(T[t]["prompt"].split("\n\nImplement")[0].split())
share = {t: len(W(line(t)) & W(s)) / max(1, len(W(line(t)))) for t, s in S.items()}; keep = sorted((t for t in S if share[t] < .85), key=lambda t: int(t[5:])); json.dump(keep, open(f"{H}/kept308.json", "w"))
if __name__ == "__main__":
    v = sorted(share.values()); print(len(S), "sentences, really shortened:", len(keep), "| share of the exact content words kept: median", round(v[len(v) // 2], 2), "| at least 0.85:", len(S) - len(keep))
    for t in sorted(share, key=lambda t: abs(share[t] - .85))[:8]: print(t, round(share[t], 2), "\n   exact:", line(t)[:200], "\n   short:", S[t][:200])
