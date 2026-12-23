"""Splits answers of *_both.jsonl into one file per wording. Usage: split249.py ANSWERS.jsonl (e.g. test_both_q35.jsonl -> test_list_q35.jsonl, test_why_q35.jsonl). Written with Claude."""
import json, sys
for p in sys.argv[1:]:
    out = {}
    for l in open(p): r = json.loads(l); kind, r["id"] = r["id"].split("~", 1); out.setdefault(kind, []).append(json.dumps(r) + "\n")
    for kind, L in out.items(): open(p.replace("_both_", f"_{kind}_"), "w").writelines(L); print(p, kind, len(L))
