"""E252, third kind of rules (12-23 23:59): RC = the rewording prompt of E251 with only the rule cards that the model chose for this description (E257), instead of all 25 rules (RA) or the rules written by Qwen3.5-9B (RB).
Reason: with all 25 rules in the prompt the judge of E254 became worse. Usage: cards252.py OUT.jsonl [own] -> in_rules.jsonl plus the RC prompts (labelled tasks; own = test tasks in the own wording). Written with Claude."""
import os, sys; OUT2, OWN2 = os.path.abspath(sys.argv[1]), "own" in sys.argv; sys.argv = [sys.argv[0], "none"]; sys.path.insert(0, "../e257"); from make257 import *
F2 = choices(); H2c = Path(__file__).resolve().parent; tag = "test" if OWN2 else "orig"; rows = []
for t in [json.loads(l)["id"].split("|")[1] for l in open(O / f"e251/reword_{'own' if OWN2 else 'lab'}.jsonl")]:
    m = ask1(ROW[t])[0]["content"]; a, b = m.rsplit("\n\nNow write the exact version", 1)
    rows.append({"id": f"RC|{tag}|{t}|all", "n": 4, "messages": [{"role": "user", "content": a + "\n\n" + block2(F2[tag, t]) + "\n\nNow write the exact version" + b.replace("Judge from the examples, and from the results in them,", "Judge from the examples, the results in them and the rules,")}]})
old = open(H2c / ("in_rules_own.jsonl" if OWN2 else "in_rules.jsonl")).read() if (H2c / ("in_rules_own.jsonl" if OWN2 else "in_rules.jsonl")).exists() else ""
open(OUT2, "w").write(old + "".join(json.dumps(r) + "\n" for r in rows)); print(len(rows), "prompts with chosen rules added to", old.count("\n")); print(rows[0]["messages"][0]["content"][-1900:])
