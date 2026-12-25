"""E396: the comparisons that the slower look is asked for. ask1.json (first stage, for rule 1): close comparisons of the practice set and the labelled tasks in which the two quick kinds of evidence disagree and exactly one result is right, plus the ones both favour (their answers exist). ask2.json (second stage, for rules 2 to 4): every close
comparison of the tasks whose score can change, and every close one of the test's short descriptions. Written with Claude."""
import os, sys, json; H7 = os.path.dirname(os.path.abspath(__file__)); O7 = os.path.dirname(H7); __file__ = f"{H7}/count396.py"; exec(compile(open(__file__).read().split("if __name__ == \"__main__\":")[0], "count396", "exec"), globals())
skip = json.load(open(f"{H7}/skip396.json")); one, two = {}, {}
for m in ("short2", "orig", "test"):
    R = [(t, k, y, J, P, T) for t, k, y, J, P, T, tot in rows(m) if tot >= math.log(1 / 9) - 1e-9 or lo(J) + lo(P) >= math.log(1 / 9) - 1e-9]; new = lambda k: D[m][k]["new"]
    if m != "test": one[m] = [[t, new(k)] for t, k, y, J, P, T in R if (J > 0 and P > 0) or ((J > 0) != (P > 0) and y in ("right", "wrong") and not (m == "orig" and t in BE))]
    two[m] = [[t, new(k)] for t, k, y, J, P, T in R if m == "test" or t not in skip[m]]
    print(m, "close", len(R), "| first stage", len(one.get(m, [])), "| second stage", len(two[m]), "| of these T known", sum(r[5] is not None for r in R))
json.dump(one, open(f"{H7}/ask1.json", "w")); json.dump(two, open(f"{H7}/ask2.json", "w"))
