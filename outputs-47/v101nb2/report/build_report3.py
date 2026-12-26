"""Builds the final notebook (version 101 and the second file of step 13) with the complete report: answers from s1.md ... s5.md (standalone.py; every answer can be read on its own), the prompts and
the 37 rules at the end of question 1 taken from the notebook's own code cells, the descriptions of the code part reduced to headings with a pointer to the report. Code cells and outputs stay
as they are. Like build_report2.py, but for the notebook that carries its own saved answers (make3.py): two more cells at the front, and a line of thanks at the end of every question.
Usage: python build_report3.py OUT.ipynb. Written with Claude."""
import ast, copy, itertools, json, os, re, sys, textwrap
from collections import Counter
from pathlib import Path
import nbformat

H = Path(__file__).resolve().parent; V = H.parent; O7 = V.parent; ROOT = O7.parent
nb = nbformat.read(V / os.environ.get("NB", "nb3_executed.ipynb"), as_version=4); cells = nb.cells
before = [(c.source, copy.deepcopy(c.get("outputs"))) for c in cells if c.cell_type == "code"]

# ---- the notebook's own functions and prompt texts
WANT = set("SYSTEM QWEN3_TASK REPAIR FENCE PAGE_TITLE CPP_TITLE RECALL_FORMS BY_HAND FIT MEND RENAME RULES CHOOSE NOTE OPEN_POINTS OPEN_WITH_RULES "
           "COMPARE FACTS EXACT_RULES STEPS_ASK STEPS VERDICT_LINE EVERY_STEP REVERSE_INTRO PICK FOLLOW MAKE_EXACT MAKE_SHORT PRECEDENTS".split())
ns = {"ast": ast, "re": re, "json": json, "itertools": itertools, "Counter": Counter, "Path": Path, "CODER": "", "QWEN3": "", "QWEN35": "", "CODER_VLLM": ""}
for c in cells:
    if c.cell_type != "code": continue
    for node in ast.parse(c.source).body:
        names = {t.id for a in [node] if isinstance(a, ast.Assign) for t0 in a.targets for t in ast.walk(t0) if isinstance(t, ast.Name)}
        if isinstance(node, ast.FunctionDef) or names & WANT:
            exec(compile(ast.Module([node], []), "notebook", "exec"), ns)
rows = lambda name: [json.loads(l) for l in open(ROOT / "data" / f"{name}.jsonl", encoding="utf-8")]
TRAIN, DEV, TEST = rows("train"), rows("dev"), rows("test")
for r in TRAIN + DEV:
    if "inputs" not in r: r["inputs"] = ns["assert_inputs"](r)
TASK = {r["task_id"]: r for r in TEST}
ns.update(TRAIN=TRAIN, DEV=DEV, TEST=TEST, EXAMPLES=TRAIN + DEV, DEV_IDS={r["task_id"] for r in DEV}, OWN_WORDING={t for t, own in json.load(open(O7 / "v89nb/own89.json")).items() if own})


def wrap(text, width=104):
    """Long lines are broken for reading; numbered points of a prompt become (1), (2), (3)."""
    out = []
    for line in text.split("\n"):
        line = re.sub(r"^(\d)\. ", r"(\1) ", line)
        out += textwrap.wrap(line, width, break_long_words=False, break_on_hyphens=False, drop_whitespace=True) or [""]
    return "\n".join(out)


def block(title, text, note="", wrapped=True):
    return f"**{title}**" + (f"　{note}" if note else "") + "\n\n````text\n" + (wrap(text) if wrapped else text).strip("\n") + "\n````\n"


def example_pair():
    row = TASK["MBPP/128"]
    calls = [ast.literal_eval(x) for x in row["inputs"]]
    old = {i: repr(" ".join(w for w in s.split() if len(w) > n)) for i, (n, s) in enumerate(calls)}
    new = {i: repr([w for w in s.split() if len(w) > n]) for i, (n, s) in enumerate(calls)}
    pair = {"row": row, "old": old, "new": new, "key": ns["answer_key"]([ast.literal_eval(v) for v in new.values()])}
    ns["TOGETHER"] = {"MBPP/128": [pair]}
    return pair


