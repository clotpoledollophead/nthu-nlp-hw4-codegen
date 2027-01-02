"""E280: the comparison without rules once more, in the final form of E268 (typed results, analysis in free text, positive verdict): the signal "free" so far came from the answers of E242c, whose verdict line was re-asked in
E254, so it could not be produced again with one prompt. Same pairs, both orders, two answers each. Only used for descriptions in the exact wording (test) and all labelled pairs.
Usage: ask280.py -> j_in_test.jsonl, j_in_lab.jsonl; then judge258.py new IN OUT 2 900 HUB REV. Written with Claude."""
import os, sys; sys.argv = [sys.argv[0], "none"]; HF_ = os.path.dirname(os.path.abspath(__file__)); H8F = os.path.join(HF_, "../e268"); os.chdir(H8F); sys.path.insert(0, H8F)
from ask268 import *
if __name__ == "__main__":
    for part in ("test", "lab"):
        rows = []
        for k in P9:
            w, t, _ = k.split("|")
            if k not in T9 or (w == "test") != (part == "test") or (w == "test" and LM9["test"][t] >= LM9["cut"]): continue
            rows += [{"id": f"{k}|{o}", "messages": [{"role": "user", "content": head(row_of(w, t), k, o, []) + "\n\n" + LONG8.replace(OPEN_RULES, OPEN)}]} for o in ("vo", "ov")]
        open(os.path.join(HF_, f"j_in_{part}.jsonl"), "w").write("".join(json.dumps(r) + "\n" for r in rows)); print(part, len(rows), "questions, longest", max(len(r["messages"][0]["content"]) for r in rows))
    print(rows[-1]["messages"][0]["content"])
