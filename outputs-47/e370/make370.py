"""E370: two more general forms in which Coder-7B recalls how a short exercise is usually solved (continuation of E368, same tasks, same settings; the description word for word, no results of calls, no web sites, the same text for every task):
  middle = the function's body is filled in between the header and the code that calls it (fill-in-the-middle tokens of the Qwen coder models): "# Driver code" with the calls of the task stands after the gap, as in the program files of tutorials;
  cpp    = an exercise page that gives the solution first in C++ and then in Python: C++ fixes the type of the result before the Python version exists (E324 found two new right results for the precise descriptions in this way).
Usage: make370.py -> in_KIND.jsonl; make370.py finish KIND -> out_KIND.jsonl (complete programs, ids MODE|TASK). Written with Claude."""
import importlib.util, json, os, sys
ARG = sys.argv[1:]; HERE_ = os.path.dirname(os.path.abspath(__file__)); sys.argv = ["x"]
spec = importlib.util.spec_from_file_location("make368", f"{os.path.dirname(HERE_)}/e368/make368.py"); M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)
ROW, sig, words_, calls_, number, SHORT, KEPT, own, O7 = M.ROW, M.sig, M.words_, M.calls_, M.number, M.SHORT, M.KEPT, M.own, M.O7
def middle(row, text): return ("<|fim_prefix|># Python3 program for the following problem:\n# " + text + f"\n\n# Function to solve the problem\ndef {sig(row)}:\n<|fim_suffix|>\n\n# Driver code\nif __name__ == \"__main__\":\n" + "".join(f"    print({c})\n" for c in calls_(row)) + "<|fim_middle|>")
def cpp(row, text): return (f"# Programming exercises with solutions in C++ and Python\n\n## Exercise\n\n{text}\n\nPython function: `{sig(row)}`\n\nCalls:\n\n```python\n" + "".join(c + "\n" for c in calls_(row)) + "```\n\n## Solution in C++\n\n```cpp\n")
def program(kind, row, x):
    if kind == "middle": return f"def {sig(row)}:\n" + x.split("<|")[0].split("\n# Driver")[0].split("\nif __name__")[0]
    p = x.split("```python\n", 1); return p[1].split("\n```")[0] if len(p) == 2 else ""
if ARG[:1] == ["finish"]:
    sys.path.insert(0, f"{O7}/e241"); from imports241 import add_imports; n = k = 0
    with open(f"{HERE_}/out_{ARG[1]}.jsonl", "w") as f:
        for r in map(json.loads, open(f"{HERE_}/raw_{ARG[1]}.jsonl")):
            _, s, t = r["id"].split("|"); P = [add_imports(program(ARG[1], ROW[t], x).strip("\n")) for x in r["texts"]]
            n += len(P); k += sum(f"def {ROW[t]['entry_point']}(" in p for p in P); f.write(json.dumps({"id": f"{s}|{t}", "texts": P}) + "\n")
    print(ARG[1], n, "programs,", k, "define the function")
else:
    lab = json.load(open(f"{O7}/v89nb/cache/lab89.json"))["orig"]
    jobs = [("orig", t, words_(ROW[t]["prompt"])) for t in sorted(lab, key=number)] + [("test", t, words_(ROW[t]["prompt"])) for t in sorted((t for t in own if own[t]), key=number)] + [("short2", t, SHORT[t]) for t in sorted(KEPT, key=number)]
    for kind, f in (("middle", middle), ("cpp", cpp)):
        R = [{"id": f"raw|{s}|{t}", "text": f(ROW[t], x)} for s, t, x in jobs]
        for (s, t, x), r in zip(jobs, R): assert s == "short2" or words_(ROW[t]["prompt"]) in r["text"], (s, t)
        open(f"{HERE_}/in_{kind}.jsonl", "w").write("".join(json.dumps(x) + "\n" for x in R)); print("=====", kind, len(R), "prompts, longest", max(len(x["text"]) for x in R)); print(R[140]["text"])
