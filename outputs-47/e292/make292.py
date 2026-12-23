"""E292: programs that follow the description phrase by phrase and in the most direct way (Qwen3.5-9B, thinking, 4 per task). Reasons: some right results of exact descriptions are missing because every program skips a phrase
(143: "counting a standalone list as one"; 452: the order "from arguments (sale,cost)") or jumps to a wrong formula or known algorithm (838, 907). The answers are only used as a source of new results for the comparisons of
step 9, never as votes. The same text for every task. Papers: ArchCode (arXiv:2408.00994) and requirement alignment (arXiv:2604.16198): demands first, then code; ALGO (arXiv:2305.14591): brute force avoids wrong formulas.
Usage: make292.py -> in_test.jsonl (exact test descriptions whose programs disagree), in_lab.jsonl (labelled tasks whose programs disagree, both wordings). Written with Claude."""
import json, sys; sys.argv = ["x"]; sys.path[:0] = ["../e213", "../e221"]
from common213 import *
H = Path(__file__).resolve().parent; C = {m: json.load(open(O / f"v89nb/cache/comp_{m}_v.json")) for m in ("test", "orig", "style")}; own = json.load(open(O / "v89nb/own89.json")); S = json.load(open(O / "v89nb/cache/lab89.json"))
ASK = """Before you write code, go through the description phrase by phrase and settle what each phrase demands: what the function gets and in which order, what is computed or counted, what happens with special arguments, and what exactly is returned. Do not skip a phrase.
Then write the complete Python function `{entry}` so that it carries out these demands one after the other in the most direct way: simulate the process as it is described, or try all possibilities if a smallest or largest number of something is asked for. No formula that you have not checked, no shortcut; speed does not matter.
Give the final code in one ```python block with the imports it needs and no tests or examples. Put each phrase of the description as a comment at the line that carries it out."""
def chat(row): return [{"role": "user", "content": g["with_calls"](row) + "\n\n" + ASK.format(entry=row["entry_point"])}]
if __name__ == "__main__":
    ts = sorted({k.split("|")[0] for k in C["test"] if not own[k.split("|")[0]]}, key=lambda t: int(t[5:])); rows = [{"id": f"test|{t}", "n": 4, "messages": chat(ROW[t])} for t in ts]; (H / "in_test.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    lab = [(m, t) for m in ("style", "orig") for t in sorted({k.split("|")[0] for k in C[m]}, key=lambda t: int(t[5:]))]; L = [{"id": f"{m}|{t}", "n": 4, "messages": chat(dict(ROW[t], prompt=S[m][t]["prompt"]))} for m, t in lab]; (H / "in_lab.jsonl").write_text("".join(json.dumps(r) + "\n" for r in L))
    print(len(rows), "test tasks,", len(L), "labelled ones:", {m: sum(a == m for a, _ in lab) for m in ("style", "orig")}); print(rows[0]["messages"][0]["content"])
