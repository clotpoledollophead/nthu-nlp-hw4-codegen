"""Turns V85's report texts (v85nb/report) into V87's (v87nb/report): every replacement must match exactly once, new passages come from report_parts/, measured numbers and sentences from
numbers87.json ({NAME} in the texts). Usage: edit_report87.py plain|second (V87 without or with the second look). Written with Claude."""
import json, re, sys
from pathlib import Path
H = Path(__file__).resolve().parent; OLD = H.parent / "v85nb/report"; N = json.load(open(H / "numbers87.json")) if (H / "numbers87.json").exists() else {}; used, missing = set(), set(); SECOND = sys.argv[1] == "second"; P = lambda n: (H / "report_parts" / n).read_text()
def fill(t):
    def one(m):
        used.add(m[1])
        if m[1] not in N: missing.add(m[1]); return "??" + m[1] + "??"
        return str(N[m[1]])
    return re.sub(r"\{([A-Z][A-Z0-9_]*)\}", one, t)
def sub(name, pairs=(), cuts=(), after=()):
    s = (OLD / name).read_text()
    for a, b, new in cuts:  # from a up to (not including) b, or to the end if b is None
        assert s.count(a) == 1, (name, s.count(a), a[:70]); i = s.index(a); j = s.index(b, i + len(a)) if b else len(s); s = s[:i] + new + s[j:]
    for a, b in pairs:
        assert s.count(a) == 1, (name, s.count(a), a[:70]); s = s.replace(a, b)
    for a, b in after:
        assert s.count(a) == 1, (name, s.count(a), a[:70]); s = s.replace(a, b)
    (H / "report" / name).write_text(fill(s))
if SECOND:
    sub("a1_models.md", [("步驟 2、3、6、7：推理後寫程式、自我修正、寫搜尋程式、檢查答案", "步驟 2、3、6、7、8：推理後寫程式、自我修正、爭議題再回答一次、寫搜尋程式、檢查答案"),
                         ("步驟 4：推理後寫程式，只在答案是數字、True／False 或數字串列時投票", "步驟 4、6：推理後寫程式。步驟 4 的程式只在答案是數字、True／False 或數字串列時投票，步驟 6 的程式在所有爭議題都投票")])
    sub("a1.md", [
     ("- 題目一律由模型解。容易讀錯的用詞在 prompt 中說明，程式只負責執行與投票。", "- Test 的敘述照原文輸入，沒有為單一題目寫的文字、規則或演算法。程式意見不一致的題目，會用另一種對每題都相同的 prompt 再回答一次。"),
     ("這次因此改變 1 題。\n6. **搜尋步驟。**", "這次因此改變 {N_AGREE} 題。\n" + P("a1_second.md") + "7. **搜尋步驟。**"),
     ("這次只取代了 1 題。\n7. **最後檢查。**", "{SEARCH_TEXT}\n8. **最後檢查。**"),
     ("至少 3 次改成同一組新輸出時才替換。這次沒有替換任何答案。", "至少 3 次改成同一組新輸出時才替換。{CHECK_TEXT}"),
     ("| 步驟 7 之後（最終） | @@DFIN@@ |", "| 步驟 6 之後 | @@DSEC@@ |\n| 步驟 8 之後（最終） | @@DFIN@@ |"),
     ("Qwen3-8B 的步驟 2、3、7 合計約 3.5 小時，步驟 6 約 13 分鐘（一張 GPU），Qwen3.5-9B 約 1.6 小時（兩張 GPU）。", "Qwen3-8B 的步驟 2、3、8 合計約 3.5 小時，步驟 7 約 13 分鐘（一張 GPU），Qwen3.5-9B 的步驟 4 約 1.6 小時（兩張 GPU），步驟 6 {T_SECOND}。"),
    ], [("**針對 test 敘述的調整**", "**安全與正規化**", P("a1_general.md")), ("- 本 notebook 顯示的輸出，是用存下的模型回答", None, P("a1_repro.md"))])
    sub("a2.md", [("??\n\n", ""), ("再加 Qwen3.5-9B（**最終系統的投票**）| **115** |" if False else "| 再加 Qwen3.5-9B（**最終系統的投票**） | **115** |", "| 再加 Qwen3.5-9B（步驟 5 的投票） | 115 |\n| 再加爭議題的第二次作答（**最終系統**） | **{VAL_FINAL}** |"),
                  ("| 最終系統拿掉 7B | 110 |", "| 步驟 5 的投票拿掉 7B | 110 |"), ("| 最終系統拿掉 Qwen3-8B | 113 |", "| 步驟 5 的投票拿掉 Qwen3-8B | 113 |")])