EXAMPLE_LINES = json.load(open(H / "example534.json"))
names = [r[0] for r in ns["RULES"]]
pair = example_pair(); chosen = [names.index("plural"), names.index("separated values")]
judge = ns["compare_prompt"](pair, "old first", chosen)[0]["content"]
short_row = TASK["MBPP/387"]
SAID = [json.loads(l) for l in open(V / "reuse_final/choose_out.jsonl")]
said = next(r for r in SAID if r["id"] == "MBPP/128|0|old first")["texts"][0]
seen = {}
for mode in ("test", "orig", "style"):
    for k, c in json.load(open(O7 / f"v89nb/cache/comp_{mode}_v101.json")).items():
        for i in c["chosen"] or []: seen.setdefault((i, mode == "test"), set()).add(k.split("|")[0])

A = ["**(12) 完整的 prompt**\n",
     "以下是程式碼中的 prompt 原文。大括號 `{…}` 是程式填入的內容。為了方便閱讀，太長的行在這裡換行，prompt 中的編號寫成 (1) (2) (3)；文字沒有其他改變。\n",
     "**題目的共同部分。** 每個 prompt 都先放敘述與函式標頭（原文），步驟 1–4 再加上呼叫的方式。以 test 第 387 題為例：\n",
     "````text\n" + ns["with_calls"](short_row) + "\n````\n",
     block("步驟 1，system prompt（Coder-7B）", ns["SYSTEM"], "後面接 3 輪已解題目（題目 → 程式），最後是新的題目。"),
     block("步驟 2、4，寫程式（Qwen3-8B、Qwen3.5-9B）", ns["QWEN3_TASK"], "接在題目後面。"),
     block("步驟 3、6，自我修正與最後檢查（Qwen3-8B）", ns["REPAIR"], "接在題目和模型自己的程式後面。"),
     block("步驟 7，分辨敘述的寫法（Coder-7B）", "Task descriptions of one collection:\n- {敘述 1}\n- {敘述 2}\n…（45 句）\n- {要判斷的敘述}", "不產生文字，只計算最後一句的機率。", wrapped=False),
     block("步驟 8，接續的 Python 檔案（三個模型）", ns["plain_prompt"](short_row, 1), "第 387 題的例子。這裡只列出最相似的 1 題已解題目，實際上有 8 題。", wrapped=False),
     "**步驟 8，另外五種開頭（Coder-7B，簡短的敘述）**　同樣以第 387 題為例：\n"]
for form, make in ns["RECALL_FORMS"].items():
    if form in ("header", "recite", "middle", "cpp"): A.append(f"`{form}`：\n\n````text\n" + make(short_row).strip("\n") + "\n````\n")
    else: A.append(f"`{form}`：和 `recite` 相同，但最後是 “## Solution” 與程式碼區塊的開頭，沒有 “## Explanation”。\n")
