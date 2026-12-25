"""Writes text101.json: the changes of version 100's report (REPORT, applied after text97 to text100) for version 101. Every old text has to be found exactly once (build101.py). Generative AI usage: written with Claude."""
import json; from pathlib import Path
H = Path(__file__).resolve().parent
DECIDE = "最後，步驟 9b 的程式達到一致的題目，採用它們的結果。"
COUNT = "投票只看有多少程式得到相同的輸出，以及答案是不是由數字組成，不看題目在問什麼。"
INDIRECT = "它的 prompt 與條件對所有精確的敘述都相同。過程中沒有使用標準答案。"
LAST100 = "test 只改變第 159 題，回到投票原本的小寫。這個問題就是在這一題上發現的，所以不是獨立的證據。"
V101 = ("\n\n**版本 101 的修改：「是／否」的函式，兩種結果都會測到（步驟 12）。** 寫測試的人會讓「是／否」的函式兩種結果都出現：train 與 dev 的 {YESNO} 題「是／否」函式，每一題的呼叫都同時有 True 與 False。"
        "反過來，我們的程式在這些題目上也給過「每個呼叫都相同」的是／否結果，原始敘述有 {ONESIDEDO} 個、改寫後的敘述有 {ONESIDEDS} 個，全部是錯的。所以步驟 12 的最後多一個檢查：每個呼叫都回答相同的答案，換成支持最多、而且兩種結果都有的對手；沒有這種對手就不變。這條規則只看執行的結果，沒有參數，每一題都相同。"
        "有標籤的題目（原始敘述）因此從 {BEFOREO} 題變成 {V89O} 題（第 756 題變對，沒有題目變錯），改寫後的題目與判讀的清單都不變。test 有 {ONESIDEDT} 題的程式結果裡出現過這種是／否結果，但是只有第 26 題留到最後，所以只改變這一題。這條規則就是在找第 26 題的原因時想到的，所以 test 的改變不是獨立的證據。"
        "上傳之後，public 從版本 98 的 {SCORE98} 升到 {SCORE101}：版本 99 到 101 一共改變 3 題，public 約占全部題目的三分之一，所以多對 1 題和三題都改對時的預期相符，但是題數太少，不能當成證明。")
REPORT = [
    [DECIDE, DECIDE + "還有一個只看結果的檢查：「是／否」的答案如果每個呼叫都相同，換成支持最多、而且同時有 True 與 False 的對手（第 4 題）。"],
    [COUNT, "投票只看有多少程式得到相同的輸出、答案是不是由數字組成，以及「是／否」的答案是不是每個呼叫都相同，不看題目在問什麼。"],
    [INDIRECT, "它的 prompt 與條件對所有精確的敘述都相同。步驟 12 最後的「是／否」檢查，是看到第 26 題每個呼叫都回答 False 之後想到的，理由來自 train 與 dev。過程中沒有使用標準答案。"],
    [LAST100, LAST100 + V101],
]
(H / "text101.json").write_text(json.dumps({"REPORT": REPORT}, ensure_ascii=False, indent=1)); rep = "".join(json.load(open(H.parent / "v100nb/nb100_final.ipynb"))["cells"][-1]["source"])
print(len(REPORT), "changes of the report"); [print("not found once:", rep.count(a), a[:60]) for a, _ in REPORT if rep.count(a) != 1]