else:
    sub("a1_models.md", [("步驟 2、3、6、7：推理後寫程式、自我修正、寫搜尋程式、檢查答案", "步驟 2、3、6：推理後寫程式、自我修正、檢查答案")])
    sub("a1.md", [
     ("- 題目一律由模型解。容易讀錯的用詞在 prompt 中說明，程式只負責執行與投票。", "- Test 的敘述照原文輸入，沒有為單一題目寫的文字、規則或演算法。程式只負責執行與投票。"),
     ("這次因此改變 1 題。\n", "這次因此改變 {N_AGREE} 題。\n"),
     ("至少 3 次改成同一組新輸出時才替換。這次沒有替換任何答案。", "至少 3 次改成同一組新輸出時才替換。{CHECK_TEXT}"),
     ("| 步驟 7 之後（最終） |", "| 步驟 6 之後（最終） |"),
     ("Qwen3-8B 的步驟 2、3、7 合計約 3.5 小時，步驟 6 約 13 分鐘（一張 GPU）", "Qwen3-8B 的步驟 2、3、6 合計約 3.5 小時（一張 GPU）"),
    ], [("6. **搜尋步驟。**", "7. **最後檢查。**", ""), ("**針對 test 敘述的調整**", "**安全與正規化**", P("a1_general_plain.md")), ("- 本 notebook 顯示的輸出，是用存下的模型回答", None, P("a1_repro.md"))], after=[("7. **最後檢查。**", "6. **最後檢查。**"), ("沙箱執行、投票、搜尋與 CSV 都在", "沙箱執行、投票與 CSV 都在")])
    sub("a2.md", [("??\n\n", ""), ("前一個版本（0.9500）的三個模型中，有一個是微調過的 1.5B。", "較早的版本 61（public 0.9500）的三個模型中，有一個是微調過的 1.5B。"),
                  ("| 再加微調的 1.5B（前一版，public 0.9500） | 114 |", "| 再加微調的 1.5B（版本 61 的組合） | 114 |")])
sub("a3.md")
sub("a5.md", [
 ("- **用詞說明**：由 Claude 協助閱讀 test 的敘述與候選輸出、找出可能的錯誤，並撰寫 prompt 中的說明文字（版本 80 以前則是輸出形式規則）。過程中沒有使用標準答案。",
  ("- **第二次作答的 prompt**：由 Claude 提出，並撰寫簡短的閱讀說明（每一題相同）與選取範例的程式。\n" if SECOND else "") + "- **較早版本的規則與人工改寫（版本 45–86，本版已全部移除）**：由 Claude 協助閱讀 test 的敘述與候選輸出、找出可能的錯誤並撰寫。過程中沒有使用標準答案。"),
 ("它們的影響只透過上面的用詞說明與搜尋步驟。", "它們在較早版本中影響了規則、改寫與搜尋步驟" + ("，在本版中只影響閱讀說明的方向。" if SECOND else "，本版都已移除。")),
 ("- **搜尋步驟**：由 Claude 提出，", "- **搜尋步驟（版本 80–86，本版已移除）**：由 Claude 提出，")])
a4 = [P(n) for n in ("a4_summary.md", "a4_versions.md", "a4_history.md", "a4_general.md", "a4_steps.md", "a4_ablation.md", "a4_offline.md", "a4_failed.md", "a4_lessons.md")]; v85 = (OLD / "a4.md").read_text(); refs = v85[v85.index("**參考文獻**"):]
if not SECOND:  # no general method was adopted: the next section only describes what was tried
    a, b = "敘述照原文輸入，並改用對所有題目都相同的方法處理讀錯的問題（下一節）。", "敘述照原文輸入。下一節是我為了彌補這些題目而試過的一般性方法。"; assert a4[2].count(a) == 1; a4[2] = a4[2].replace(a, b)
(H / "report/a4.md").write_text("\n" + fill("\n\n".join(x.strip("\n") for x in a4 + [refs])) + "\n")
if __name__ == "__main__": bad = [f.name for f in (H / "report").glob("a*.md") if "??" in f.read_text()]; print("a1 to a5 written | unfinished texts in:", bad, "| still missing:", sorted(missing), "| not used:", sorted(set(N) - used))