A += [block("步驟 8b，手算（Qwen3-8B、Qwen3.5-9B）", ns["BY_HAND"], "System prompt，後面接題目與要算的呼叫。"),
      block("步驟 8b，寫出符合手算結果的程式", ns["FIT"], "接在題目後面。"),
      block("步驟 8b，修正程式", ns["MEND"], "接在題目後面。"),
      block("步驟 8c，中性的名稱（Qwen3.5-9B）", ns["RENAME"], "接在題目後面。"),
      block("步驟 9，選規則（Qwen3.5-9B）", ns["CHOOSE"], "接在題目與兩個結果後面；`{rules}` 是 (13) 的 37 條規則。"),
      block("步驟 9，比較兩個結果（Qwen3.5-9B）", ns["COMPARE"], "接在題目、兩個結果與選到的規則後面。"),
      block("步驟 9，`{open}` 的內容，有選到規則時", ns["OPEN_WITH_RULES"]),
      block("步驟 9，`{open}` 的內容，沒有選到規則時", ns["OPEN_POINTS"]),
      block("步驟 9，精確敘述的說明", ns["FACTS"], "所有精確的敘述都用同一段文字，步驟 11 也附上。"),
      block("步驟 9，結果中有 tuple、set 或 dict 時的註解", ns["NOTE"]),
      block("步驟 9，判斷是不是一步接一步的題目", ns["STEPS_ASK"], "接在精確的敘述後面。"),
      block("步驟 9，步驟證明", ns["STEPS"], "取代上面的比較問題，步驟 11 也附上。"),
      block("步驟 9b，每一步都試一遍的程式（Qwen3.5-9B）", ns["EVERY_STEP"], "接在題目後面。"),
      block("步驟 10，由程式反推敘述（Qwen3.5-9B）", ns["REVERSE_INTRO"].strip() + "\n\nProgram:\n{程式}\nDescription: {敘述}\n\n…（6 題已解題目）\n\nProgram:\n{得到某個結果的典型程式}\nDescription: {原來的敘述}", "不產生文字，只計算最後一句敘述的機率。"),
      block("步驟 11，接近的題目再推理一次（Qwen3.5-9B）", ns["PICK"].replace("{rule}", "{選到規則時：" + ns["FOLLOW"].strip() + "}"), "接在題目、兩個結果、說明與選到的規則後面。"),
      block("步驟 13，替已解的題目寫精確的敘述（Qwen3-8B）", ns["MAKE_EXACT"], "`{style}` 是 12 句 test 的敘述（每 50 題取一句，只有敘述），`{start}` 是原句的開頭。"),
      block("步驟 13，把精確的敘述縮短（Qwen3.5-9B）", ns["MAKE_SHORT"], "System prompt，後面接 8 組已解題目的例子（精確的句子與標頭 → 原本的簡短句子），最後是要縮短的句子與標頭。"),
      block("步驟 13，附例子的比較（Qwen3.5-9B）", ns["PRECEDENTS"], "接在題目、兩個結果與選到的規則後面；有選到規則時，`{rules}` 是 “ and in the rules”。"),
      "**第 534 題實際附上的 12 題例子**（`{lines}`，最相似的放在最後；箭頭左邊是模型縮短的句子，右邊是主辦單位的敘述）\n\n````text\n" + wrap("\n".join(EXAMPLE_LINES)) + "\n````\n",
      "**完整的例子：第 128 題在步驟 9 實際送出的 prompt**\n\n````text\n" + wrap(judge) + "\n````\n",
      "**同一題在步驟 9 選規則時，裁判的一份回答**（原文）\n\n````text\n" + wrap(said) + "\n````\n\n這份回答選的第 17 條與第 5 條，就是上面 prompt 中的兩條規則。\n"]

GLOSS = """是非題回傳 True／False
有名字的答案：回傳適合的那個字
問數量：只回傳一個數字
每一種各算一個數字
複數名詞：回傳 list，即使只有一個
要的是項目，不是位置
最長／最大的部分，沒有說 list 或 string：回傳長度或總和
修改後回傳新的一份，沒提到的維持原樣
加入另一個 list／tuple：逐項接在後面
兩個 list 逐位置運算
each／map／lambda：每個項目一個結果
沒說是哪一個：有一種成立即可
成對：每一對位置算一次，不計順序
相鄰：每一對相鄰的項目一個結果
sublist／substring 是連續的一段
結果依出現的順序；要保留重複就重複列出
以符號隔開的值：切開成字串的 list
範圍包含兩端
上下限本身也算
第 k 個從 1 算起
第 n 欄從 0 算起
回傳的 index 從 0 算起
數列的第 n 項從 1 算起
算操作的次數，不是項目數
做到沒有東西為止，最後一輪也算
照句子說的順序；沒說就由小到大
最大的 n 個：由大到小
沒要求就不四捨五入；除法得到小數
不同的值各取一次
有名字的數列照標準定義
寫出的格式照字面
字串表示：str() 的文字
特殊情況有自己的結果
原樣回傳、或每次都相同的讀法是錯的
每個片語和每個參數都有作用
項目是最外層的東西
整數轉成文字時沒有小數點""".split("\n")
assert len(GLOSS) == len(ns["RULES"]) == 37
cell = lambda s: " ".join(s.split()).replace("|", "\\|")
B = ["**(13) 37 條讀題規則**\n",
     "步驟 9 選規則時，每一題看到的都是這一份清單（兩種順序：由上到下、由下到上）。「選到的題數」是最終系統中，規則至少被選給一個比較的題目數：test 有 328 題需要比較；有標籤的題目包含原始與改寫兩種敘述。例子中的數值多半是自己編的，少數取自 train／dev 的題目。\n",
     "| 規則 | 中文說明 | 規則原文 | 例子原文 | 選到的題數：test／有標籤 |\n|---|---|---|---|---:|"]
