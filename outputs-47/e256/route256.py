"""E256, step 1: one question per description and rule (cards256.py). Usage: route256.py ask -> route_in.jsonl (labelled tasks in both wordings and all test tasks); route256.py show TASK ... -> chosen rules. Written with Claude."""
import os, sys; ARG6 = sys.argv[1:]; sys.argv = [sys.argv[0], "none"]; sys.path[:0] = ["../e253", "../e252", "../e251", "../e216", "../e213"]
from notes253 import *
from cards256 import *
H6 = Path(__file__).resolve().parent
def routes():
    R = {}
    for r in map(json.loads, open(H6 / "route_q35.jsonl")): tag, t, i = r["id"].split("|"); R.setdefault((tag, t), {})[int(i)] = r["yes"] / max(r["yes"] + r["no"], 1e-9)
    return R
if __name__ == "__main__" and ARG6[0] == "ask":
    ids = [("orig", t) for t in LAB] + [("style", t) for t in LAB] + [("test", t) for t in V.TEST]
    (H6 / "route_in.jsonl").write_text("".join(json.dumps({"id": f"{k}|{t}|{i}", "messages": [{"role": "user", "content": ROUTE.format(sheet=sheet(row_of(k, t)), rule=CARDS[i][0], example=CARDS[i][1])}]}) + "\n" for k, t in ids for i in range(LAST)))
    print(len(ids), "descriptions,", len(ids) * LAST, "questions"); print(ROUTE.format(sheet=sheet(ROW["MBPP/750"]), rule=CARDS[6][0], example=CARDS[6][1]))
if __name__ == "__main__" and ARG6[0] == "show":
    R = routes(); n = [len(shown_rules(s)) - 1 for s in R.values()]; print("rules shown per description:", dict(sorted(Counter(n).items()))); print("how often each rule is shown:", {i + 1: sum(i in shown_rules(s) for s in R.values()) for i in range(LAST)})
    for t in ARG6[1:]: s = R["test", "MBPP/" + t]; print(t, tidy(ROW["MBPP/" + t]["prompt"])[17:150], "|", " ".join(f"{i + 1}({s[i]:.2f})" for i in sorted(s, key=lambda i: -s[i])[:7]))
