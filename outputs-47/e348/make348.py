"""E348: programs written down again from the author's sentence. The judge text of E326 (every phrase stands for something the program does, the calls are ordinary, names can be wrong) moved the comparisons of the exact descriptions in the right direction; here the
writers get the same facts. The task is turned around: not "solve this", but "the author described a finished program in one sentence: write this program down again, phrase by phrase". The same text for every task, the description itself is unchanged.
Uses: new results for the comparisons of step 9, and (witness A) the share of these programs behind each result. -> in_test.jsonl (182 exact test descriptions whose programs disagree), in_lab.jsonl (59 labelled tasks in their exact wording), in_agreed.jsonl
(the 162 exact test descriptions on which all programs agree, only for later). Usage: make348.py. Written with Claude."""
import json, sys; sys.argv = ["x"]; sys.path[:0] = ["../e213", "../e221"]
from common213 import *
H = Path(__file__).resolve().parent; C = {m: json.load(open(O / f"v89nb/cache/comp_{m}_n92.json")) for m in ("test", "style")}; own = json.load(open(O / "v89nb/own89.json")); S = json.load(open(O / "v89nb/cache/lab89.json"))
ASK = """The author of this description had a finished program at hand and put into one sentence what it returns. Write that program down again.

Go through the description phrase by phrase and say for each phrase which line of the program the author was describing. Every phrase stands for something that the program really does, also a phrase that looks odd, unnecessary or contradictory. The calls are ordinary calls of the program, none of them is a mistake: if an argument is not of the kind that the description speaks of first, the program has a line for it, and a phrase describes this line. The program takes every argument as it is given, even if its value does not fit its meaning. The names of the function and of its parameters are older than the description and can be wrong: where a name and the description disagree, the description counts. If the description asks for a smallest or largest number of something and you are not sure of a formula, compute it by trying all possibilities.

Then give the complete Python function `{entry}` in one ```python block with the imports it needs, without tests or examples. Keep it as short and direct as a program for beginners, and add no checks that the description does not mention."""
def chat(row): return [{"role": "user", "content": g["with_calls"](row) + "\n\n" + ASK.format(entry=row["entry_point"])}]
num = lambda t: int(t[5:]); dis = {m: sorted({k.split("|")[0] for k in C[m] if m != "test" or not own[k.split("|")[0]]}, key=num) for m in C}
def save(name, rows): (H / name).write_text("".join(json.dumps(r) + "\n" for r in rows)); print(name, len(rows))
save("in_test.jsonl", [{"id": f"test|{t}", "n": 4, "messages": chat(ROW[t])} for t in dis["test"]]); save("in_lab.jsonl", [{"id": f"style|{t}", "n": 4, "messages": chat(dict(ROW[t], prompt=S["style"][t]["prompt"]))} for t in dis["style"]])
save("in_agreed.jsonl", [{"id": f"test|{t}", "n": 4, "messages": chat(ROW[t])} for t in sorted((t for t, o in own.items() if not o and t not in set(dis["test"])), key=num)]); print(chat(ROW[dis["test"][3]])[0]["content"])
