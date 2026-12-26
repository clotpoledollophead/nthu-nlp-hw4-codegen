"""Checks the self-contained answers: every work cited in an answer is in the reference list of the same answer, and every entry of the list is cited (or its model is named) there. Usage: python3 check_refs.py. Written with Claude."""
import re
from pathlib import Path
H = Path(__file__).resolve().parent; bad = 0
for n in range(1, 5):
    s = (H / f"s{n}.md").read_text(encoding="utf-8"); head, tail = s.split(" 參考文獻**\n"); refs = [l[2:] for l in tail.split("\n") if l.startswith("- ")]
    listed = {}
    for r in refs:
        m = re.match(r"([A-Z][\w-]+)[^(]*\((\d{4})\)", r)
        listed[(m[1], m[2]) if m else (r.split("（")[0], "")] = r
    cited = {(a, y) for a, y in re.findall(r"([A-Z][\w-]+)(?: et al\.| & [A-Z][\w-]+| Team| Seed)?(?:（|, )(\d{4})(?=[）；，、; ）]| )", head)}
    for c in sorted(cited - set(listed)): print(f"question {n}: cited but not listed", c); bad += 1
    for k, r in listed.items():
        if k not in cited and not (k[1] == "" and k[0].replace("-Chat", "") in head):
            name = re.search(r"\)\. ([\w-]+)", r); print(f"question {n}: listed, not cited:", r[:90], "| name in text:", bool(name and name[1].rstrip(":") in head))
    print(f"question {n}: {len(refs)} entries, {len(cited)} works cited")
