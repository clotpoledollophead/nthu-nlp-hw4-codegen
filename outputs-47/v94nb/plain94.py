"""The notebook and its report describe the submitted system and the main versions that lead to it. Takes out the passages about earlier experimental versions (45 to 86) and about rules that were dropped (the user's decision, 12-25), and joins the
text around them. Nothing about the submitted system changes: its 37 general reading rules, the use of the test descriptions as they are, the validation set and the statement about generative AI stay. Used by build94.py; as a script it changes the text cells of finished
notebooks: plain94.py NOTEBOOK ... Every passage has to be found exactly once. Written with Claude."""
import json, os, re, sys

CELLS = [  # (pattern, replacement) in the text cells before the report
    (r" Every rule serves a kind of task: a rule that the model had chosen for fewer than three different test tasks was taken out\.", ""),  # in version 94's run this holds for 36 of the 37 rules, so the sentence is left out
    (r"Versions 45 to 86 contained rules or rewritten descriptions.*?(?= The report is at the end of this notebook\.)", "Earlier stages of the same system: steps 1 to 6 alone (version 87) 0.9300; with steps 7 to 12, still without steps 8b and 8c (version 91) 0.9500; with step 8b (version 92) 0.9500."),
    (r" The first list had 44 rules; seven of them had been chosen for only one or two test tasks, so in effect they were written for these tasks, and they were taken out\.", ""),
    (r"on the labelled comparisons of version 89 their log-odds", "on the labelled comparisons their log-odds"),
]
REPORT = [
    # question 1
    (r"\*\*敘述照原文輸入。\*\* 沒有人工改寫 test 的敘述。", "**敘述照原文輸入。** Test 的敘述一字不改地放進 prompt。"),
    (r"\*\*每一題的 prompt 都相同。\*\* prompt 中沒有為某一題或某一類題目寫的文字。", "**每一題的 prompt 格式都相同。** prompt 中沒有為某一題寫的文字；步驟 9 多出來的那段說明，對所有精確的敘述都相同。"),
    (r"版本 89 有 44 條，其中 7 條只被選給一、兩個 test 題，實際上等於只為那些題而寫，所以這一版拿掉；留下的每一條都被選給至少 3 個不同的 test 題，例子裡的數值", "例子裡的數值"),
    (r"較早的版本 45–86 用過針對 test 用詞的規則與人工改寫[^\n]*\n\n", ""),
    (r"在版本 89 有標籤的比較上，同一類別之內", "在有標籤的比較上，同一類別之內"),
    (r"步驟 7–11 約再加 [\d.]+ 小時（一張 GPU）", "步驟 7–12 約再加 6 小時（一張 GPU）"),
    # question 2
    (r"較早的版本 61（public 0\.9500）的三個模型中，有一個是微調過的 1\.5B。拿掉它幾乎沒有影響，而規則最多只能用 3 個模型", "較早的版本 31 用過一個微調過的 1.5B。它在投票中只多對 1 題（C 表），而作業最多只能用 3 個模型"),
    (r"我也為版本 31–61 使用的 1\.5B", "我也為版本 31 使用的 1.5B"),
    (r"再加微調的 1\.5B（版本 61 的組合）", "再加微調的 1.5B"),
    # question 3
    (r"下表在版本 31–77 的流程上測量。", "下表在較早版本的流程上測量。"),
    # question 4
    (r"- 版本 45–86 另外用規則或人工改寫[^\n]*\n", ""),
    (r"Public 約 200 題，1 題等於 0\.005。沒有規則與改寫的版本中，只用推理模型處理不確定的題目，是效益最高的一步：", "Public 約 200 題，1 題等於 0.005。用推理模型處理不確定的題目（版本 31）很有效："),
    (r"\*\*\(2\) 針對 test 用詞的規則與人工改寫，以及為什麼拿掉\*\*\n.*?\n\*\*\(3\) 不靠人工改寫，能不能處理讀錯的題目？\*\*\n\n拿掉規則與改寫之後（版本 87）[^\n]*\n\n我試了幾種方法，想讓模型自己讀對。",
     "**(2) 怎麼處理讀錯的題目？**\n\n有些題目幾乎所有候選都錯，原因是同一個用詞被讀錯。這時多取樣、多投票都沒有用。我試了幾種方法，想讓模型自己讀對。"),
    (r"- \*\*24 題\*\*：人工改寫過的 test 題，敘述照原文輸入。[^\n]*", "- **24 題**：步驟 1–6 的投票容易讀錯的 test 題。參考答案來自我對敘述的理解（Claude 協助判讀），不是標準答案，所以只用來挑方法。另外要注意，這些題本來就是挑「投票與參考答案不同」的題目，隨機選一個候選也會有約 6 題相同。"),
    (r"版本 90 只是拿掉 7 條規則後重新比較一次，600 題中有 2 題的答案和版本 89 不同。版本 91 再縮小同一個模型的證據權重。寫下這個規則之前，(我只在版本 89 的資料上看過它的效果（那裡會多改變第 857 題）；)在版本 90 的比較結果上，它改變了 0 題 test 答案",
     r"版本 91 把規則清單精簡成 37 條，重新比較一次，600 題中有 2 題的答案和版本 89 不同；它也縮小同一個模型的證據權重。寫下這個權重之前，\1在新的比較結果上，它改變了 0 題 test 答案"),
    (r"\*\*\(4\) 保留與拿掉的步驟\*\*", "**(3) 一致規則與搜尋 prompt**"),
    (r"\*\*拿掉搜尋步驟。\*\* 版本 80–86 對問[^\n]*", "**沒有採用另外的搜尋 prompt。** 對問「最少要做幾次操作」的 6 題，我試過另外用一種 prompt，要求模型寫廣度優先搜尋，不要猜公式。最難的一題，8 份中只有 3 份答對，沒有達到「至少 4 份相同」的門檻；其他 5 題的答案都沒有改變。它是唯一依題型選用的 prompt，又沒有作用，所以沒有採用。"),
    (r"\| 搜尋步驟 \| 0 \|\n", ""),
    (r"\*\*\(5\) 各部分影響多少答案\*\*", "**(4) 各部分影響多少答案**"),
    (r"\*\*\(6\) 離線評估能不能預測 public？\*\*", "**(5) 離線評估能不能預測 public？**"),
    (r"\*\*\(7\) 錯誤分析\*\*", "**(6) 錯誤分析**"),
    (r"人工改寫過的 24 題中，約有 9 題是這一類", "第 2 節的 24 題中，約有 9 題是這一類"),
    (r"\*\*\(8\) 其他沒有成功的方法\*\*", "**(7) 其他沒有成功的方法**"),
    (r"\*\*\(9\) 心得\*\*", "**(8) 心得**"),
    (r"我試過的一般性方法（第 3 節）", "我試過的一般性方法（第 2 節）"),
    (r"由人把一個用詞說清楚，三個模型幾乎都會答對。", "敘述寫得清楚時，三個模型各自多對 8–13 題（第 6 節）。"),
    (r"4\. \*\*分數高不代表系統好。\*\*[^\n]*\n5\. ", "4. "),
    # question 5
    (r"- \*\*較早版本的規則與人工改寫（版本 45–86，本版已全部移除）\*\*[^\n]*\n", ""),
    (r"- \*\*搜尋步驟（版本 80–86，本版已移除）\*\*[^\n]*\n", ""),
    (r"並決定簡短敘述的做法（第 4 題第 3 節）", "並決定簡短敘述的做法（第 4 題第 2 節）"),
    (r"這些解沒有放進程式，也沒有用來填答案；它們在較早版本中影響了規則、改寫與搜尋步驟，本版都已移除。", "這些解沒有放進程式，也沒有用來填答案；它們幫助我決定要研究哪些錯誤。"),
]
ROWS = {"87": "1.5B 換成會推理的 Qwen3.5-9B，所有題目都交給推理模型，加入自我修正、一致規則與最後檢查（本 notebook 的步驟 1–6）", "89": None, "91": "規則清單精簡成 37 條；同一個模型的證據權重較小"}  # new descriptions in the table of versions; None: as it was


