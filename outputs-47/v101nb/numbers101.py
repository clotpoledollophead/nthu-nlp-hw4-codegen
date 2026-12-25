"""Measured numbers of version 101 for the report -> numbers101.json: those of version 100 (../v100nb/numbers100.json) with the last check of the yes/no answers (E414) and a new last row in the table of steps. Version 101 changes no prompt and no kind of evidence, so all signals have to be those of version 100 (checked here).
The counts come from the CSVs, the logs of collect89.py (TAG _v101) and the saved comparisons. measured101.json: "NEW101" (table of versions), "STEP101" (table of steps), "SCORE100", after an upload "score101". Usage: numbers101.py. Generative AI usage: written with Claude."""
import json, os, re, sys; from pathlib import Path
H = Path(__file__).resolve().parent; O = H.parent; os.environ["TAG"] = "_v101"; sys.argv = ["x"]; sys.path.insert(0, str(O / "v89nb"))
from score89 import *
N = json.load(open(O / "v100nb/numbers100.json")); M = json.load(open(H / "measured101.json")); v87, v92, v100, v101 = (read(str(O / f"submission-v{n}.csv")) for n in (87, 92, 100, 101)); K = V.K
differ = lambda a, b: sorted((t for t in a if K(a[t]) != K(b[t])), key=lambda t: int(t[5:])); diff = differ(v101, v100); own_ = json.load(open(O / "v89nb/own89.json"))
yes = lambda v: isinstance(v, list) and len(v) > 1 and all(isinstance(x, bool) for x in v); one = lambda v: yes(v) and len(set(v)) == 1; val = lambda v: json.loads(v) if isinstance(v, str) else v
assert all(one(v100[t]) and yes(v101[t]) and not one(v101[t]) for t in diff), "only one-sided yes/no answers may change"; assert not any(one(v101[t]) for t in v101), "a one-sided yes/no answer is left"
for m in ("test", "orig", "style"):
    a, b = (json.load(open(O / f"v89nb/cache/comp_{m}{t}.json")) for t in ("_v100", "_v101")); assert a.keys() == b.keys() and all(a[k]["evidence"] == b[k]["evidence"] and a[k]["new"] == b[k]["new"] for k in a), f"the signals of {m} are not those of version 100"
def sided(m):
    """Yes/no results that are the same for every call, over the answers of step 6 and their rivals: right ones, wrong ones, tasks."""
    S, ok, bad, tasks = {}, 0, 0, set()
    for k, c in json.load(open(O / f"v89nb/cache/comp_{m}_v101.json")).items(): S.setdefault(k.split("|")[0], [c["old"]]).append(c["new"])
    for t, r in S.items():
        for v in r:
            if one(val(v)): tasks.add(t); ref = L[m][t]["ref"] if m in L else None; ok += ref is not None and K(val(v)) == K(val(ref)); bad += ref is not None and K(val(v)) != K(val(ref))
    return ok, bad, tasks
so, ss, st = sided("orig"), sided("style"), sided("test"); refs = [val(x["ref"]) for x in L["orig"].values() if yes(val(x["ref"]))]; assert not any(map(one, refs)) and so[0] == ss[0] == 0, "a one-sided yes/no result is right"
changed = differ(v101, v87); assert N["EXCH"] == sum(not own_[t] for t in changed)
read_ok = sum(K(v101[t]) in OK[t] for t in READ); lab = {m: re.findall(rf"(?m)^{m}: V87 (\d+) -> (\d+) of 128 \| better ([\d ]*)\| worse ?([\d ]*)$", (O / f"v89nb/cache/log_v101_{m}.log").read_text())[-1] for m in ("style", "orig")}; assert not lab["orig"][3].strip(), "a labelled short description gets worse"
style, orig = int(lab["style"][1]), int(lab["orig"][1]); assert style == N["V89S"] and orig > N["V89O"] and read_ok == N["READ"], (style, orig, read_ok); better = {"MBPP/" + t for t in lab["orig"][2].split()}
N.update(YESNO=len(refs), ONESIDEDO=so[1], ONESIDEDS=ss[1], ONESIDEDT=len(st[2]), BEFOREO=N["V89O"], CHANGED=len(changed), DIFF101=len(diff), KN89=sum(K(v101[t]) == K(V.V85[t]) for t in KN), DIFF94=len(differ(v101, v92)))  # OWNCH and OWNGAIN stay: the report uses them for the rule "every kind of evidence has to agree"
N.update(V89O=orig, V89OX=N["V87OX"] + len(better - BE)); before = N["ABLATION"].split("\n"); last = [x.strip().strip("*") for x in before[-1].strip("|").split(" | ")]; assert last[0].endswith("（最終系統）")
N["ABLATION"] = "\n".join(before[:-1] + ["| " + " | ".join([last[0].replace("（最終系統）", "（版本 100）")] + last[1:]) + " |", f"| **＋{M['STEP101']}（最終系統）** | **{read_ok}** | **{style}** | **{orig}** |"])
N.update(SCORE100=M["SCORE100"], SCORE101=M.get("score101", "（尚未上傳）"), NEW101=M["NEW101"]); json.dump(N, open(H / "numbers101.json", "w"), ensure_ascii=False, indent=1); print("different from version 100:", " ".join(t[5:] for t in diff) or "none"); print("\n".join(N["ABLATION"].split("\n")[-3:]))
print({k: N[k] for k in ("SCORE98", "SCORE100", "SCORE101", "YESNO", "ONESIDEDO", "ONESIDEDS", "ONESIDEDT", "KN89", "CHANGED", "DIFF94", "DIFF101", "EXCH", "OWNCH", "V89O", "V89OX", "V89S", "OWNGAIN")})
