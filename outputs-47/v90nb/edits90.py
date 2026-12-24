"""The changes from V87's report to V90's: those of version 89 (v89nb/edits89.py) with the shorter rule list, plus the row of version 89 in the table of versions. Every old text must occur exactly once in V87's report; {NAME} is
filled from numbers90.json. The report template itself is never touched (build90.py checks it). Generative AI usage: written with Claude."""
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "v89nb")); from edits89 import EDITS as OLD
LATER = [  # (text in version 89's report, text now, how often it occurs)
    ("再從 44 條規則中選出最多 2 條", "再從 37 條規則中選出最多 2 條", 1),
    ("- **44 條規則是一般的讀題慣例，不指定題目。** ", "- **37 條規則是一般的讀題慣例，不指定題目。** ", 1),
    ("所有題目看到的是同一份清單。", "所有題目看到的是同一份清單。版本 89 有 44 條，其中 7 條只被選給一、兩個 test 題，實際上等於只為那些題而寫，所以這一版拿掉；留下的每一條都被選給至少 3 個不同的 test 題，例子裡的數值是自己編的，除了 [1, 2, 3] 這類常見的短 list 以外，都沒有出現在 test 的呼叫裡。", 1),
    ("44 條規則的例子有一部分來自", "37 條規則的例子有一部分來自", 1),
    ("就是版本 87 與版本 89 的提交檔。", "就是版本 87 與版本 90 的提交檔。", 1),
    ("| **89** | 投票之後再比較兩個結果，並加入接續程式碼與反推敘述的證據（**本 notebook**） | **無**（44 條一般讀題慣例，由模型選用） | **{SCORE89}** |",
     "| 89 | 投票之後再比較兩個結果，並加入接續程式碼與反推敘述的證據 | 44 條讀題慣例，由模型選用（其中 7 條只適用一、兩題） | 0.9500 |\n"
     "| **90** | 和版本 89 相同，但只留下適用於一類題目的規則（**本 notebook**） | **無**（37 條一般讀題慣例，由模型選用） | **{SCORE90}** |", 1),
    ("- **44 條讀題規則與步驟 7–12 的 prompt**", "- **37 條讀題規則與步驟 7–12 的 prompt**", 1),
    ("正好多 4 題，和判讀一致。", "正好多 4 題，和判讀一致。版本 90 只是拿掉 7 條規則後重新比較一次，600 題中有 {DIFF90} 題的答案和版本 89 不同。", 1),
]
EDITS = [list(e) for e in OLD]
for a, b, n in LATER:
    found = sum(new.count(a) for _, new in EDITS); assert found == n, (found, a[:50])
    for e in EDITS: e[1] = e[1].replace(a, b)
EDITS = [tuple(e) for e in EDITS]; assert not any("44 條" in b.replace("版本 89 有 44 條", "").replace("| 44 條讀題慣例", "") for _, b in EDITS)
if __name__ == "__main__": print(len(EDITS), "changes")
