"""E352, second step (runs only if the first one passes its rule 1): the easier calls are worked out without seeing the two results. The judge that compares two results takes over a wrong value easily; on a call with three small numbers a careful reader can say what comes back before
seeing any program's answer (commit first, 2607.05904). Qwen3.5-9B, no hidden reasoning, four answers per call, up to 900 tokens; precise descriptions with the explanation of E326, short ones with the chosen rules of the comparison.
Signal HE = share of the answers that give the new result minus the share that give the present one, over the (at most two) easier calls of a comparison.
Usage: hand352.py ask -> hand_in.jsonl;   hand352.py score BASE NAME -> field "easy_hand" in copies comp_MODE{NAME}.json and the separations. Written with Claude."""
import ast, json, os, re, sys
from collections import defaultdict
H = os.path.dirname(os.path.abspath(__file__)); NB = f"{H}/../v89nb"; STAGE, *REST = sys.argv[1:]; J = lambda p: [json.loads(l) for l in open(p)] if os.path.exists(p) else []; MODES = [m for m in ("test", "orig", "style", "short2") if os.path.exists(f"{H}/pairs_{m}.json")]
WORK = """Work out by hand what the function returns for this call:

{call}

Go through the description phrase by phrase and note briefly what every phrase means for these arguments. Then work through the call step by step. Do not write a program. End with one line:
Result: VALUE
where VALUE is a Python literal with the exact type, order and form."""
def norm(v):
    if isinstance(v, (set, frozenset)): return sorted((norm(x) for x in v), key=lambda x: json.dumps(x, sort_keys=True))
    if isinstance(v, (list, tuple)): return [norm(x) for x in v]
    if isinstance(v, dict): return {k if isinstance(k, str) else json.dumps(norm(k)): norm(x) for k, x in v.items()}
    return round(float(v), 9) if isinstance(v, (int, float)) and not isinstance(v, bool) else v
def value(text):
    try: return json.dumps(norm(ast.literal_eval(text)), sort_keys=True)
    except Exception: return None
if STAGE == "ask":
    rows, facts = {}, re.search(r'FACTS = """(.*?)"""', open(f"{NB}/cache/nb92_src_nf.py").read(), re.S).group(1)
    for m in MODES:
        P = json.load(open(f"{H}/pairs_{m}.json")); heads = {}
        for r in J(f"{H}/judge_in_{m}_facts.jsonl"): heads.setdefault(r["id"].rsplit("|", 1)[0].split("|", 1)[1], r["messages"][0]["content"])
        for k, p in P.items():
            text = heads[k]; head = text.split("\n\nTwo programs were written for this description.")[0]; name = re.findall(r"def (\w+)\(", head)[-1]; rules = re.search(r"\n\nHow such phrases are meant.*?(?=\n\n)", text, re.S)
            extra = "\n\n" + facts if facts in text else rules.group(0) if rules else ""
            for c in p["calls"]: rows.setdefault(f"{m}|{k.split('|')[0]}|{c}|{hash_ if (hash_ := len(extra)) else 0}", head + extra + "\n\n" + WORK.format(call=name + re.sub(r",\s*\)$", ")", c)))
    open(f"{H}/hand_in.jsonl", "w").write("".join(json.dumps({"id": i, "messages": [{"role": "user", "content": t}], "n": 4}, ensure_ascii=False) + "\n" for i, t in rows.items())); print(len(rows), "calls to work out"); t = list(rows.values()); print(t[len(t) // 3][:2600]); print("-" * 30); print(t[-1][:1800])
if STAGE == "score":
    BASE, NAME = REST; A = defaultdict(list); bad = total = 0
    for r in J(f"{H}/hand_out.jsonl"):
        m, t, c, _ = r["id"].split("|", 1)[0], r["id"].split("|")[1], "|".join(r["id"].split("|")[2:-1]), 0
        for x in r["texts"]:
            v = re.findall(r"(?im)^\W*result\W*?:[ \t]*(.+?)[ \t]*$", x); v = value(v[-1].strip("`* ")) if v else None; total += 1; bad += v is None; A[m, t, c].append(v)
    print(total, "answers,", bad, "without a value"); S = {}
    for m in MODES:
        own = json.load(open(f"{NB}/cache/comp_{m}_e352f.json"))
        for k, p in json.load(open(f"{H}/pairs_{m}.json")).items():
            t = k.split("|")[0]; s = []
            for i, c in enumerate(p["calls"]):
                a, b = value(p["old"][str(i)]), value(p["new"][str(i)]); s += [(x == b) - (x == a) for x in A.get((m, t, c), []) if x is not None] if a != b else []
            if s: S[m, t, own[k]["new"], own[k]["old"]] = sum(s) / len(s)
    for m in MODES:
        f = f"{NB}/cache/comp_{m}{BASE}.json"
        if not os.path.exists(f): continue
        C = json.load(open(f)); n = 0
        for k, c in C.items():
            v = S.get((m, k.split("|")[0], c["new"], c["old"]))
            if v is not None: c["easy_hand"] = v; n += 1
        json.dump(C, open(f"{NB}/cache/comp_{m}{NAME}.json", "w")); print(m, "signal HE for", n, "of", len(C), "comparisons")
