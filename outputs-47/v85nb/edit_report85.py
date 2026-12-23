"""Turns V80's report texts into V85's (v85nb/report/*.md): every replacement must match exactly once, longer new passages come from report_parts/, measured numbers from
numbers85.json ({NAME} in the texts). Written with Claude."""
import json, re
from pathlib import Path
H = Path(__file__).resolve().parent; OLD = H.parent / "v80nb/report"; N = json.load(open(H / "numbers85.json")); used = set(); P = lambda n: (H / "report_parts" / n).read_text()
def fill(t):
    def one(m): used.add(m[1]); return str(N[m[1]])
    return re.sub(r"\{([A-Z][A-Z0-9_]*)\}", one, t)
def sub(name, pairs=(), cuts=()):
    s = (OLD / name).read_text()
    for a, b, new in cuts:  # from a up to (not including) b, or to the end if b is None
        assert s.count(a) == 1, (name, s.count(a), a[:70]); i = s.index(a); j = s.index(b, i + len(a)) if b else len(s); s = s[:i] + new + s[j:]
    for a, b in pairs:
        assert s.count(a) == 1, (name, s.count(a), a[:70]); s = s.replace(a, b)
    (H / "report" / name).write_text(fill(s))
sub("a1_models.md", [("自我修正、寫搜尋用的函式、檢查答案", "自我修正、寫搜尋程式、檢查答案")])
sub("a1.md", [
 ("- 7B 用 in-context learning；Qwen3-8B 與 Qwen3.5-9B 先推理再寫程式。三個模型都只做推論。\n- Public leaderboard 為 **0.9700**，第一版是 0.8300。",
  "- 7B 用 in-context learning；Qwen3-8B 與 Qwen3.5-9B 先推理再寫程式。三個模型都只做推論。\n- 題目一律由模型解。容易讀錯的用詞在 prompt 中說明，程式只負責執行與投票。\n- Public leaderboard 為 **@@SCORE@@**，第一版是 0.8300。"),
 ("投票前先套用輸出形式規則（見下方）。", "投票只比較輸出是否相同，不看敘述的用詞。另外有一條**一致規則**：Qwen3-8B 修正前的 4 份與 Qwen3.5-9B 的 4 份中，至少 7 份輸出相同時，直接採用這個答案（第 4 題）。這次因此改變 {N_AGREE} 題。"),
 ("步驟 6 約 12 分鐘（一張 GPU）", "步驟 6 約 13 分鐘（一張 GPU）"),
], [("6. **搜尋步驟。** 題目問", "7. **最後檢查。**", P("a1_step6.md")), ("**針對 test 敘述的調整**", "**安全與正規化**", P("a1_adjust.md")), ("- 本 notebook 顯示的輸出，是用存下的模型回答", None, P("a1_repro.md"))])
sub("a2.md", [("搜尋步驟只適用其中 2 題，這 2 題的對錯都沒有因此改變（第 4 題），所以最終系統仍是 115 題。", "{A2_SEARCH}")])
sub("a3.md", [("下表在版本 31–77 的流程上測量。", "下表在版本 31–77 的流程上測量。")])
sub("a4.md", [
 ("後期的進步來自輸出形式規則與敘述用詞釐清，它們是針對這份 test 寫的。", "後期的進步來自針對這份 test 敘述的調整：先是輸出形式規則，最後全部改成 prompt 中的用詞說明。"),
 ("| **80** | 加入搜尋步驟，只改變 1 題（**本 notebook**） | **0.9700** |", "| 80 | 加入搜尋步驟，只改變 1 題 | 0.9700 |\n| **85** | 27 條規則、2 條改寫與固定的搜尋迴圈全部改成 prompt；加入一致規則。與版本 80 差 {N_DIFF} 題（**本 notebook**） | **@@SCORE@@** |"),
 ("下表是拿掉一個部分後，答案改變的題數。它只表示影響的大小，不表示對錯。除了搜尋步驟，其他各列都在版本 77 上測量。", "下表是從版本 85 拿掉一個部分後，答案改變的題數。它只表示影響的大小，不表示對錯。"),
 ("版本 80 已經修正。", "版本 80 起已經修正。"),
 ("| 7B 換成 Seed-Coder-8B（版本 31 的流程） |", "| Qwen3.5-9B 換成 Ornith-1.5-9B | 驗證集 115 → 115，沒有任何一題的對錯改變 | 由 Qwen3.5 訓練而來，錯得太像 |\n| 把課程寫得最精確的 test 敘述當作範例（只有敘述，沒有答案），學習出題者的慣例 | 64 題模糊的敘述：對 24 → 26 題，沒有達到事先定的 +6 題 | 慣例因題而異，從別的題目學不到 |\n| 7B 換成 Seed-Coder-8B（版本 31 的流程） |"),
 ("投票、規則與檢查只能處理第二個。所有模型都讀錯同一個用詞時，有用的是把敘述說清楚。", "投票、規則與檢查只能處理第二個。所有模型都讀錯同一個用詞時，有用的是把敘述說清楚。{LESSON2}"),
 ("把問題拆小有幫助：模型寫不出正確的公式，卻能正確描述一次操作，剩下的交給程式計算。", "換一種解法有幫助：模型猜不出正確的公式，卻能寫出一步一步搜尋的程式。"),
], [("**(2) 針對 test 敘述的調整", "**(3) 各部分影響多少答案**", P("a4_wording.md") + P("a4_notes.md") + P("a4_search.md") + P("a4_limit.md")),
    ("| 拿掉的部分 | 答案改變的題數", "**(4) 離線評估能不能預測 public？**", "{ABLATION}\n\n")])
sub("a5.md", [
 ("- **輸出形式規則與用詞釐清**：由 Claude 協助閱讀 test 的敘述與候選輸出、找出可能的錯誤，並撰寫規則與改寫文字。過程中沒有使用標準答案。", "- **用詞說明**：由 Claude 協助閱讀 test 的敘述與候選輸出、找出可能的錯誤，並撰寫 prompt 中的說明文字（版本 80 以前則是輸出形式規則）。過程中沒有使用標準答案。"),
 ("- **搜尋步驟**：由 Claude 提出並撰寫，包括固定的搜尋程式、給模型的 prompt 與採用的條件。", "- **搜尋步驟**：由 Claude 提出，並撰寫給模型的 prompt 與採用的條件。搜尋程式由 Qwen3-8B 撰寫。"),
 ("它們的影響只透過上面的規則、用詞釐清與搜尋步驟。", "它們的影響只透過上面的用詞說明與搜尋步驟。")])
print("report written; numbers not used:", sorted(set(N) - used))
