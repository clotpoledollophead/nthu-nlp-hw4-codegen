"""E232: the reversed question with many examples. "Which description would the author write for this program?" is the signal that solved affected tasks which no other method solved (E229), but with only
four examples. Now the model first reads all solved train/dev tasks of the homework as (program or results -> description) and then one option of a disputed task; the log-probability of the real
description is the score. Kinds: P = the option's program (up to 5 programs), R = only the results of the calls. Labelled questions see only examples of the other half of the tasks (as in E231),
affected and test tasks see all. Run in e226/. Usage: prep232.py [test]. Written with Claude."""
import sys; sys.path.insert(0, "../e229"); sys.path.insert(0, "../e231"); import prep229 as A9, prep231 as A1; from prep226 import *
OUT = H.parent / "e232"; TEST = "test" in sys.argv[1:]; un = lambda k: json.loads(k) if isinstance(k, str) and k else (k or []); REFO = {t: un(v) for t, v in json.load(open(O / "e209/ref.json")).items()}; clean, half = A1.clean, A1.half
def results(row, o): return "\n".join(f"{g['shorten'](row['entry_point'] + (x[:-2] + ')' if x.endswith(',)') else x), 110)} -> {A.short(v, 130)}" for x, v in list(zip(row["inputs"], o))[:4])
def head(kind, ids):
    P = []
    for t in ids:
        r = ROW[t]; body = A9.plain(r["code"]) if kind == "P" else results(r, REFO[t]) if t in REFO else None
        if body and len(body) < 1100: P.append((f"Program:\n```python\n{body}\n```" if kind == "P" else f"Calls and results:\n{body}") + f"\nDescription: {clean(RAW[t]['prompt'])}")
    return ("Short Python programs, each with the description its author wrote for it.\n\n" if kind == "P" else "Calls of short Python functions with their results, each with the description that the author of the function wrote for it.\n\n") + "\n\n".join(P) + "\n\n", len(P)
if __name__ == "__main__":
    ids = random.Random(11).sample(sorted(half, key=lambda t: int(t[5:])), len(half)); assert all("code" in ROW[t] for t in ids); PRE = {(k, h): head(k, [t for t in ids if h is None or half[t] != h]) for k in "PR" for h in (0, 1, None)}; items = []; groups = {}
    for s in ("test",) if TEST else ("orig", "style", "known"):
        opt = json.load(open(H / (Q[s] + ".options.json")))
        for t, q in opt.items():
            h = half[t] if s in ("orig", "style") else None; d = " " + clean(rows[s][t]["prompt"]); assert s in ("known", "test") or d not in PRE["P", h][0] + PRE["R", h][0], t
            for i, o in enumerate(q["options"]):
                progs = {}
                for c in A9.ALL[s, t][V.K(o)]:
                    p = A9.plain(c)
                    if p: progs[p] = progs.get(p, 0) + 1
                for j, p in enumerate(sorted(progs, key=lambda p: (-progs[p], len(p), p))[:5]): items.append({"id": f"rev|P|{s}|{t}|{i}|{j}", "head": f"P{h}", "body": f"Program:\n```python\n{g['shorten'](p, 1500)}\n```", "target": d})
                items.append({"id": f"rev|R|{s}|{t}|{i}|0", "head": f"R{h}", "body": f"Calls and results:\n{results(rows[s][t], o)}", "target": d})
    json.dump({f"{k}{h}": v[0] for (k, h), v in PRE.items()}, open(OUT / "heads232.json", "w")); (OUT / ("rev_test_in.jsonl" if TEST else "rev_in.jsonl")).write_text("".join(json.dumps(x) + "\n" for x in sorted(items, key=lambda x: x["head"])))
    from collections import Counter; print(len(items), Counter(x["head"] for x in items), "| examples", {f"{k}{h}": v[1] for (k, h), v in PRE.items()}); x = next(x for x in items if x["head"][0] == "R"); print(PRE["R", 0][0][:900], "\n...\n", x["body"] + "\nDescription:" + x["target"])
