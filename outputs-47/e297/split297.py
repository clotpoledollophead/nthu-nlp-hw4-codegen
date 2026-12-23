"""Turns answers with several readings into one program per text (id stays the same, "reading" keeps the place in the answer). Usage: split297.py OUT IN [IN ...]. Written with Claude."""
import json, re, sys
rows = []; n = [0, 0, 0, 0, 0]
for f in sys.argv[2:]:
    for r in map(json.loads, open(f)):
        texts, place = [], []
        for x in r["texts"]:
            B = re.findall(r"```(?:python|py)?[ \t]*\n(.*?)(?:\n```|\Z)", x, re.S); B = [b for b in B if "def " in b][:4]; n[len(B)] += 1
            for i, b in enumerate(B): texts.append("```python\n" + b + "\n```"); place.append(i + 1)
        rows.append({"id": r["id"], "texts": texts, "reading": place})
open(sys.argv[1], "w").write("".join(json.dumps(r) + "\n" for r in rows)); print(len(rows), "tasks; answers with 0/1/2/3/4 programs:", n)
