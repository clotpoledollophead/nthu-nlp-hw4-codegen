"""Writes text100.json: the changes of version 99's report (REPORT, applied after text97, text98 and text99) for version 100. Every old text has to be found exactly once (build100.py). Generative AI usage: written with Claude."""
import json; from pathlib import Path
H = Path(__file__).resolve().parent
NAMES = "名稱比句子舊，兩者矛盾時以句子為準。"
ROW = "有了上面那段說明之後，只用選到的規則比較準，所以版本 94 之後不再另外問 |"
LAST99 = "新的結果是每個位置上逐項的最大值，和先前只依敘述的判讀相同。這一題是設計時看過的例子，所以不是獨立的證據。"
V100 = ("\n\n**版本 100 的修改：精確的敘述裡，有名字的答案照句子的拼法（步驟 9）。** 交出答案前，我把回傳固定文字的題目和敘述逐一比對。test 有 24 題精確的敘述把函式回傳的文字原樣寫在句子裡（例如 'Yes'、'EVEN'、'accepted'），系統的答案都和句子的拼法相同。"
        "只有一題例外（第 159 題，四季的名稱）：句子裡是小寫、沒有引號，答案卻是大寫開頭，因為選到的規則說「第一個字母大寫」。這條規則是為簡短的敘述寫的（even or odd 回傳 'Even' 或 'Odd'），有標籤的題目裡也沒有支持大寫的例子。"
        "所以精確的敘述改用另一種寫法：回傳的字和句子裡的拼法完全相同。所有精確的敘述用同一段文字，test 有 {RULETASKS} 題選到這條規則。條件在看到結果之前寫好：判讀的 170 題與有標籤的題目都不能變差（結果是 {READ} 與 {V89S} 題，都不變）。test 只改變第 159 題，回到投票原本的小寫。這個問題就是在這一題上發現的，所以不是獨立的證據。")
REPORT = [
    [NAMES, NAMES + "規則裡「有名字的答案」這一條，對精確的敘述另有一種寫法：回傳的字照句子的拼法，大小寫也相同；簡短的敘述只說出答案的名字（even or odd），才照這類練習題的習慣用大寫開頭。"],
    [ROW, ROW[:-2] + "。版本 100：有名字的答案在精確的敘述裡照句子的拼法 |"],
    [LAST99, LAST99 + V100],
]
(H / "text100.json").write_text(json.dumps({"REPORT": REPORT}, ensure_ascii=False, indent=1)); rep = "".join(json.load(open(H.parent / "v99nb/nb99_final.ipynb"))["cells"][-1]["source"])
print(len(REPORT), "changes of the report"); [print("not found once:", rep.count(a), a[:60]) for a, _ in REPORT if rep.count(a) != 1]
