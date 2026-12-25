"""E377: the quick comparison once more, but without the sentence: Qwen3.5-9B sees only the function's header, the calls and the two results and says what a function with this name usually returns for such calls. Reason: the errors that are left on short descriptions are
habits of the authors that the sentence does not mention, or sentences with a wrong word; the name, the parameters and the calls come from the finished program. Every other question to the judge contains the sentence, so all of them share its misreading (E318). This answer cannot.
For the precise descriptions the same number says how much the name alone pulls the judge (J minus this number = what the sentence adds).
The prompts are those of v89nb/collect89.py (cache/dump_*.jsonl) with the sentence, the rules and the question cut off; the same text for every task. in377_lab.jsonl: labelled tasks with their own sentences; in377_prac.jsonl: practice set; in377_test.jsonl: short descriptions of the test;
in377_exact.jsonl: precise descriptions (labelled and test). Usage: make377.py. Written with Claude."""
import json
from pathlib import Path
H = Path(__file__).resolve().parent; C = H.parent / "v89nb/cache"; own = json.load(open(H.parent / "v89nb/own89.json")); KEEP = set(json.load(open(H.parent / "e308/kept308_form.json")))
ASK = """There is no description of this function. Judge only by its name, the names of its parameters and the calls: what does a function with this name usually compute, and in which form does it usually return the result (value, type, order, special cases)? Work out one of the calls for this usual meaning and compare it with both results. A result is correct if a function with this name can be expected to return it.
Settle each point once.

End with one line: "Correct: A", "Correct: B", "Correct: both" or "Correct: neither"."""
MARK = "\n\nImplement this Python function:\n"
def cut(text):
    a = text.index(MARK) + len(MARK); t = text[a:]
    for end in ("\n\nHow such phrases are meant in this collection of tasks", "\n\nAbout this description:", "\n\nCompare both results with the description"): t = t.split(end)[0]
    assert t.count("Two programs were written for this description.") == 1; t = t.replace("Two programs were written for this description.", "Two programs were written for this function.")
    return "A collection of small Python programs contains this function:\n\n" + t.replace("(A note on the display, not a part of the description:", "(A note on the display:") + "\n\n" + ASK
if __name__ == "__main__":
    for name, mode, tag, keep in (("lab", "orig", "n92", lambda t: True), ("prac", "short2", "x", lambda t: t in KEEP), ("test", "test", "n92", lambda t: own[t]), ("exact_lab", "style", "n92", lambda t: True), ("exact_test", "test", "n92", lambda t: not own[t])):
        D = {}
        for step in ("with_rules", "without_rules"):
            for r in map(json.loads, open(C / f"dump_{step}_{mode}_{tag}.jsonl")):
                if keep(r["key"].split("|")[0]): D.setdefault(r["key"], cut(r["messages"][0]["content"]))
        (H / f"in377_{name}.jsonl").write_text("".join(json.dumps({"id": f"{mode}|{k}", "messages": [{"role": "user", "content": x}]}) + "\n" for k, x in D.items())); print(name, len(D), "prompts")
        if name in ("lab", "prac"): print(D[sorted(D)[7]]); print("------")
