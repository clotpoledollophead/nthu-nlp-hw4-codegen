"""E381 (b): a judge that gives grades, after LLM-as-a-Verifier (arXiv:2607.05391): both results in one prompt, one criterion per prompt, first a short analysis, then a grade on a 20-point scale for each result; the grade is the expected value over the probabilities of the 20 letters, averaged over the criteria, both orders and two answers.
The model is Qwen3.5-9B, one of the three models. The sentence, header, calls and results are the ones of the present comparison (step 9), word for word; the same three criteria for every task.
Usage: make381.py -> in381_lab.jsonl, in381_prac.jsonl, in381_test.jsonl (short descriptions only). Written with Claude."""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); O = os.path.dirname(H); C = f"{O}/v89nb/cache"
own = json.load(open(f"{O}/v89nb/own89.json")); KEEP = set(json.load(open(f"{O}/e308/kept308_form.json")))
CRIT = {
"text": ("The description", "Rate whether the result keeps to what the description says: what is computed or counted, which items take part, the order and the special cases that it names. Go through the description phrase by phrase and work out the first call. Something that the description leaves open is no fault."),
"author": ("The author's program", "The description is the short summary that an author wrote for a small program of their own. Rate how likely it is that the author's program returns exactly this result. Think of the program that such a sentence, this function name and these parameter names usually stand for, with the usual definition of the named terms and the usual return value, and without extra steps that nobody mentioned."),
"calls": ("The calls", "The author chose these calls to show what the function does. Rate whether the result makes sense for them. Take the reading of the description that gives this result: do the inputs have a purpose under this reading (their kinds, lengths, order, repeated or special values), is every parameter needed, and do the calls show different cases?")}
ASK = """Judge the two results on one criterion only.

First write a short analysis of both results on this criterion, at most eight lines. Then rate each result with a letter from A to T:
A = certainly right on this criterion
B to D = right, with a small doubt
E to G = probably right
H to J = undecided, leaning to right
K to M = undecided, leaning to wrong
N to P = probably wrong
Q to S = wrong, with a small doubt
T = certainly wrong
Rate each result by itself: both may be right and both may be wrong. Use the whole scale.

End with these two lines:
<score_1> LETTER </score_1>
<score_2> LETTER </score_2>

Criterion: {name}
{text}"""
for name, mode, tag, keep in (("lab", "orig", "n92", lambda t: True), ("prac", "short2", "x", lambda t: t in KEEP), ("test", "test", "n92", lambda t: own[t])):
    D = {}
    for step in ("with_rules", "without_rules"):
        for r in map(json.loads, open(f"{C}/dump_{step}_{mode}_{tag}.jsonl")):
            if r["key"] in D or not keep(r["key"].split("|")[0]): continue
            x = r["messages"][0]["content"]
            for end in ("\n\nHow such phrases are meant in this collection of tasks", "\n\nCompare both results with the description"): x = x.split(end)[0]
            assert "Result A: " in x and "Result B: " in x, r["key"]; D[r["key"]] = x.replace("Result A: ", "Result 1: ").replace("Result B: ", "Result 2: ")
    with open(f"{H}/in381_{name}.jsonl", "w") as f:
        for k, x in D.items():
            for c, (title, text) in CRIT.items(): f.write(json.dumps({"id": f"{mode}|{k}|{c}", "messages": [{"role": "user", "content": x + "\n\n" + ASK.format(name=title, text=text)}]}) + "\n")
    print(name, len(D), "comparisons in one order,", len(D) * len(CRIT), "prompts,", len({k.split('|')[0] for k in D}), "tasks")
    if name == "prac": print(next(iter(D.values())) + "\n\n" + ASK.format(name=CRIT["author"][0], text=CRIT["author"][1]))
