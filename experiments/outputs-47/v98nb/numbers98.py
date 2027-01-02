"""Measured numbers of version 98 for the report -> numbers98.json: those of version 97 (../v97nb/numbers97.json: its signals are the same, because step 9b only acts at the end), changed by the answers in which version 98 differs, and a new last row in the table of steps.
The counts are taken from the CSVs, the logs of collect89.py (TAG _v98) and the blind verdicts (read98/verdicts98.json: version 97's verdicts and the new ones, {task: better|worse|both|open}, compared with version 87). measured98.json: "NEW98" (table of versions), "STEP98" (table of steps), "KNOWN98", "SCORE97" (or "not uploaded"), after an upload "score98".
Usage: numbers98.py. Generative AI usage: written with Claude."""
import json, os, re, sys; from pathlib import Path
H = Path(__file__).resolve().parent; O = H.parent; os.environ["TAG"] = "_v98"; sys.argv = ["x"]; sys.path.insert(0, str(O / "v89nb"))
from score89 import *
N = json.load(open(O / "v97nb/numbers97.json")); M = json.load(open(H / "measured98.json")); v87, v92, v97, v98 = (read(str(O / f"submission-v{n}.csv")) for n in (87, 92, 97, 98)); K = V.K
differ = lambda a, b: sorted((t for t in a if K(a[t]) != K(b[t])), key=lambda t: int(t[5:])); diff = differ(v98, v97); own_ = json.load(open(O / "v89nb/own89.json")); W97, W98 = json.load(open(O / "v97nb/read97/verdicts97.json")), json.load(open(H / "read98/verdicts98.json"))
C97, C98 = (json.load(open(O / f"v89nb/cache/comp_{'test'}{t}.json")) for t in ("_v97", "_v98")); assert C97.keys() == C98.keys() and all(C97[k]["evidence"] == C98[k]["evidence"] for k in C97), "the signals of version 98 are not those of version 97"
assert all(not own_[t] for t in diff), "step 9b only concerns exact descriptions"; assert all(t[5:] in W98 for t in diff), "read the new changes first"
ch97, ch98 = differ(v97, v87), differ(v98, v87); N["CHANGED"] = len(ch98); N["EXCH"] = sum(not own_[t] for t in ch98); count = {x: N[k] for x, k in (("better", "EXBETTER"), ("worse", "EXWORSE"), ("both", "EXBOTH"))}; opened = int((re.findall(r"(\d+) 題無法", N["EXOPENTEXT"]) or ["0"])[0]); count["open"] = opened
for t in diff:
    if t in ch97: count[W97[t[5:]]] -= 1
    if t in ch98: count[W98[t[5:]]] += 1
assert min(count.values()) >= 0 and sum(count.values()) == N["EXCH"], count
N.update(EXBETTER=count["better"], EXWORSE=count["worse"], EXBOTH=count["both"], EXOPENTEXT="".join(f"、{n} 題無法從敘述決定" for n in [count["open"]] if n), EXBOTHTEXT="".join(f"、{n} 題兩者都錯" for n in [count["both"]] if n), DIFF98=len(diff), KN89=sum(K(v98[t]) == K(V.V85[t]) for t in KN), DIFF94=len(differ(v98, v92)))
read_ok = sum(K(v98[t]) in OK[t] for t in READ); lab = {m: re.findall(rf"(?m)^{m}: V87 (\d+) -> (\d+) of 128 \| better ([\d ]*)\| worse ?([\d ]*)$", (O / f"v89nb/cache/log_v98_{m}.log").read_text())[-1] for m in ("style", "orig")}; assert not lab["orig"][3].strip(), "a labelled short description gets worse"
assert (N["V89S"], N["V89O"]) == (int(lab["style"][1]), int(lab["orig"][1])); before = N["ABLATION"].split("\n"); last = [x.strip().strip("*") for x in before[-1].strip("|").split(" | ")]; assert last[0].endswith("（最終系統）")
N["ABLATION"] = "\n".join(before[:-1] + ["| " + " | ".join([last[0].replace("（最終系統）", "（版本 97）")] + last[1:]) + " |", f"| **＋{M['STEP98']}（最終系統）** | **{read_ok}** | **{lab['style'][1]}** | **{lab['orig'][1]}** |"])
log = (O / "v89nb/cache/log_v98_test.log").read_text(); agree, steps = re.search(r"try every step agree for (\d+) of (\d+)", log).groups(); N.update(STEPTASKS=int(steps), STEPAGREE=int(agree), SCORE97=M["SCORE97"], SCORE98=M.get("score98", "（尚未上傳）"), NEW98=M["NEW98"], KNOWN94=M["KNOWN98"])
json.dump(N, open(H / "numbers98.json", "w"), ensure_ascii=False, indent=1); print("different from version 97:", " ".join(t[5:] for t in diff) or "none"); print("\n".join(N["ABLATION"].split("\n")[-3:])); print({k: N[k] for k in ("SCORE95", "SCORE97", "SCORE98", "KN89", "CHANGED", "DIFF94", "DIFF98", "EXCH", "EXBETTER", "EXWORSE", "EXBOTH", "EXBOTHTEXT", "EXOPENTEXT", "OWNCH", "STEPTASKS", "STEPAGREE", "V89O", "V89S")})
