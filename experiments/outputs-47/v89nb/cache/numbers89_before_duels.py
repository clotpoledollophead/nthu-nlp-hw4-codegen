"""Measured numbers of version 89 for the report -> numbers89.json, from the collected signals (cache/comp_*.json, all three modes complete) and the labelled reference results. SCORE and the GPU minutes are given here by hand after
they have been measured. Usage: numbers89.py. Written with Claude."""
import json, math, sys; sys.argv = ["x"]; from score89 import *
from pathlib import Path
HN = Path(HS); D = json.load(open(HN / "measured89.json")) if (HN / "measured89.json").exists() else {}; T = C["test"]; tasks = {k.split("|")[0] for k in T}; own = {t for t, v in json.load(open(HN / "own89.json")).items() if v}
a, b = labelled("orig", FINAL_KINDS := ["J", "P", "R", "T"]); c, d = labelled("style", FINAL_KINDS); new = {r: x for r, x in read(f"{HS}/tmp89_test/submission.csv").items()}; ch = [t for t in new if V.K(new[t]) != V.K(old[t])]
N = {"DISPUTED": len(tasks), "OWN": len(own), "EXACT": 600 - len(own), "V87O": len(a), "V89O": len(b), "V87S": len(c), "V89S": len(d), "V87OX": len(a - BE), "V89OX": len(b - BE), "NX": len(set(L["orig"]) - BE), "BEHIND": len(BE & set(L["orig"])), "CHANGED": len(ch), "READ": len(READ),
     "KN89": sum(V.K(new[t]) == V.K(V.V85[t]) for t in KN), "CARDS": "111 → 107（只有 7B）", "MIN89": D.get("minutes", "@@"), "SCORE89": D.get("score", "（尚未上傳）")}
rows = []
for kinds, name in (([], "沒有（步驟 6 的答案）"), (["J"], "比較（步驟 9）"), (["J", "P"], "＋接續程式碼（步驟 8）"), (["J", "P", "R"], "＋反推敘述（步驟 10）"), (FINAL_KINDS, "**＋推理模式（步驟 11），最終系統**")):
    f = "**{}**" if kinds == FINAL_KINDS else "{}"; rows.append(f"| {name} | {f.format(len(exact(kinds)[1]) if kinds else len(base))} | {f.format(len(labelled('style', kinds)[1]) if kinds else len(c))} | {f.format(len(labelled('orig', kinds)[1]) if kinds else len(a))} |")
N["ABLATION"] = "\n".join(rows)
N["PAPERS"] = ("- Zhang et al. (2022). Coder Reviewer Reranking for Code Generation. arXiv:2211.16490.\n- Allamanis, Panthaplackel, Yin (2024). Unsupervised Evaluation of Code LLMs with Round-Trip Correctness. ICML 2024. arXiv:2402.08699.\n"
               "- Cao et al. (2025). Pragmatic Reasoning improves LLM Code Generation. arXiv:2502.15835.\n- Yuviler, Drachsler-Cohen (2025). ExPairT-LLM: Exact Learning for LLM Code Selection by Pairwise Queries. arXiv:2511.10855.\n"
               "- Zhou et al. (2026). OpenDeepThink: Parallel Reasoning via Bradley–Terry Aggregation. arXiv:2605.15177.\n- Richter, Papadakis (2026). Underspecification does not imply Incoherence: The Risks of Semantic Collapse in Coding Models. arXiv:2607.01953.\n")
json.dump(N, open(HN / "numbers89.json", "w"), ensure_ascii=False, indent=1); print(json.dumps(N, ensure_ascii=False, indent=1))
