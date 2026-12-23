"""What do references return when nothing is found or the input is invalid? Evidence: the wording of the test descriptions and the reference programs of train and dev. Written with Claude."""
import ast, csv, json, re
import style79 as S
F = {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open("../submission-v80.csv"))}
print("== test descriptions that name the value for 'nothing found / impossible / invalid'")
for t in F:
    r = S.test[t]; d = " ".join(S.D(r).split())
    m = re.search(r"(?:-1|\bNone\b|\bFalse\b|\bNULL\b|empty (?:list|string|tuple)|\bzero\b|\b0\b)[^.;,]*\b(?:if|when|for|on)\b[^.;]*|\bor (?:-1|None|False|0)\b[^.;]*|otherwise (?:-1|None|0|an empty \w+)", d)
    if m: print(f"  {t[5:]} {re.search(r'def (.*?):', r['prompt']).group(1)[:60]} | ...{m.group(0)[:110]} | {d[17:120]}")
print("\n== test tasks whose V80 answer contains None, -1 or '' for some call but where the description does not say so")
for t, o in F.items():
    r = S.test[t]; d = " ".join(S.D(r).split())
    if any(x is None or x == -1 and not isinstance(x, bool) or x == "" for x in o) and not re.search(r"-1|\bNone\b", d): print(f"  {t[5:]} {re.search(r'def (.*?):', r['prompt']).group(1)[:50]} | {d[17:150]} | {str(r['inputs'])[:140]} -> {json.dumps(o)[:80]}")
print("\n== train + dev references: every 'return None / -1 / False / \"...\"' or a bare return inside a branch")
for f in ("train", "dev"):
    for l in open(f"../../data/{f}.jsonl"):
        r = json.loads(l); c = r.get("code") or ""
        hits = [x.strip() for x in c.splitlines() if re.search(r"return\s*(None|-1|\(?-1\)?|''|\"\"|\[\])?\s*;?\s*$", x) or re.search(r"return\s*\(?['\"]", x)]
        if hits: print(f"  {r['task_id'][5:]} {' '.join((r.get('prompt') or r.get('text') or '').split())[:140]} | {hits[:3]}")