for i, ((name, rule, example), gloss) in enumerate(zip(ns["RULES"], GLOSS)):
    B.append(f"| {name} | {gloss} | {cell(rule)} | {cell(example)} | {len(seen.get((i, True), ()))}／{len(seen.get((i, False), ()))} |")
rule, example = ns["EXACT_RULES"]["named answers"]
B.append(f"\n精確的敘述比較時，named answers 改用這一段文字，因為這種句子已經把函式回傳的字寫出來：“{cell(rule)}” 例子：“{cell(example)}”\n")
rule, example = ns["EXACT_RULES"]["named order"]
B.append(f"步驟 13 的規則二：named order 在精確的敘述裡改用這一段文字（只用在第二個檔案）：“{cell(rule)}” 例子：“{cell(example)}”\n")
B.append("被選到最多的是「每個片語和每個參數都有作用」「有名字的數列照標準定義」與「特殊情況有自己的結果」：大約每三題爭議就有一題（103／328），是某一種讀法漏掉了句子的一部分。\n")

# ---- the report
THANKS = {1: "辛苦助教了～謝謝你們讀完這麼長的系統說明，祝大家新年快樂！ (｡･ω･｡)ﾉ♡",
          2: "助教們辛苦了！感謝大家耐心看完這些比較，祝新的一年事事順利、天天開心～ ʕ•ᴥ•ʔ♡",
          3: "謝謝助教一路看到這裡，真的辛苦了～祝大家新年快樂，平安健康！ (≧▽≦)ﾉ🎉",
          4: "要批改這麼多報告，助教們辛苦啦！感謝大家，祝新年快樂、好運滿滿～ ヽ(✿ﾟ▽ﾟ)ノ✨",
          5: "最後，再次謝謝助教，也謝謝大家！辛苦了，祝 2027 新年快樂、心想事成～ (づ｡◕‿‿◕｡)づ🎊"}
old = cells[-1].source; lines = old.split("\n")
question = {n: next(l for l in lines if l.startswith(f"{n}. (10%)" if n < 5 else "5. Generative AI Usage Statement")) for n in range(1, 6)}
head = old[:old.index(question[1])]
body = {n: (H / f"s{n}.md").read_text(encoding="utf-8").rstrip("\n") for n in range(1, 6)}
body[1] += "\n\n" + "\n".join(A) + "\n" + "\n".join(B).rstrip("\n")
for n in body: body[n] = body[n].rstrip("\n") + "\n\n" + THANKS[n]
assert len(set(THANKS.values())) == 5
report = head + "\n\n".join(f"{question[n]}\n\nAnswer:\n\n{body[n]}" for n in range(1, 6)) + ("\n" if old.endswith("\n") else "")
cells[-1].source = report

