"""E465: can the pipeline's own models fix task 603 (description "lucid numbers", function name get_ludic) with one general instruction and more room to think?  Usage: make465.py.
Arms: general = the original description + a general instruction that names no task and no term; longer = the original description + the plain request of E464 (only more thinking); word = the right word in the description (a test of
knowledge only, never used in a prompt of the pipeline) + the general instruction.  Generative AI usage: written with help from Claude."""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); ROWS = {r["id"].split("|")[0]: r for r in map(json.loads, open(f"{H}/../e464/in_know.jsonl"))}
plain = ROWS["plain"]["messages"][0]["content"]; last = "Write the complete function in one Python code block. It has to work for every input."; assert plain.endswith(last)
GENERAL = """Before you write the function:
(1) Compare the description with the function name. If a word in the description looks like a slip for a similar word, such as a typo or a mixed-up term, say which word is meant and work with that one.
(2) If the task names a known term without defining it, write down its definition and the first results that you remember for it.
(3) Work through your method by hand on small inputs and compare it with what you remember. If they disagree, correct the method and check it again.
Then write the complete function in one Python code block. It has to work for every input."""
old = "Write a function to get all lucid numbers smaller than or equal to a given integer."; assert old in open(f"{H}/../../data/train.jsonl").read()
original = plain.replace("ludic numbers", "lucid numbers", 1); assert original.startswith(old)
arms = {"general": (original[:-len(last)] + GENERAL, 12), "longer": (original, 6), "word": (plain[:-len(last)] + GENERAL, 6)}
with open(f"{H}/in_fix.jsonl", "w") as f:
    for a, (p, n) in arms.items(): f.write(json.dumps({"id": f"{a}|MBPP/603", "messages": [{"role": "user", "content": p}], "n": n}) + "\n")
print(open(f"{H}/in_fix.jsonl").read()[:1500])
