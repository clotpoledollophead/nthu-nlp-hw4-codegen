"""Test tasks where a list comes with a number that looks like its length: is the number ever different from the real length, and does V80 use it? Written with Claude."""
import ast, csv, json, re
import style79 as S
F = {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open("../submission-v80.csv"))}
def ev(s):
    try: return ast.literal_eval(s)
    except Exception: return None
hit = 0; pairs = 0
for t in F:
    r = S.test[t]; m = re.search(r"def \w+\((.*?)\)", r["prompt"]); names = [x.split(":")[0].split("=")[0].strip() for x in m.group(1).split(",")] if m else []
    I = [ev(s) for s in r["inputs"]]; I = [x if isinstance(x, tuple) else (x,) for x in I if x is not None]
    if not I or any(len(x) != len(I[0]) for x in I): continue
    for i in range(len(I[0])):
        if not all(isinstance(x[i], (list, tuple, str)) for x in I): continue
        for j in range(len(I[0])):
            if j == i or not all(isinstance(x[j], int) and not isinstance(x[j], bool) for x in I): continue
            eq = [x[j] == len(x[i]) for x in I]; nm = names[j] if j < len(names) else "?"
            lenlike = re.fullmatch(r"(n|m|size|length|len|l|arr_size|N|M|n1|n2|m1|len_arr|array_size|\w*(size|len|length))", nm or "") is not None
            if sum(eq) >= 1: pairs += 1
            if (sum(eq) >= 1 or lenlike) and not all(eq):
                hit += 1; print(f"== {t[5:]} {nm} [{sum(eq)}/{len(eq)} equal] {S.D(r)[17:230]}".replace("\n", " ")); print("    ", str(r["inputs"])[:330], "->", json.dumps(F[t])[:160])
print("list + length pairs", pairs, "| with a mismatch", hit)