# ---- the code part: headings and pointers
P = "說明見最後一格的報告，第 1 題 "
POINT = {2: "(3)：資料與作業規則。", 4: "(3)：資料與作業規則。", 6: "(5)：共同的設定；prompt 原文在 (12)。", 8: "(5)：沙箱執行。", 10: "(6)，步驟 1。",
         12: "(6)，步驟 2 與 3。", 14: "(6)，步驟 4。", 16: "(6)，步驟 5。", 18: "(6)，步驟 6。", 20: "(6)，步驟 7。", 22: "(6)，步驟 8。", 24: "(6)，步驟 8。", 26: "(6)，步驟 8。",
         28: "(6)，「誰是對手？」", 30: "(6)，步驟 8b。", 32: "(6)，步驟 8c。", 34: "(6)，步驟 9；規則的中文說明在 (13)。", 36: "(6)，步驟 9b。", 38: "(6)，步驟 10。",
         40: "(6)，步驟 11。", 42: "(6)，步驟 12。", 44: "(6)，步驟 13。"}
cells[0].source = (cells[0].source.split("\n")[0] + "\n\n系統的完整說明、實驗與分析都寫在這份 notebook **最後一格的報告**。程式碼依步驟 1 到 13 排列，每一段只留標題與對應的報告段落。\n\n"
                   "**直接執行就能重現提交的兩個檔案，不需要 GPU，約 13 分鐘。** 這份 notebook 內含三個模型的回答，這裡顯示的輸出就是這樣執行得到的，詳見報告第 1 題 (10)。"
                   "要讓三個模型重新寫出所有的回答，把第一個程式格的 `USE_SAVED_ANSWERS` 改成 `False`。")
saved = next(k for k, c in enumerate(cells) if c.cell_type == "markdown" and "Saved model answers" in c.source); assert saved == 2 and cells[3].source.count("\nSAVED_ANSWERS = \"") == 1
cells[saved].source = "## Saved model answers\n\n下一格是三個模型的回答，壓縮後寫成一行很長的文字（約 3 MB），在 Jupyter 中預設收合。" + P + "(10)。"
POINT = {k + 2: where for k, where in POINT.items()}  # the two new cells come before all the others
for i, where in POINT.items():
    first = cells[i].source.split("\n")[0]
    if first.startswith("#"): cells[i].source = re.sub(r"^(#+) \d+b?\. ", r"\1 ", first) + "\n\n" + P + where
    else: cells[i].source = re.match(r"\*\*.*?\*\*", first).group(0) + " " + P + where
assert before == [(c.source, c.get("outputs")) for c in cells if c.cell_type == "code"], "a code cell changed"
nbformat.validate(nb); nbformat.write(nb, sys.argv[1])

# ---- checks
bad = [l for l in report.split("\n") if re.match(r"\s*(?:[-*>] )?\**\d+[a-z]?[.、] ?", l) and l not in question.values()]
print(len(report), "characters; numbered lines outside the questions:", len(bad), bad[:5])
print("forbidden:", [w for w in ("0.97", "0.9700", "改寫過的 test", "人工改寫", "/home/", "@gmail", "??", "@@") if w in report], [m for m in re.findall(r"版本 (\d+)", report) if 45 <= int(m) <= 86], re.findall(r"\bV\d\d", report)[:5])
other = {n: [m[0] for m in re.finditer(r"第 ?[1-5](?: ?[–、-] ?[1-5])* ?題|附錄|[上下]一題的回答", body[n])] for n in body}
print("references to other questions:", other); assert not any(other.values())
for n, text in body.items():
    have = {int(k) for k in re.findall(r"(?m)^\*\*\((\d+)\)", text)}; used = {int(k) for k in re.findall(r"\((\d{1,2})\)", re.sub(r"(?s)````text.*?````", "", text))}
    print(f"question {n}: {len(text)} characters, sections 1-{max(have, default=0)}, numbers in brackets without a section: {sorted(used - have)}"); assert not have or have == set(range(1, max(have) + 1))
rest = "\n".join(c.source for k, c in enumerate(cells) if k != 3);  # without the saved answers: random letters
print("saved answers:", len(cells[3].source), "characters"); print("old versions anywhere in the notebook:", [w for w in ("0.97", "Versions 45", "ewritten descriptions", "V77", "V80") if w in rest])
print("sections:", re.findall(r"(?m)^\*\*(\(\d+\)[^*]{0,40})", report))
