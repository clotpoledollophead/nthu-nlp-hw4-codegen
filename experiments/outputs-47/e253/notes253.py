"""E253 (user's question: which rewrites of the old best version can a model do by prompt?): one of the three models adds notes to a description. The description itself stays word for word as it is, so no phrase can get
lost; under it stand at most three notes of the form  "phrase": meaning. The prompt is the same for every task: the general rules of E252 and five train/dev examples. A note is kept only if its phrase really occurs in
the description (a check of form that holds for every task). Four note sheets per task, each used for a quarter of the programs.
Usage: notes253.py ask [all]        -> in_notes.jsonl (128 labelled tasks in short and exact wording, the 174 read test tasks, the affected own-wording ones) or in_notes_all.jsonl (every other test task)
       notes253.py solve OUT MODEL ... -> prompts for Coder-7B from notes_MODEL.jsonl (4 x 10 programs per task and note writer)
       notes253.py eval SOLVED ...  -> majority of the 40 programs, compared with the programs without notes. Written with Claude."""
import os, sys; ARG3 = sys.argv[1:]; sys.argv = sys.argv[:1]; sys.path[:0] = ["../e252", "../e251", "../e216", "../e213"]
from prep252 import *
H3 = Path(__file__).resolve().parent; SHOWN = {"MBPP/" + t for t in "750 747 773 589 728".split()}  # the example tasks; left out of the labelled score
SAMPLES3 = [("MBPP/750", ['"add the given tuple to the given list": the items of the tuple follow one by one behind the items of the list, in one flat list']),
            ("MBPP/747", ['"find the longest common subsequence": its length is returned, a number, not the subsequence itself']),
            ("MBPP/773", ['"the occurrence and position": the matched text, its start index and its end index (the index after its last character) are returned together, for the first match',
                          '"Return None if there is no match": a result of its own for this case only']),
            ("MBPP/589", ['"between two given numbers": both given numbers belong to the range', '"perfect squares": all of them are returned as a list, in ascending order']), ("MBPP/728", ["none"])]
def sheet(row): return f"Description: {tidy(row['prompt'])}\nFunction: {head(row)}\nCalls: {calls_of(row, 4)}"
ASK3 = """Programmers write a function from its description alone. Some phrases in such descriptions are easily misread or overlooked. You add short notes that say exactly what these phrases mean, so that nobody misreads them.

""" + block(RULES_A) + """

Examples:

""" + "\n\n".join(f"{sheet(ROW[t])}\nNotes:\n" + "\n".join("- " + x for x in n) for t, n in SAMPLES3) + """

Now the description that needs notes:

{task}

Go through the description phrase by phrase and compare it with the rules. Write a note only for a phrase that is easily misread or overlooked, and say what the function must return because of it. A note explains the description: it never contradicts it, never adds a demand that is not in it, and never states the result of a call. At most three notes. If everything is clear, the only note is "- none".

First look briefly at each phrase. Then end your answer with the line "Notes:" and one note per line, in the form
- "phrase from the description": what it means"""
def ask3(row): return [{"role": "user", "content": ASK3.replace("{task}", sheet(row))}]
plain = lambda s: re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()
def read_notes(text, row):
    """At most three notes whose quoted phrase occurs in the description; [] if there is none."""
    part = re.split(r"(?im)^\W*notes\W*$", text)[-1] if re.search(r"(?im)^\W*notes\W*$", text) else re.split(r"(?i)notes:", text)[-1]; out = []
    for line in part.splitlines():
        m = re.match(r'^\s*(?:[-*•]|\d+[.)])\s*\**\s*["“”\'`](.+?)["“”\'`]\s*\**\s*:\s*(.+?)\s*$', line)
        if m and plain(m[1]) and plain(m[1]) in plain(tidy(row["prompt"])) and 3 <= len(m[2].split()) <= 70: out.append(f'- "{m[1].strip()}": {m[2].replace("**", "").strip()}')
    return out[:3]
