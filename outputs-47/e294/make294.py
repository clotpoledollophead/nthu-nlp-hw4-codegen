"""E294: more room to think. In V87 many reasoning answers reach the limit of 6,144 tokens (Qwen3.5-9B 34%, Qwen3-8B 13%), and the program is then written from an unfinished thought. For every task with an exact description in which
at least half of the 8 reasoning answers were cut, Qwen3.5-9B answers the same prompt again with up to 24,576 tokens (4 answers). The programs are only a source of new results for the comparisons of step 9, or replace the cut
programs in the vote (both measured). The same rule for every task. Usage: make294.py -> in_test.jsonl, in_lab.jsonl. Written with Claude."""
import json, sys; sys.argv = ["x"]; sys.path[:0] = ["../e213", "../e221"]
from common213 import *
H = Path(__file__).resolve().parent; own = json.load(open(O / "v89nb/own89.json")); S = json.load(open(O / "v89nb/cache/lab89.json"))
def add(out, path, name=lambda i: i):
    for r in map(json.loads, open(O / path)):
        if (i := name(r["id"])): out[i] = out.get(i, 0) + sum(map(bool, r["cut"]))
def cuts(mode):
    out = {}
    if mode == "test": [add(out, f"v89nb/tmp89_test/{f}.jsonl") for f in ("qwen35_out", "qwen3_out")]
    else:  # the exact sentences of the labelled tasks (their answers come from two files)
        routed = {json.loads(l)["id"] for l in open(O / "val63/q4_out.jsonl")}; add(out, "val63/q4_out.jsonl"); add(out, "p65/q3.jsonl", lambda i: i[2:] if i.startswith("V|") and i[2:] not in routed else ""); add(out, "p65/q35.jsonl", lambda i: i[2:] if i.startswith("V|") else "")
    return out
if __name__ == "__main__":
    n = lambda t: int(t[5:]); c = cuts("test"); T = sorted((t for t in own if c[t] >= 4 and not own[t]), key=n)
    rows = [{"id": f"test|{t}", "n": 4, "think": 24576, "messages": g["chat_qwen"](ROW[t])} for t in T]; (H / "in_test.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows)); L = []
    for m in ("style",):
        c = cuts(m); L += [{"id": f"{m}|{t}", "n": 4, "think": 24576, "messages": g["chat_qwen"](dict(ROW[t], prompt=S[m][t]["prompt"]))} for t in sorted((t for t in S[m] if c.get(t, 0) >= 4), key=n)]
    (H / "in_lab.jsonl").write_text("".join(json.dumps(r) + "\n" for r in L)); print(len(rows), "test tasks,", len(L), "labelled:", {m: sum(r["id"].startswith(m) for r in L) for m in ("style",)}); print(json.dumps(rows[0]["messages"], ensure_ascii=False)[:1500])
