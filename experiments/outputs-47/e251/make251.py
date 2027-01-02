"""E251: prompts for Coder-7B with the reworded descriptions (its usual prompt, only the description replaced). Sources: base = short wording, exact = version written with the author's solution (upper limit), and every
answer file SET_MODE_MODEL.jsonl given. 40 programs per task and source (4 rewordings x 10). Usage: make251.py OUT.jsonl lab|own SOURCE ... (e.g. fast_q35 think_q3). Written with Claude."""
import sys; sys.path[:0] = ["../e216", "../e213"]
from common216 import *
H1 = Path(__file__).resolve().parent
def exact(text, row):
    """The reworded description of an answer, or None if there is none."""
    m = re.findall(r"(?im)^\W*Exact\W*:\W*(Write a .+?)\s*$", text); d = re.sub(r'[*"`]+$', "", m[-1]).strip() if m else None; return d if d and 5 <= len(d.split()) <= 90 else None
def with_description(row, d): return dict(row, prompt=d + "\n\nImplement" + row["prompt"].partition("\n\nImplement")[2])
def rewordings(path): return {r["id"].split("|")[-1]: r["texts"] for r in map(json.loads, open(path))}
if __name__ == "__main__":
    out, part, names = sys.argv[1], sys.argv[2], sys.argv[3:]; tag = {"lab": "orig", "own": "test"}[part]; ids = [json.loads(l)["id"].split("|")[1] for l in open(H1 / f"reword_{part}.jsonl")]; rows, used = [], {}
    for n in names:
        if n in ("base", "exact"): rows += [{"id": f"{n}|{tag}|{t}|0", "prompt": g["chat_coder"](ROW[t] if n == "base" else VAL[t]), "n": 40} for t in ids]; continue
        A = rewordings(H1 / f"{part}_{n}.jsonl"); bad = same = 0
        for t in ids:
            for j, x in enumerate(A.get(t, [])):
                d = exact(x, ROW[t]); bad += d is None; same += d is not None and " ".join(d.split()).lower() == " ".join(ROW[t]["prompt"].split("\n\nImplement")[0].split()).lower()
                if d: used.setdefault(n, {}).setdefault(t, []).append(d)
                rows.append({"id": f"{n}|{tag}|{t}|{j}", "prompt": g["chat_coder"](with_description(ROW[t], d) if d else ROW[t]), "n": 10})
        print(n, len(A), "tasks,", sum(map(len, A.values())), "rewordings, unreadable", bad, "unchanged", same)
    (H1 / out).write_text("".join(json.dumps(r) + "\n" for r in rows)); json.dump(used, open(H1 / (out + ".used.json"), "w")); print(len(rows), "prompts")
