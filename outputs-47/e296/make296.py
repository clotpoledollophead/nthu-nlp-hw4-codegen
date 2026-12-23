"""E296: the same task read in a second language. Every program so far was written from the same English sentence, so all models can skip the same phrase. Qwen3.5-9B translates the description into Chinese (its own work, nothing is
written by hand; the same prompt for every task), then the models solve the task from the Chinese text. Used as (1) a source of new results, (2) an independent witness: share of the 7B's 40 programs for each result.
Papers: cross-lingual self-consistent prompting (arXiv:2310.14799), Cross-PAL (EMNLP 2024, main.678), MultiPoT (arXiv:2402.10691): other languages repeat fewer of the same errors.
Usage: make296.py trans -> trans_in.jsonl (all tasks whose programs disagree: test, labelled orig and style); make296.py solve -> in_7b.jsonl (all of them), in_think.jsonl (exact descriptions: test and style). Written with Claude."""
import json, sys; MODE_ = sys.argv[1]; sys.argv = ["x"]; sys.path[:0] = ["../e213", "../e221"]
from common213 import *
H = Path(__file__).resolve().parent; own = json.load(open(O / "v89nb/own89.json")); S = json.load(open(O / "v89nb/cache/lab89.json")); C = {m: json.load(open(O / f"v89nb/cache/comp_{m}_v.json")) for m in ("test", "orig", "style")}; n = lambda t: int(t[5:])
ROWS = {f"{m}|{t}": (ROW[t] if m == "test" else dict(ROW[t], prompt=S[m][t]["prompt"])) for m in ("test", "style", "orig") for t in sorted({k.split("|")[0] for k in C[m]}, key=n)}
TRANSLATE = """Translate the description of a programming exercise from English into Simplified Chinese.

Description:
{text}

The function and some calls, only so that you understand the description:
{function}
{calls}

Translate every phrase, also the ones in brackets. Leave nothing out, add nothing, explain nothing, and do not solve the exercise. Keep the order of the phrases if Chinese allows it. Quoted texts, numbers, formats such as (a,b) and letters that stand for arguments stay as they are. Put the English word in brackets behind a technical term or the name of a kind of number.
Answer with the Chinese text only."""
SOLVE = "写出完整的 Python 函数 `{entry}`。严格按照描述的每一个细节（返回值和它的类型、顺序、边界、特殊情况）。最后把完整的代码放在一个 ```python 代码块里，写上需要的 import，不要写测试或示例。"
parts = lambda row: row["prompt"].rstrip("\n").split("\n\nImplement this Python function:\n")
def solve(row, zh): return [{"role": "user", "content": f"{zh}\n\n实现这个 Python 函数：\n{parts(row)[1]}\n\n它会这样被调用（没有写出结果）：\n" + "\n".join(g["call_lines"](row)) + "\n\n" + SOLVE.format(entry=row["entry_point"])}]
dump = lambda name, R: ((H / name).write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in R)), print(name, len(R)))
if __name__ == "__main__":
    if MODE_ == "trans":
        R = [{"id": i, "messages": [{"role": "user", "content": TRANSLATE.format(text=parts(r)[0], function=parts(r)[1], calls="\n".join(g["call_lines"](r)))}]} for i, r in ROWS.items()]; dump("trans_in.jsonl", R); print(R[0]["messages"][0]["content"])
    else:
        Z = {r["id"]: r["text"].strip() for r in map(json.loads, open(H / "zh.jsonl"))}; assert all(i in Z and Z[i] for i in ROWS), [i for i in ROWS if not Z.get(i)][:5]
        dump("in_7b.jsonl", [{"id": i, "messages": solve(r, Z[i])} for i, r in ROWS.items()]); T = [{"id": i, "n": 4, "messages": solve(r, Z[i])} for i, r in ROWS.items() if i.startswith("style") or (i.startswith("test") and not own[i[5:]])]; dump("in_think.jsonl", T); print(T[0]["messages"][0]["content"])
