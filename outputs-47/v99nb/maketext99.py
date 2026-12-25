"""Writes text99.json: the changes of version 98's report (REPORT, applied after ../v97nb/text97.json and ../v98nb/text98.json) for version 99. Every old text has to be found exactly once (build99.py). measured99.json: "RULE" (empty: only the four calls), "TRIED99": sentences about what was tried without success. Generative AI usage: written with Claude."""
import json; from pathlib import Path
H = Path(__file__).resolve().parent; M = json.load(open(H / "measured99.json")); RULE = M.get("RULE", "")
CALLS = "如果同一題的另一個對手在這兩個呼叫上的結果完全相同，就改用能把它們分開的呼叫。"
MORE = "簡短的敘述再加上接下來最短的呼叫，最多四個：這種句子沒有寫的事比較多，多看幾個結果，比較容易看出兩個結果各是哪一種函式。精確的敘述看更多呼叫反而稍微變差，所以維持兩個；選規則與步驟 11 也只看兩個。"
FORMS = "| 簡短的敘述：只用一種開頭時，7B 偶爾偏向一個奇怪的結果 | 證據取六種開頭的平均（步驟 8） |"
LAST98 = "兩個推理模型各多寫 8 份程式，一半用溫度 1.0（有標籤的 85 題共 1,360 份，沒有一個新的結果是對的）。"
V99 = ("\n\n**版本 99 的修改：簡短的敘述比較時看最多四個呼叫（步驟 9）。** 裁判原本只看兩個呼叫。讓它看最多四個之後，在練習題（188 題）與有標籤的簡短敘述（不含寫規則時用過的題目）上，分辨對錯的能力（分離度）從 0.80 變成 0.83；照同樣的決定規則，多一題變對，沒有新的錯。"
       "精確的敘述則相反：判讀的清單從 170 題變成 167 題，改寫後的有標籤題目從 119 題變成 118 題，所以那裡維持兩個呼叫。條件在看到結果之前寫好。和版本 98 相比，test 只改變第 951 題：句子是「找出兩串 tuple 中相同位置的最大值」，新的結果是每個位置上逐項的最大值，和先前只依敘述的判讀相同。這一題是設計時看過的例子，所以不是獨立的證據。{TRIED99}")
REPORT = [
    [CALLS, CALLS + MORE],
    [FORMS, FORMS + "\n| 簡短的敘述：只看兩個呼叫時，兩種讀法都說得通 | 比較時最多看四個呼叫（步驟 9） |"],
    [LAST98, LAST98 + V99.replace("{TRIED99}", M.get("TRIED99", ""))],
]
if RULE: raise SystemExit("the texts for the slower looks (E396) still have to be written")
(H / "text99.json").write_text(json.dumps({"REPORT": REPORT}, ensure_ascii=False, indent=1)); rep = Path("/tmp/claude-1037/s/880155380459/scratchpad/report98.md")
print(len(REPORT), "changes of the report"); [print("not found once:", rep.read_text().count(a), a[:60]) for a, _ in REPORT if rep.exists() and rep.read_text().count(a) != 1]