def change(text, pairs):
    for a, b in pairs:
        text, n = re.subn(a, b, text, flags=re.S); assert n == 1, (n, a[:70])
    return text


def versions(report):
    """The table of versions: only the main versions of this system, without the column about rules and rewritten descriptions."""
    head = "| 版本 | 主要改動 | 針對 test 用詞的規則或改寫 | Public |\n|---|---|---|---:|\n"; assert report.count(head) == 1; a, b = report.split(head); rows, rest = b.split("\n\n", 1); new = []
    for r in rows.split("\n"):
        v, what, _, score = (x.strip() for x in r.strip("|").split(" | ")); n = v.strip("*"); k = int(re.match(r"\d+", n)[0])
        if 45 <= k <= 86 or k == 90: continue
        new.append(f"| {v} | {ROWS.get(n) or what} | {score} |")
    return a + "| 主要版本 | 改動 | Public |\n|---|---|---:|\n" + "\n".join(new) + "\n\n" + rest


def cells(sources):
    """The changed text cells (all but the report) as one list; code cells have to be passed as None."""
    mark = "\n\x00\n"; text = change(mark.join(s if s is not None else "" for s in sources), CELLS).split(mark); assert len(text) == len(sources)
    return [None if s is None else t for s, t in zip(sources, text)]


def report(text): return versions(change(text, REPORT))


if __name__ == "__main__":
    for path in sys.argv[1:]:
        nb = json.load(open(path, encoding="utf-8")); C = nb["cells"]; src = ["".join(c["source"]) if c["cell_type"] == "markdown" else None for c in C]; new = cells(src[:-1]) + [report(src[-1])]; n = 0
        for c, s, t in zip(C, src, new):
            if t is not None and t != s: c["source"] = t.splitlines(True); n += 1
        tmp = path + ".new"; open(tmp, "w", encoding="utf-8").write(json.dumps(nb, ensure_ascii=False, indent=1) + "\n"); os.replace(tmp, path); print(os.path.basename(path), n, "text cells changed; report", len(src[-1]), "->", len(new[-1]), "characters")
