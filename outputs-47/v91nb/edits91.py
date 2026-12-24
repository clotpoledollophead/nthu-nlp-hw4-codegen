"""The changes from V87's report to V91's: those of version 90 (v90nb/edits90.py: version 89's with the shorter rule list) with the smaller weights of step 12 and the row of version 90 in the table of versions. Every old text must
occur exactly once in V87's report; {NAME} is filled from numbers91.json. The report template itself is never touched (build91.py checks it). Generative AI usage: written with Claude."""
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "v90nb")); from edits90 import EDITS as OLD
LATER = [  # (text in version 90's report, text now, how often it occurs)
    ("把 log(p／(1−p)) 相加，四種證據的權重相同：步驟 9 的比較、7B 接續程式中兩個結果的比例差、步驟 10 的反推、步驟 11 的推理（簡短敘述只留下全部支持的結果）。總和最高的對手有 3：1 以上的勝算，就換掉步驟 6 的答案。沒有學習得到的權重。",
     "再把 log(p／(1−p)) 相加：步驟 9 的比較、7B 接續程式中兩個結果的比例差、步驟 10 的反推、步驟 11 的推理（簡短敘述只留下全部支持的結果）。其中三種（比較、反推、推理）都來自 Qwen3.5-9B，錯誤會一起發生：在版本 89 有標籤的比較上，同一類別之內的相關平均是 0.42，和 7B 的證據則沒有正相關。直接相加等於把同一個意見算了好幾次，所以這三種各乘 1／(1＋2×0.42)＝0.54，再把總和放大回原來的總權重。總和最高的對手有 3：1 以上的勝算，就換掉步驟 6 的答案。權重只由相關程度決定，不是依答對的題數調整。", 1),
    ("就是版本 87 與版本 90 的提交檔。", "就是版本 87 與版本 91 的提交檔。", 1),
    ("| **90** | 和版本 89 相同，但只留下適用於一類題目的規則（**本 notebook**） | **無**（37 條一般讀題慣例，由模型選用） | **{SCORE90}** |",
     "| 90 | 和版本 89 相同，但只留下適用於一類題目的規則 | 無（37 條一般讀題慣例，由模型選用） | {SCORE90} |\n"
     "| **91** | 版本 90，但同一個模型的證據權重較小（**本 notebook**） | **無**（同上） | **{SCORE91}** |", 1),
    ("版本 90 只是拿掉 7 條規則後重新比較一次，600 題中有 {DIFF90} 題的答案和版本 89 不同。",
     "版本 90 只是拿掉 7 條規則後重新比較一次，600 題中有 {DIFF90} 題的答案和版本 89 不同。版本 91 再縮小同一個模型的證據權重。寫下這個規則之前，我只在版本 89 的資料上看過它的效果（那裡會多改變第 857 題）；在版本 90 的比較結果上，它改變了 {DIFF91} 題 test 答案，有標籤的題目與判讀的清單也沒有變差。所以它還沒有獨立的證據，留著的理由是同一個模型的意見不應該重複計算。", 1),
    ("用有標籤的題目學習各種證據的權重、", "依答對的題數學習各種證據的權重、", 1),
    ("這三種做法都沒有進步，所以沒有採用。", "這三種做法都沒有進步，所以沒有採用。有用的是考慮證據之間的相關（Balasubramanian et al., 2026）：同一個模型的證據不當成互相獨立。", 1),
]
EDITS = [list(e) for e in OLD]
for a, b, n in LATER:
    found = sum(new.count(a) for _, new in EDITS); assert found == n, (found, a[:50])
    for e in EDITS: e[1] = e[1].replace(a, b)
EDITS = [tuple(e) for e in EDITS]
if __name__ == "__main__": print(len(EDITS), "changes")
