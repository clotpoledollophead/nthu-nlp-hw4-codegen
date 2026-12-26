"""E437: the exercise page and the program file of E426 (eight most similar solved tasks in front) with Chinese sentences. All programs so far were written from the same English sentence and can skip the same phrase; Qwen3.5-9B translates every sentence
(its own work, the same prompt for every task, also for the solved tasks in front), then Coder-7B continues the Chinese page. Names, calls and programs stay as they are. One text for all tasks.
Papers: other languages repeat fewer of the same errors (arXiv:2310.14799, 2402.10691). Usage: make437.py trans -> in_trans.jsonl; make437.py forms -> in_zh_page.jsonl, in_zh_header.jsonl (needs zh.jsonl from trans437.py). ids raw|MODE|TASK.
Generative AI usage: written with help from Claude."""
import importlib.util, json, os, re, sys; WHAT = sys.argv[1]; sys.argv = ["x"]
H37 = os.path.dirname(os.path.abspath(__file__)); O37 = os.path.dirname(H37)
spec = importlib.util.spec_from_file_location("make426", f"{O37}/e426/make426.py"); E = importlib.util.module_from_spec(spec); spec.loader.exec_module(E); ROW, CASES, sig, number = E.ROW, E.CASES, E.sig, E.number
LAB37 = json.load(open(f"{O37}/v89nb/cache/lab89.json"))
JOBS = [("orig", t, E.clean_(ROW[t]["prompt"])) for t in sorted(LAB37["orig"], key=number)] + [("test", t, E.clean_(ROW[t]["prompt"])) for t in sorted((t for t in E.own if E.own[t]), key=number)] + [("short2", t, E.SHORT[t]) for t in sorted(E.KEPT, key=number)]
TRANSLATE = """This Python function belongs to a programming exercise. It is shown only so that you understand the description at the end:

{function}
{calls}

Translate the description of the exercise from English into Simplified Chinese. Translate every phrase, also the ones in brackets. Leave nothing out, add nothing, explain nothing, and do not solve the exercise. Keep the order of the phrases if Chinese allows it. Quoted texts, numbers, formats such as (a,b) and letters that stand for arguments stay as they are. Put the English word in brackets behind a technical term or the name of a kind of number.
Answer with the Chinese translation of the text between <description> and </description> and nothing else, not the function, not the calls.

<description>
{text}
</description>"""
SENT = sorted({(t, x) for _, t, x in JOBS} | {(k[1], CASES[k][0]) for k in CASES}, key=lambda p: (number(p[0]), p[1])); ID = {p: f"{p[0]}|{sum(q[0] == p[0] for q in SENT[:i])}" for i, p in enumerate(SENT)}
def chinese(text):  # the form check of an answer: one line of text with Chinese characters and no code, else None
    x = re.sub("^描述[：:] *", "", " ".join(re.sub("</?description>", "", text.replace("**", "")).split())); return x if re.search("[\u4e00-\u9fff]", x) and "```" not in x and "def " not in x and len(x) < 600 else None
if WHAT == "trans":
    L = [{"id": ID[p], "messages": [{"role": "user", "content": TRANSLATE.format(text=p[1], function=f"def {sig(ROW[p[0]])}:", calls="\n".join(E.calls_(ROW[p[0]])))}]} for p in SENT]
    open(f"{H37}/in_trans.jsonl", "w").write("".join(json.dumps(x) + "\n" for x in L)); print(len(L), "sentences"); print(L[300]["messages"][0]["content"])
else:
    R = {r["id"]: chinese(r["text"]) for r in map(json.loads, open(f"{H37}/zh.jsonl"))}; Z = {p: R.get(ID[p]) or p[1] for p in SENT}; bad = [ID[p] for p in SENT if not R.get(ID[p])]; print(len(SENT), "sentences, kept in English because the answer had the wrong form:", len(bad), bad[:10])
    def page_head(row, zh): return "## 练习\n\n" + zh + f"\n\n函数：`{sig(row)}`\n\n调用：\n\n```python\n" + "".join(c + "\n" for c in E.calls_(row)) + "```\n\n## 参考答案\n\n```python\n"
    def file_head(row, zh): return "# Python3 程序，解决下面的问题：\n# " + zh + "\n#\n" + "".join(f"# {c}\n" for c in E.calls_(row)) + "\n# 解题函数\n"
    def page(t, x, S): return "# Python 编程练习与参考答案\n\n" + "".join(page_head(ROW[k[1]], Z[(k[1], CASES[k][0])]) + CASES[k][1] + "\n```\n\n" for k in S) + page_head(ROW[t], Z[(t, x)])
    def header(t, x, S): return "\n\n".join(file_head(ROW[k[1]], Z[(k[1], CASES[k][0])]) + CASES[k][1] + "\n" for k in S) + "\n\n" + file_head(ROW[t], Z[(t, x)]) + f"def {sig(ROW[t])}:\n"
    STOP = {"page": ["\n```"], "header": ["\n# Python3 程序", "\n# Driver", "\nif __name__", "\nprint("]}
    for kind, f in (("page", page), ("header", header)):
        L = [{"id": f"raw|{m}|{t}", "prefix": f(t, x, E.nearest(t, x)), "stop": STOP[kind]} for m, t, x in JOBS]
        for (m, t, x), r in zip(JOBS, L): full = E.clean_(ROW[t]["prompt"]); assert m != "short2" or full == x or full not in r["prefix"], (m, t)
        open(f"{H37}/in_zh_{kind}.jsonl", "w").write("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in L)); print("=====", kind, len(L), "prompts, longest", max(len(x["prefix"]) for x in L)); print(L[140]["prefix"][-900:])
