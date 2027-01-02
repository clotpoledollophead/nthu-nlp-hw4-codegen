"""E244 (user's idea, 12-23): after step 6 of V87 (Qwen3-8B checks the winning program four times) Qwen3.5-9B checks it four times as well, with exactly the same prompt. The winner is shown with its own
results on the calls; it is replaced only if at least three of the four checks agree on the same new results. Same text for every task.
Writes lab.jsonl (128 labelled tasks in both wordings: V87's voted answer) and test.jsonl (V87's 600 final answers). Usage: prep244.py. Written with Claude."""
import sys; sys.path[:0] = ["../e213", "../e221"]
from common213 import *
import schemes213 as V, csv
H4 = Path(__file__).resolve().parent; J = lambda p: [json.loads(l) for l in open(O / p)]; pool = json.load(open(O / "e221/pool221.json")); P87 = json.load(open(O / "v87nb/w87_base.json")); src = (O / "v87nb/nb87_plain_src.py").read_text(); assert g["REPAIR"][:200].replace("\n", "\\n")[:60] in src and "work out from the task description alone" in src
def programs():
    """{(set, task): candidate programs in the order of the vote}"""
    S = {("style", t): {} for t in V.VAL}; add = lambda k, n, texts, row: S.setdefault(k, {}).setdefault(n, []).extend(g["clean_code"](x, row) for x in texts)
    for s in ("2026", "2027"):
        for r in J(f"val63/s2_{s}.jsonl"):
            if r["task_id"] in V.VAL: add(("style", r["task_id"]), "c7", r["samples"], VAL[r["task_id"]])
    for r in J("val63/q5_out.jsonl"):
        t = r["id"].split("|")[0]
        if t in V.VAL: add(("style", t), "q3", r["texts"], VAL[t])
    for f, n in (("val63/q4_out.jsonl", "q3first"), ("p65/q3.jsonl", "q3first"), ("p65/q35.jsonl", "q35")):
        for r in J(f):
            t = r["id"].split("|")[-1]
            if t in V.VAL and (f.startswith("val63") or r["id"].startswith("V|")): add(("style", t), n, r["texts"], VAL[t])
    for f, n in (("a7", "c7"), ("a3", "q3first"), ("a35", "q35")):
        for r in J(f"e209/{f}.jsonl"):
            if r["id"].startswith("L0|"): add(("orig", r["id"][3:]), n, r["texts"], ROW[r["id"][3:]])
    return {k: [c for n in ("c7", "q3", "q3first", "q35") for c in dict.fromkeys(v.get(n, [])) if c] for k, v in S.items()}
if __name__ == "__main__":
    C = programs(); W, missing = {}, []; M = {"orig": pool, "style": V.VAL}; rows = {"orig": ROW, "style": VAL, "test": ROW}
    def find(k):
        s, t = k; a = V.K(V.answer(M[s][t])); own = P87.get(t)
        for c in ([own["code"]] if s == "orig" and own else []) + C.get(k, []):
            o = g["collect_outputs"](rows[s][t], c)
            if o and V.K(o) == a: return c, o
        return None
    keys = [(s, t) for s in M for t in M[s]]
    for k, r in zip(keys, g["sandbox_pool"].map(find, keys)):
        if r: W[k] = r
        else: missing.append(k)
    csv.field_size_limit(10**9); sub = {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open(O / "submission-v87.csv"))}; bad = [t for t in sub if V.K(P87[t]["outputs"] if isinstance(P87[t]["outputs"], list) else json.loads(P87[t]["outputs"])) != V.K(sub[t])]
    print("labelled winners found", len(W), "of", len(keys), "| missing", missing, "| test answers whose stored program is not the submitted one:", bad)
    for name, items in (("lab", [(f"C|{s}|{t}", rows[s][t], c) for (s, t), (c, o) in W.items()]), ("test", [(f"C|test|{t}", ROW[t], P87[t]["code"]) for t in sub if P87[t]["code"] and ROW[t]["inputs"]])):
        chats = list(g["sandbox_pool"].map(lambda x: g["chat_repair"](x[1], x[2]), items)); (H4 / f"{name}.jsonl").write_text("".join(json.dumps({"id": i, "messages": m, "n": 4}) + "\n" for (i, _, _), m in zip(items, chats))); print(name, len(items), "prompts, average characters", sum(len(m["content"]) for c in chats for m in c) // len(chats), "longest", max(sum(len(m["content"]) for m in c) for c in chats))
    json.dump({f"{s}|{t}": o for (s, t), (c, o) in W.items()}, open(H4 / "lab.winners.json", "w")); print("=====", json.dumps(chats[0], ensure_ascii=False, indent=1)[:2600])
