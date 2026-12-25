"""E423: which of two results is the author's, read as one letter after about 100 solved cases of the same kind (many-shot). R: the two results; C: one program for each result instead (written by our models, never the reference code, so that the style
does not give the answer away). Solved cases: labelled train/dev tasks with their own short descriptions, and the practice set (exact test descriptions made short by a model, E308; right = our own answer to the exact description). Right result against the
best supported wrong one, letters by chance. Five folds: a task never sees itself. Three different sets of cases, both orders. The same text for every task. ids KIND|REPEAT|ORDER|MODE|COMPARISON. Usage: make423.py. Generative AI usage: written with help from Claude."""
import ast, json, os, random, re, sys, zlib
from collections import Counter
sys.argv = ["x"]; H23 = os.path.dirname(os.path.abspath(__file__)); O23 = os.path.dirname(H23); sys.path.insert(0, f"{O23}/e418")
from make418 import TEST, LABELLED, OWN, LAB, SHORTENED, load, val, whole, short, sentence, header, calls
os.environ["TAG"] = "_v101"; sys.path.insert(0, f"{O23}/v89nb"); from score89 import V, signal
src = open(f"{O23}/v101nb/nb101_src.py").read(); tree = {n.name: n for c in re.split(r"(?m)^# %%", src)[1:] if not c.startswith(" [markdown]") for n in ast.parse(c.partition("\n")[2]).body if isinstance(n, ast.FunctionDef)}
ns = {"ast": ast, "re": re, "Counter": Counter, "json": json}
for f in ("bare_code", "typical_programs"): exec(compile(ast.Module([tree[f]], []), f, "exec"), ns)
C = {"test": load("test", "_v101"), "orig": load("orig", "_v101"), "short2": load("short2", "_ek")}
PROMPT = {"test": lambda t: TEST[t]["prompt"], "orig": lambda t: LAB["orig"][t]["prompt"], "short2": lambda t: LAB["short2"][t]["prompt"]}
def wanted(m, t): return bool(OWN.get(t)) if m == "test" else t in SHORTENED if m == "short2" else True
fold = lambda t: zlib.crc32(t.encode()) % 5; key = lambda o: V.K(val(o))
PROGRAM = {}
def programs(m):
    """{(task, result): the most typical program that returns it}."""
    D = {}
    for k, o in json.load(open(f"{O23}/v89nb/cache/runs_{m}.json")).items():
        t, code = k.split("\0", 1)
        if o and wanted(m, t) and (m, t) in NEED:
            try: r = V.K(o)
            except (OverflowError, ValueError, TypeError): continue
            if r in NEED[m, t]: D.setdefault((m, t, r), []).append(code)
    for k, codes in D.items():
        best = ns["typical_programs"](codes, 1); PROGRAM[k] = best[0].strip("\n") if best else None
NEED = {}
for m in C:
    for k, c in C[m].items():
        t = k.split("|")[0]
        if wanted(m, t): NEED.setdefault((m, t), set()).update({key(c["new"]), key(c["old"])})
def lines(m, t, a, b, most=2):
    show = [i for i in range(len(a)) if V.K([a[i]]) != V.K([b[i]])][:most]; text = calls(m, t); f = lambda x: short(json.dumps(whole(x), ensure_ascii=False), 260)
    return "\n".join(f"Call: {text[i]}\nA: {f(a[i])}\nB: {f(b[i])}" for i in show if i < len(text))
def case(kind, m, t, a, b):
    p = PROMPT[m](t); head = f"Description: {sentence(p)}\nHeader: {header(p)}\n"
    if kind == "R": return head + lines(m, t, val(a), val(b))
    x, y = PROGRAM.get((m, t, key(a))), PROGRAM.get((m, t, key(b)))
    return head + f"Program A:\n{x[:900]}\nProgram B:\n{y[:900]}" if x and y else None
RULE = {"R": "In this collection every description belongs to a function that its author had already written. A short description leaves some points open, so different functions fit it, but only one of them is the author's. Every solved case below shows the description, the header, calls, two possible results, and which of them the author's function really returns. See how the authors mean their descriptions: which items they take, the order and the form of the result, what comes back if nothing is found.",
        "C": "In this collection every description belongs to a function that its author had already written. A short description leaves some points open, so different functions fit it, but only one of them is the author's. Every solved case below shows the description, the header, two programs, and which of them returns the same results as the author's function. See how the authors mean their descriptions: which items they take, the order and the form of the result, what comes back if nothing is found."}
LAST = {"R": "The author's function returns:", "C": "Same results as the author's function:"}; ASK = {"R": "Which result does the author's function return? Answer with one letter: A or B.", "C": "Which program returns the same results as the author's function? Answer with one letter: A or B."}
def solved():
    """Per task the right result and the best supported wrong one."""
    out = []
    for m in ("orig", "short2"):
        D = {}
        for k, c in C[m].items(): D.setdefault(k.split("|")[0], []).append(c)
        for t, L in D.items():
            if not wanted(m, t): continue
            ref = LAB[m][t]["ref"]; support = {}  # present answer: 1; a rival: its share of the votes and of the completions relative to the present answer
            for c in L: support[c["old"]] = 1.0; support[c["new"]] = max(support.get(c["new"], -9), 1 + (c["votes"] + (signal(c, "P") or 0)) / 2)
            bad = [r for r in sorted(support, key=lambda r: -support[r]) if key(r) != key(ref)]
            if bad: out.append((m, t, ref, bad[0]))
    return out
if __name__ == "__main__":
    for m in C: programs(m)
    S = solved(); print(len(S), "solved cases", dict(Counter(m for m, *_ in S)), "| results with a program", len(PROGRAM), "of", sum(map(len, NEED.values())))
    todo = [(m, k, c) for m in C for k, c in C[m].items() if wanted(m, k.split("|")[0])]; print(len(todo), "comparisons", dict(Counter(m for m, *_ in todo)))
    for kind, n in (("R", 100), ("C", 70)):
        rows = []
        for r in range(3):
            for f in range(5):
                rng = random.Random(f"{kind}|{r}|{f}"); pool = [x for x in S if fold(x[1]) != f]; rng.shuffle(pool); part = []
                for m, t, good, bad in pool:
                    first = rng.random() < 0.5; text = case(kind, m, t, *((good, bad) if first else (bad, good)))
                    if text and len(text) < (1500 if kind == "R" else 2200): part.append(f"{text}\n{LAST[kind]} {'A' if first else 'B'}")
                    if len(part) == n: break
                prefix = f"{RULE[kind]}\n\nSolved cases:\n\n" + "\n\n".join(part) + "\n\nThe next case:\n\n"
                for m, k, c in todo:
                    t = k.split("|")[0]
                    if fold(t) != f: continue
                    for order in ("old first", "new first"):
                        text = case(kind, m, t, *((c["old"], c["new"]) if order == "old first" else (c["new"], c["old"])))
                        if text: rows.append({"id": f"{kind}|{r}|{order}|{m}|{k}", "messages": [{"role": "user", "content": f"{prefix}{text}\n\n{ASK[kind]}"}]})
        with open(f"{H23}/in_{kind}.jsonl", "w") as file: file.writelines(json.dumps(x) + "\n" for x in rows)
        print(kind, len(rows), "prompts,", len(part), "cases in the last prefix; longest", max(len(x["messages"][0]["content"]) for x in rows), "characters")
        if kind == "R": print(rows[700]["messages"][0]["content"][:1500]); print("[...]"); print(rows[700]["messages"][0]["content"][-900:])
        else: print(rows[700]["messages"][0]["content"][-1500:])
