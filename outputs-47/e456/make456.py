"""E456: the slower look of step 11, but after both advocates of E453 have spoken. Description, results, chosen rules and the question are those of version 101; between them stand the two explanations of the other model. Only comparisons with at least one kind of evidence (J, P, T, D35, D8) for the other result are asked.
Usage: make456.py SPEAKER (q3 or q35, the model that spoke; the other one judges) -> in_slow_SPEAKER.jsonl, ids MODE|TASK|NUMBER|ORDER|SAMPLE. One text for all tasks. Generative AI usage: written with help from Claude."""
import io, contextlib, json, os, re, sys
H6 = os.path.dirname(os.path.abspath(__file__)); O6 = os.path.dirname(H6); speaker = sys.argv[1]; sys.path[:0] = [f"{O6}/e453", f"{O6}/night"]; buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    import make453 as M; import eval445 as E
s = open(f"{O6}/v101nb/nb101_src.py").read(); PICK = M.text_of("PICK"); FOLLOW = re.search(r'(?m)^FOLLOW = "(.*)"$', s)[1]
S = {r["id"]: r["texts"] for r in map(json.loads, open(f"{O6}/e453/out_speak_{speaker}.jsonl"))}; D = json.load(open(f"{O6}/e453/d453.json")); clean = lambda x: " ".join(x.split())[:900] or "No reading leads to this result."
new = {}  # J, P, T of the comparisons, found by task and new result; the second round of E455 comes last
F = {(m, k.split("|")[0], c["new"]): E.F_new[m][k] for m in ("orig", "short2", "test") for k, c in E.NEW_[m].items()}
if os.path.exists(f"{O6}/e455/features455.json"): F.update({tuple(k.split("\t")): v for k, v in json.load(open(f"{O6}/e455/features455.json")).items()})
L, n, asked = [], 0, {"orig": 0, "short2": 0, "test": 0}
for i, d in M.heads():
    m, t = i.split("|")[:2]; f = F.get((m, t, d["new"]), {}); signs = [f.get(x) for x in ("J", "P", "T")] + (D.get(f"{m}|{t}|{d['new']}") or [None, None]); n += 1
    if not any(x is not None and x > 0 for x in signs): continue
    asked[m] += 1
    for o in d["heads"]:
        if f"{i}|{o}|A" not in S or f"{i}|{o}|B" not in S: continue
        for k in (0,): L.append({"id": f"{i}|{o}|{k}", "n": 1, "messages": [{"role": "user", "content": "\n\n".join([d["heads"][o], M.HEARD.format(a=clean(S[f"{i}|{o}|A"][k]), b=clean(S[f"{i}|{o}|B"][k])), PICK.format(rule=FOLLOW if d["rules"] else "")])}]})
open(f"{H6}/in_slow_{speaker}.jsonl", "w").write("".join(json.dumps(x) + "\n" for x in L)); print(speaker, "speaks |", n, "comparisons, asked:", asked, "|", len(L), "prompts | longest", max((len(x["messages"][0]["content"]) for x in L), default=0))