def with_notes(row, notes): d, _, rest = row["prompt"].partition("\n\nImplement"); return dict(row, prompt=d + ("\n\nNotes on the wording:\n" + "\n".join(notes) if notes else "") + "\n\nImplement" + rest)
def row_of(tag, t): return VAL[t] if tag == "style" else ROW[t]
def coder3(row, notes): m = g["chat_coder"](row); return m[:-1] + [{"role": "user", "content": g["with_calls"](with_notes(row, notes))}]  # the solved examples stay the ones of the original description
if __name__ == "__main__" and ARG3[0] == "ask":
    KEY3 = {**json.load(open(O / "e248/key248.json")), **json.load(open(O / "e248/key248b.json"))}; first = [("orig", t) for t in LAB] + [("style", t) for t in LAB] + [("test", t) for t in sorted(set(KEY3) | set(KNOWN), key=lambda t: int(t[5:]))]
    if "all" in ARG3: first = [("test", t) for t in V.TEST if ("test", t) not in set(first)]
    (H3 / ("in_notes_all.jsonl" if "all" in ARG3 else "in_notes.jsonl")).write_text("".join(json.dumps({"id": f"{k}|{t}", "messages": ask3(row_of(k, t)), "n": 4}) + "\n" for k, t in first)); print(len(first), "descriptions, longest prompt", max(len(ask3(row_of(k, t))[0]["content"]) for k, t in first), "characters")
    if "show" in ARG3: print(ask3(ROW["MBPP/106"])[0]["content"][-3300:])
if __name__ == "__main__" and ARG3[0] == "solve":
    rows = []
    for m in ARG3[2:]:
        N = {r["id"]: r["texts"] for r in map(json.loads, open(H3 / f"notes_{m}.jsonl"))}; empty = 0
        for i, texts in N.items():
            tag, t = i.split("|")
            for j, x in enumerate(texts): notes = read_notes(x, row_of(tag, t)); empty += not notes; rows.append({"id": f"N_{m}|{tag}|{t}|{j}", "prompt": coder3(row_of(tag, t), notes), "n": 10, "notes": notes})
        print(m, len(N), "descriptions,", sum(map(len, N.values())), "note sheets, without a note", empty)
    (H3 / ARG3[1]).write_text("".join(json.dumps(r) + "\n" for r in rows)); print(len(rows), "prompts")
if __name__ == "__main__" and ARG3[0] == "eval":
    KEY3 = {**json.load(open(O / "e248/key248.json")), **json.load(open(O / "e248/key248b.json"))}; VD = {**json.load(open(O / "e248/verdict248.json")), **json.load(open(O / "e248/verdict248b.json"))}; TB = json.load(open(O / "e214/tb.jsonl.options.json"))
    FIT = {t: {V.K(TB[t]["options"][KEY3[t][j - 1]]) for j in VD[t[5:]]} for t in KEY3}; FIT = {t: s for t, s in FIT.items() if s}; store = H3 / "outs253.json"; D = json.load(open(store)) if store.exists() else {}
    jobs = [(r["id"], r["id"].split("|")[2], x) for p in ARG3[1:] for r in map(json.loads, open(H3 / p)) if r["id"] not in D for x in [r["texts"]]]
    for (k, t, _), o in zip(jobs, g["sandbox_pool"].map(lambda j: [g["collect_outputs"](ROW[j[1]], c) if (c := g["clean_code"](x, ROW[j[1]])) else [] for x in j[2]], jobs)): D[k] = o
    json.dump(D, open(store, "w")); S = {}
    for k, o in D.items(): n, tag, t, j = k.split("|"); S.setdefault(n, {}).setdefault(tag, {}).setdefault(t, []).extend(o)
    def maj(L): c = Counter(V.K(o) for o in L if o and not V.none(o)); return c.most_common(1)[0][0] if c else None
    base = {"orig": {t: POOL[t]["c7"] for t in LAB}, "style": {t: V.VAL[t]["c7"] for t in LAB}, "test": {t: V.TEST[t]["c7"] for t in V.TEST}}; good = lambda tag, t, k: (k in FIT[t]) if tag == "test" else k == V.K(REF2[t]); num3 = lambda L: " ".join(sorted((t[5:] for t in L), key=int)) or "-"
    for n, T in S.items():
        for tag, X in T.items():
            ids = [t for t in X if (t in FIT if tag == "test" else t not in SHOWN)]; new = {t for t in ids if good(tag, t, maj(X[t]))}; old = {t for t in ids if good(tag, t, maj(base[tag][t]))}; share = lambda P: sum(sum(good(tag, t, V.K(o)) for o in P[t] if o) / max(len(P[t]), 1) for t in ids) / len(ids)
            print(f"{n:8s} {'reading list' if tag == 'test' else 'labelled, ' + tag:16s} {len(ids)} tasks: majority right {len(old)} -> {len(new)} | right programs {share(base[tag]):.1%} -> {share(X):.1%} | better {num3(new - old)} | worse {num3(old - new)}")
            if tag == "test": a = [t for t in KNOWN if t in X]; print(f"{'':8s} like V85 on the {len(a)} affected tasks: {sum(maj(base['test'][t]) == V.K(V.V85[t]) for t in a)} -> {sum(maj(X[t]) == V.K(V.V85[t]) for t in a)}: {num3(t for t in a if maj(X[t]) == V.K(V.V85[t]))}")
