"""Copies the slower looks (step 11) that version 95 asked in addition into the comparison files of later experiments, matched by task and results; answers that are already there stay. Usage: addthink95.py FROM_TAG MODE:TAG [MODE:TAG ...]. Written with Claude."""
import json, os, sys; from pathlib import Path
C = Path(__file__).resolve().parents[1] / "v89nb/cache"; name = lambda k, c: (k.split("|")[0], c["new"], c["old"]); has = lambda t: any(v for v in (t or {}).values())
for x in sys.argv[2:]:
    mode, tag = x.split(":"); f = C / f"comp_{mode}{tag}.json"
    if not f.exists(): print(x, "does not exist"); continue
    src = {name(k, c): c["think"] for k, c in json.load(open(C / f"comp_{mode}{sys.argv[1]}.json")).items() if has(c["think"])}; comp = json.load(open(f)); new = []
    for k, c in comp.items():
        if not has(c["think"]) and name(k, c) in src: c["think"] = src[name(k, c)]; new.append(k[5:])
    f.with_suffix(".new").write_text(json.dumps(comp)); os.replace(f.with_suffix(".new"), f); print(x, len(new), "slower looks added:", " ".join(new))
