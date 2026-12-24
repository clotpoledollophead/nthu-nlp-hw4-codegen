"""The changes from V87's report to V93's: those of version 92 (v92nb/edits92.py) and, for every part that is in the notebook (PARTS in numbers93.json, the same names as in make93.py), its description, its row in the tables and its result.
Every old text must occur the given number of times in version 92's changes; {NAME} is filled from numbers93.json. The report template itself is never touched (build93.py checks it). Generative AI usage: written with Claude."""
import json, os, sys; from pathlib import Path
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent / "v92nb")); from edits92 import EDITS as OLD
PARTS = json.load(open(os.environ.get("NUMBERS", H / "numbers93.json")))["PARTS"]; has = lambda *p: all(x in PARTS for x in p)
NEW = "、".join(text for part, text in (("facts", "告訴裁判精確的敘述是怎麼寫成的"), ("names", "步驟 8c（名稱中性的程式）"), ("telling", "顯示能分辨對手的呼叫"), ("undecided", "沒有寫出選擇的推理算作無法決定"), ("again", "接近的決定多問一次")) if part in PARTS)
LATER = [  # (text in version 92's report, text now, how often it occurs)
    ("就是版本 87 與版本 92 的提交檔。", "就是版本 87 與版本 93 的提交檔。", 1),
    ("| **92** | 版本 91，加上步驟 8b：手算之後補寫的程式（**本 notebook**） | **無**（同上） | **{SCORE92}** |",
     "| 92 | 版本 91，加上步驟 8b：手算之後補寫的程式 | 無（同上） | {SCORE92} |\n"
     "| **93** | 版本 92，加上" + NEW + "（**本 notebook**） | **無**（同上） | **{SCORE93}** |", 1),
    ("{EXBOTH} 題兩者都錯。", "{EXBOTH} 題兩者都錯{EXOPENTEXT}。", 1),
    ("這兩題都是設計這一步時看過的例子，所以同樣不是獨立的證據。", "這兩題都是設計這一步時看過的例子，所以同樣不是獨立的證據。\n\n{PAIRS_TEXT}", 1),
    ("第 907 題是設計步驟 8b 時看過的例子，判讀時知道哪個是新的。", "第 907 題是設計步驟 8b 時看過的例子，{KNOWN93}判讀時知道哪個是新的。", 1),
]
if has("facts"): LATER += [
    ("程式讀取這個位置上四個字的機率。", "程式讀取這個位置上四個字的機率。精確的敘述另外附上一段固定的說明：這句話是看著完成的程式寫的，所以每個片語都是程式真的做的事；所有呼叫都是正常的呼叫；名稱比句子舊，兩者矛盾時以句子為準。", 1),
    ("| 所有程式都犯同一個誤解，候選中沒有正確的結果 |",
     "| 引數不是句子先提到的那一種時，把呼叫當成錯誤，沒有套用說明這種情況的片語；函式名稱和敘述矛盾時，相信名稱 | 告訴模型精確的敘述是怎麼寫成的（所有精確敘述用同一段文字） |\n"
     "| 所有程式都犯同一個誤解，候選中沒有正確的結果 |", 1),
]
if has("chosen"): LATER += [
    ("精確的敘述分別用有規則與沒有規則的 prompt 各問一次再平均，簡短的敘述只用有規則的（沒有選到規則時才用沒有規則的）。", "選到的規則附在 prompt 中（沒有選到規則時就不附）。", 1),
    ("兩種順序各 2 次；精確的敘述同樣分有規則與沒有規則。", "兩種順序各 2 次。", 1),
    ("| 規則蓋過敘述寫明的內容（例如大小寫） | 精確的敘述也問一次沒有規則的版本 |", "| 規則蓋過敘述寫明的內容（例如大小寫） | 版本 89–92：精確的敘述也問一次沒有規則的版本。有了上面那段說明之後，只用選到的規則比較準，所以版本 93 不再另外問 |", 1),
]
if has("telling"): LATER += [
    ("兩種順序各問 2 次；", "裁判看到兩個呼叫：兩個結果不同的呼叫中最短的兩個；如果同一題的另一個對手在這兩個呼叫上的結果完全相同，就改用能把它們分開的呼叫。兩種順序各問 2 次；", 1),
    ("| 所有程式都犯同一個誤解，候選中沒有正確的結果 |", "| 兩個對手在顯示的呼叫上完全相同，得到一字不差的比較，由很小的差別決定（test 有 {BLIND} 題） | 選能分辨對手的呼叫 |\n| 所有程式都犯同一個誤解，候選中沒有正確的結果 |", 1),
]
if has("names"): LATER += [
    ("簡短的敘述省略這一步，因為那裡的對手還需要 7B 接續程式的支持（步驟 11），只有推理模型得到的結果不可能通過。\n\n",
     "簡短的敘述省略這一步，因為那裡的對手還需要 7B 接續程式的支持（步驟 11），只有推理模型得到的結果不可能通過。\n\n"
     "**8c. 不顯示原本名稱的程式。** 函式的名稱和敘述有時互相矛盾，這時模型多半照名稱寫。例如有標籤的一題，敘述要求第 n 個 polite number，函式叫做 `is_polite`，所有程式都回傳 True 或 False。所以程式結果不一致的精確敘述，再由 Qwen3.5-9B 把函式的第一行改寫成中性的名稱（`solve(arg1, arg2)`；敘述提到的參數保留名稱），7B 對這一行寫 40 份程式。敘述不變，程式碼只檢查新的一行能不能執行、參數個數是否相同。至少一成的程式得到的新結果，成為步驟 9 多出來的對手（每題最多 2 個，這次共 {NAMEPAIRS} 個），不計票。\n\n", 1),
    ("（包括步驟 8b 的程式）", "（包括步驟 8b 的程式；步驟 8c 的對手另外加上）", 1),
    ("；步驟 7：分辨敘述的兩種寫法；步驟 8：接續 Python 檔案", "；步驟 7：分辨敘述的兩種寫法；步驟 8：接續 Python 檔案；步驟 8c：對名稱中性的函式寫程式", 1),
    ("步驟 8b：手算幾個呼叫，再寫出結果相同的程式；步驟 9–11：", "步驟 8b：手算幾個呼叫，再寫出結果相同的程式；步驟 8c：把函式的第一行改寫成中性的名稱；步驟 9–11：", 1),
    ("| 所有程式都犯同一個誤解，候選中沒有正確的結果 |", "| 函式名稱和敘述矛盾時，程式照名稱寫 | 用中性的名稱再寫一批程式（步驟 8c） |\n| 所有程式都犯同一個誤解，候選中沒有正確的結果 |", 1),
]
if has("undecided"): LATER += [
    ("用推理模式再比較一次，這次一定要選一個。", "用推理模式再比較一次，這次一定要選一個。推理到達長度上限、沒有寫出選擇的回答，算作無法決定（0），不會丟掉；不然 4 份回答中只有 1 份寫出選擇時，那一票會被當成完全確定。", 1),
]
if has("again"): LATER += [
    ("總和最高的對手有 3：1 以上的勝算，就換掉步驟 6 的答案。", "總和接近門檻的比較，運氣的影響最大，所以步驟 9 和 11 的問題換一個亂數種子再問一次（步驟 9 的每個問題 4 次，步驟 11 的每種順序 4 次），所有回答的權重相同，再重新相加。這包括精確敘述中勝算在門檻 27 倍以內的比較，以及簡短敘述中 7B 支持、但比較或推理結果不清楚的比較，這次共 {UNSURE} 個（{UNSURET} 題）。總和最高的對手有 3：1 以上的勝算，就換掉步驟 6 的答案。", 1),
]
EDITS = [list(e) for e in OLD]
for a, b, n in LATER:
    found = sum(new.count(a) for _, new in EDITS); assert found == n, (found, a[:60])
    for e in EDITS: e[1] = e[1].replace(a, b)
EDITS = [tuple(e) for e in EDITS]
if __name__ == "__main__": print(len(EDITS), "changes;", PARTS)
