"""E233: the three models as plain text completers. In the disputed labelled tasks that the vote gets wrong, the right result comes almost only from the 7B, and both thinking models agree on another
reading (hard231.py). So the missing knowledge is the authors' habits, not reasoning. Here every model just continues a Python file: 8 similar solved train/dev tasks (task, function, calls, the
author's own code), then the header of the new task. No chat, no reasoning, the same form for every task. Usage: prep233.py [test]. Written with Claude."""
import sys; sys.path.insert(0, "../e216"); from common216 import *
import schemes213 as V
clean = lambda text: re.sub(r"\s*https?://\S+|\s*geeksforgeeks\S+", "", " ".join(text.split("\n\nImplement")[0].split()))
def header(row, text):
    sig = row["prompt"].split("def ")[-1].split("\n")[0].strip().rstrip(":").strip(); calls = [g["shorten"](row["entry_point"] + (x[:-2] + ")" if x.endswith(",)") else x), 150) for x in row["inputs"]][:4]
    return f"# Task: {text}\n# Function: {sig}\n" + "".join(f"# Call: {c}\n" for c in calls)
def prompt233(row, k=8):
    parts = []
    for e in g["similar_examples"](row, 40):
        code = e["code"].replace("\r\n", "\n").strip("\n")
        if len(code) < 1200: parts.append(header(ROW[e["task_id"]], clean(RAW[e["task_id"]]["prompt"])) + code + "\n")
        if len(parts) == k: break
    return "# Python functions of one collection. Every function does exactly what its task says.\n\n" + "\n\n".join(parts[::-1]) + "\n\n" + header(row, clean(row["prompt"]))  # the most similar one last
if __name__ == "__main__":
    P221 = json.load(open("../e221/pool221.json"))
    if "test" in sys.argv: jobs = [("test", t, ROW[t]) for t in V.TEST]
    else: jobs = [("orig", t, ROW[t]) for t in P221] + [("style", t, VAL[t]) for t in V.VAL] + [("known", t, ROW[t]) for t in KNOWN]
    L = [{"id": f"raw|{s}|{t}", "text": prompt233(r)} for s, t, r in jobs]
    for (s, t, r), x in zip(jobs, L): assert s in ("known", "test") or clean(ROW[t]["prompt"]) not in x["text"].rsplit("# Task:", 1)[0], t
    out = "raw_test_in.jsonl" if "test" in sys.argv else "raw_in.jsonl"; Path(out).write_text("".join(json.dumps(x) + "\n" for x in L)); print(out, len(L), "prompts, longest", max(len(x["text"]) for x in L), "characters"); print(L[0]["text"][-1500:])
