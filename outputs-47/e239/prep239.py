"""E239: better solved examples for the quick choice (option letters without reasoning, W of E226 was the most useful prompt). The question itself stays the same text; only the solved choices in front
of it change, and there are 8 orders of the options instead of 4:
  W4  = 4 most similar solved choices (as before, more orders),  W8 = 8,  W12 = 12,
  A4  = 4 solved choices that also show the program of the task's author,
  V4  = 4 solved choices, and every option (examples and question) says how many quick programs (7B) and careful programs (both thinking models) returned it.
The same text for every task. Labelled questions never see their own task. Run in e226/. Usage: prep239.py [test KIND]. Written with Claude."""
import sys; sys.path.insert(0, "."); from prep226 import *
OUT = H.parent / "e239"; ORDERS = 8; P221 = json.load(open(O / "e221/pool221.json")); POOLS = {"orig": P221, "style": V.VAL, "known": V.TEST, "test": V.TEST}
def orders(t, n):
    """8 different random orders if there are that many, otherwise every order in turn."""
    import itertools
    A = list(itertools.permutations(range(n))) if n <= 4 else None; r = random.Random(f"239{t}")
    if A: r.shuffle(A); return [list(A[i % len(A)]) for i in range(ORDERS)]
    return [r.sample(range(n), n) for _ in range(ORDERS)]
def support(s, t, o):
    m = POOLS[s][t]; k = V.K(o); n = lambda names: (sum(V.K(x) == k for c in names for x in m[c] if x), sum(len(m[c]) for c in names)); a, b = n(["c7"]), n(["q3", "q3first", "q35"]); return f" ({a[0]} of {a[1]} quick programs, {b[0]} of {b[1]} careful programs)"
def worked9(row, kind):
    k, parts = int(kind[1:]), []
    for e in g["similar_examples"](row, 500):
        t = e["task_id"]
        if t not in SOLVED or t == row["task_id"]: continue
        opts = LAB[t]["options"]; right = next(o for o in opts if V.K(o) == REFS[t]); show = [right] + [o for o in opts if V.K(o) != REFS[t]][:3]; random.Random(t).shuffle(show); r = ROW[t]; lines = []
        d = re.sub(r"\s*https?://\S+|\s*geeksforgeeks\S+", "", " ".join(RAW[t]["prompt"].split("\n\nImplement")[0].split())); calls = [f"{r['entry_point']}{s if s.endswith(',)') is False else s[:-2] + ')'}" for s in r["inputs"]]
        pick = sorted(range(len(calls)), key=lambda i: (-len({V.K([o[i]]) for o in show}), i))[:3]
        for letter, o in zip("ABCD", show): lines += [f"Option {letter}" + (support("orig", t, o) if kind[0] == "V" else "") + ":"] + [f"  {g['shorten'](calls[i], 160)} -> {A.short(o[i], 160)}" for i in sorted(pick)]
        code = f"\nThe author's program:\n```python\n{g['shorten'](ROW[t]['code'].strip(), 600)}\n```" if kind[0] == "A" else ""; parts.append(f"Solved example {len(parts) + 1}: {d}\n" + "\n".join(lines) + f"\nRight: Option {'ABCD'[[V.K(o) for o in show].index(REFS[t])]}" + code)
        if len(parts) == k: break
    assert len(parts) == k
    return "The tasks below come from one collection. For each of them, several programmers read the description and wrote the function, and their programs returned different results. First, some solved examples. They show how the author of the descriptions means them.\n\n" + "\n\n".join(parts) + "\n\nNow decide the following task.\n\n"
if __name__ == "__main__":
    a = sys.argv[1:]; sets = ("test",) if a[:1] == ["test"] else ("orig", "style", "known"); kinds = a[1:] if a[:1] == ["test"] else ("W4", "W8", "W12", "A4", "V4"); items = []
    for s in sets:
        opt = json.load(open(H / (Q[s] + ".options.json")))
        for t, q in opt.items():
            heads = {k: worked9(rows[s][t], k) for k in kinds}
            for i, order in enumerate(orders(t, len(q["options"]))):
                text = B.question(rows[s][t], q["options"], order)[0]["content"]
                for k in kinds:
                    x = text
                    if k[0] == "V":
                        for letter, j in zip("ABCDEF", order): assert x.count(f"Option {letter}:\n") == 1; x = x.replace(f"Option {letter}:\n", f"Option {letter}{support(s, t, q['options'][j])}:\n")
                    items.append({"id": f"let|{k}|{s}|{t}|{i}", "messages": [{"role": "user", "content": heads[k] + x}], "order": order})
    items.sort(key=lambda x: x["id"].rsplit("|", 1)[0]); name = f"q239_test_{'_'.join(kinds)}.jsonl" if sets == ("test",) else "q239_in.jsonl"; (OUT / name).write_text("".join(json.dumps(x) + "\n" for x in items)); from transformers import AutoTokenizer; from collections import Counter
    tok = AutoTokenizer.from_pretrained("Qwen/Qwen3-8B", revision="b968826d9c46dd6066d109eabc6255188de91218"); n = {k: sorted(len(tok(x["messages"][0]["content"])["input_ids"]) for x in items[::7] if x["id"].split("|")[1] == k) for k in kinds}; print(name, len(items), Counter(x["id"].split("|")[2] for x in items), "| tokens (median, longest):", {k: (v[len(v) // 2], v[-1]) for k, v in n.items()})
    if "test" not in a: [print("=" * 30, k, "\n" + next(x for x in items if x["id"].split("|")[1] == k)["messages"][0]["content"][:1500]) for k in ("A4", "V4")]; print("...\n" + next(x for x in items if x["id"].split("|")[1] == "V4")["messages"][0]["content"][-1500:])
