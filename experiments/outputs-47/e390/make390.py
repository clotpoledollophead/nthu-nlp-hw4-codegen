"""E390: programs that find the result by trying out the steps. For descriptions that tell of steps made one after another (question of step 9, E383) Qwen3.5-9B writes the function once more as an exhaustive search: a helper that gives every state after ONE step, then a visit of all reachable states, no formula.
Idea: Thought of Search (Katz et al., arXiv:2404.11833): the model only writes the successor function and the goal test as code, a plain search does the rest; 24 game, crosswords, BlocksWorld and PrOntoQA are solved completely with GPT-4. The follow-up (arXiv:2408.11326) says that small models did poorly at this.
Difference to V62 (Qwen3-8B, "deliberately naive" reference programs as votes for all uncertain tasks): only descriptions with steps, the one-step function is asked for, Qwen3.5-9B, eight programs.
The same text for every task. Usage: make390.py ask -> in_ask.jsonl (steps question for the precise descriptions without a comparison, to have more tasks with a known result); make390.py search OUT_ASK.jsonl -> in_search.jsonl (ids MODE|TASK). Written with Claude."""
import json, os, re, sys; ARG = sys.argv[1:]; sys.argv = ["x"]; HERE = os.path.dirname(os.path.abspath(__file__)); O7 = os.path.dirname(HERE); os.chdir(f"{O7}/e240"); sys.path[:0] = [f"{O7}/e240", f"{O7}/e233", f"{O7}/e213", f"{O7}/e221", f"{O7}/e216"]
from prep240 import *
number = lambda t: int(t.split("/")[1]); own = json.load(open(f"{O7}/v89nb/own89.json")); L = json.load(open(f"{O7}/v89nb/cache/lab89.json"))["style"]; src = open(f"{O7}/v97nb/nb97_src.py").read()
ASK = re.search(r'(?s)^STEPS_ASK = """(.*?)"""$', src, re.M)[1]; TOLD = {"test": "9 134 138 147 158 218 323 350 386 469 838 856 899 934".split(), "style": "584 595 721 740".split()}  # E383, one of two answers says yes
SEARCH = """Write the complete Python function `{entry}`.

The description tells of steps that are made one after another. Do not use a formula, a shortcut or the known solution of a similar problem: small differences in the wording change the result. Let the program find the result by trying out the steps:
1. One helper function returns every state that a given state can become by ONE step. Keep to the words of the description (what is taken, from where, where it goes). Whatever the description leaves free, such as which item or which place, is chosen anew in every step, so the helper must try all choices.
2. Starting from the given inputs, visit all states after one step, then all states after two steps, and so on, and remember the states you have seen so that the search ends. If a step leaves no choice, the search is a plain simulation.
3. Read the result off the states that you reached. Say that something is impossible only if the search ended without reaching it.

Follow every detail of the description exactly (return value and type, ordering, bounds, edge cases). Give the final code in one ```python block with the imports it needs and no tests or examples."""
row = lambda m, t: ROW[t] if m == "test" else VAL[t]; dis = lambda m: {k.split("|")[0] for k in json.load(open(f"{O7}/v89nb/cache/comp_{m}_su.json"))}
if ARG[0] == "ask":
    jobs = [("test", t) for t in sorted((t for t in own if not own[t]), key=number) if t not in dis("test")] + [("style", t) for t in sorted(L, key=number) if t not in dis("style")]
    open(f"{HERE}/in_ask.jsonl", "w").write("".join(json.dumps({"id": f"{m}|{t}", "messages": [{"role": "user", "content": row(m, t)["prompt"].rstrip() + "\n\n" + ASK}]}) + "\n" for m, t in jobs)); print(len(jobs), "descriptions to ask;", sum(m == "test" for m, _ in jobs), "test")
else:
    yes = lambda x: (f := re.findall(r"(?i)answer\W{0,6}(yes|no)\b", x)) and f[-1].lower() == "yes"; more = [r["id"] for r in map(json.loads, open(ARG[1])) if any(yes(x) for x in r["texts"])]
    ids = [f"{m}|MBPP/{t}" for m, T in TOLD.items() for t in T] + more; out = []
    for i in ids: m, t = i.split("|"); r = row(m, t); out.append({"id": i, "messages": [{"role": "user", "content": g["with_calls"](r) + "\n\n" + SEARCH.format(entry=r["entry_point"])}], "n": 8, "answer": 1536})
    open(f"{HERE}/in_search.jsonl", "w").write("".join(json.dumps(x) + "\n" for x in out)); print(len(out), "descriptions with steps:", " ".join(ids)); print(out[10]["messages"][0]["content"])
