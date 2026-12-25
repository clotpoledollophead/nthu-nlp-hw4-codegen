"""Build the V101 notebook: the source nb101_src.py and version 95's report (../v95nb/build95.py: the changes of ../v94nb/edits94.py, the clean-up of ../v94nb/plain94.py and the list LATE below) with the changes of ../v97nb/text97.json, ../v98nb/text98.json, ../v99nb/text99.json, ../v100nb/text100.json and then text101.json ("REPORT": [old, new] pairs), filled from numbers101.json.
The report template (first commit, 4f74a01) is not touched: no change may contain one of its lines, and every line must still be there in the original order. Usage: build101.py OUT.ipynb. Generative AI usage: written with Claude."""
import json, os, re, subprocess, sys
from pathlib import Path
H = Path(__file__).resolve().parent; ROOT = H.parents[1]; NUMBERS = Path(os.environ.get("NUMBERS", H / "numbers101.json")); os.environ["NUMBERS"] = str(NUMBERS); sys.path.insert(0, str(H.parent / "v94nb"))
from edits94 import EDITS; import plain94
N = json.load(open(NUMBERS)); SCORE = N["SCORE101"] if re.fullmatch(r"0\.\d{4}", N["SCORE101"]) else None; PARTS = N["PARTS"]; TEXT = json.load(open(H.parent / "v97nb/text97.json"))["REPORT"] + json.load(open(H.parent / "v98nb/text98.json"))["REPORT"] + json.load(open(H.parent / "v99nb/text99.json"))["REPORT"] + json.load(open(H.parent / "v100nb/text100.json"))["REPORT"] + json.load(open(H / "text101.json"))["REPORT"]
orig = json.loads(subprocess.run(["git", "show", "4f74a01:NLP_HW4_NTHU_115065538.ipynb"], cwd=ROOT, capture_output=True, text=True, check=True).stdout); TEMPLATE = next("".join(c["source"]) for c in orig["cells"] if "Kaggle username" in "".join(c["source"])).split("\n")
def fill(text):
    text = re.sub(r"\{([A-Z][A-Z0-9_]*)\}", lambda m: str(N[m[1]]), text); assert "@@" not in text, text[:200]; return text
report = "".join(json.load(open(H.parent / "v87nb/nb87_final.ipynb"))["cells"][-1]["source"]); fixed = [t for t in TEMPLATE if t.strip() and t.strip() != "Answer:"]
def change(a, b, regex=False):
    """One passage of the report (found exactly once, never a line of the template) gets its new text."""
    global report; n = len(re.findall(a, report)) if regex else report.count(a); assert n == 1, (n, a[:70]); assert not any(t in a for t in fixed), a[:60]
    report = re.sub(a, lambda m: fill(b), report) if regex else report.replace(a, fill(b))
for a, b in EDITS + [("Public leaderboard 為 **0.9300**，第一版是 0.8300。", "Public leaderboard 為 **{SCORE101}**，第一版是 0.8300。")]: change(a, b)
a = "\nYour public leaderboard score: 0.9300\n"; assert report.count(a) == 1; report = report.replace(a, "\nYour public leaderboard score:" + (f" {SCORE}" if SCORE else "") + "\n")
report = plain94.report(report)  # only the submitted system and the main versions that lead to it
LATE = [  # (text in version 94's report, text now, pattern?)
    ("就是版本 87 與版本 94 的提交檔。", "就是版本 87 與版本 101 的提交檔。", False),
    (r"\| \*\*94\*\* \| 版本 92，加上[^\n|]*（\*\*本 notebook\*\*） \| \*\*[^|\n]*\*\* \|", "| 94 | 版本 92，加上告訴裁判精確的敘述是怎麼寫成的、步驟 8c（名稱中性的程式）、顯示能分辨對手的呼叫、沒有寫出選擇的推理算作無法決定 | {SCORE94} |\n| 95 | 版本 94，加上{NEW95} | {SCORE95} |\n| 97 | 版本 95，加上{NEW97} | {SCORE97} |\n| 98 | 版本 97，加上{NEW98} | {SCORE98} |\n| 99 | 版本 98，加上{NEW99} | {SCORE99} |\n| 100 | 版本 99，加上{NEW100} | {SCORE100} |\n| **101** | 版本 100，加上{NEW101}（**本 notebook**） | **{SCORE101}** |", True),
    ("所以版本 94 不再另外問", "所以版本 94 之後不再另外問", False),
]
if "lastline" in PARTS: LATE.append(("用推理模式再比較一次，這次一定要選一個。", "用推理模式再比較一次，這次一定要選一個。推理或回答到達長度上限、沒有寫到最後一行時，在模型自己的文字後面補上「Answer:」，再讀取這個位置上 A 與 B 的機率，當作它的一票。", False))
if "forms" in PARTS: LATE += [
    ("只把證據相加時，有標籤的簡短敘述可以從 104 題升到 107 題。", "只把證據相加時（當時接續程式只有一種開頭），有標籤的簡短敘述可以從 104 題升到 108 題。", False),  # the paragraph describes the measurement of that time (+6 -2, 9 changes on the test)
    ("步驟 8：接續 Python 檔案；步驟 8c：對名稱中性的函式寫程式", "步驟 8：接續 Python 檔案與練習網頁；步驟 8c：對名稱中性的函式寫程式", False),
    ("但只用來提供其他可能的結果，不計票。", "但只用來提供其他可能的結果，不計票。\n\n"
     "   簡短的敘述很像教學網站的練習題。作者心裡的定義（常數、找不到時回傳什麼）常是這類網頁的習慣，敘述裡沒有寫。所以 7B 對簡短的敘述再接續五種固定的開頭，各 40 份：註解裡寫著題目的程式檔、練習網頁、先寫說明再寫解答的練習網頁（Sun et al., 2023）、只缺函式內容的檔案（fill-in-the-middle），以及先用 C++ 再用 Python 解題的練習網頁。"
     "敘述照原文，沒有已解的例子、呼叫的結果或網站名稱，每一題的開頭都相同。這些程式不增加對手，只當作步驟 12 的證據：一個結果的比例取六種開頭的平均。", False),
    ("7B 接續程式中兩個結果的比例差、", "7B 接續程式中兩個結果的比例差（簡短的敘述取六種開頭的平均）、", False),
    ("步驟 7–12 約再加 6 小時（一張 GPU）", "步驟 7–12 約再加 7.5 小時（一張 GPU）", False),
    ("| 所有程式都犯同一個誤解，候選中沒有正確的結果 |", "| 簡短的敘述：只用一種開頭時，7B 偶爾偏向一個奇怪的結果 | 證據取六種開頭的平均（步驟 8） |\n| 所有程式都犯同一個誤解，候選中沒有正確的結果 |", False),
    ("- Mu et al. (2024). ClarifyGPT.", "- Sun et al. (2023). Recitation-Augmented Language Models. ICLR 2023. arXiv:2210.01296.\n- Mu et al. (2024). ClarifyGPT.", False),
]
for a, b, regex in LATE: change(a, b, regex)
for a, b in TEXT: change(a, b)  # versions 97 to 101
# the user's order in question 1 (12-25): "Answer:" stands above "Language Model List:"
for old, new in (("它們不在提交的程式碼中。\n\nAnswer:\n\n**摘要**", "它們不在提交的程式碼中。\n\n**摘要**"), ("(Please list all the models you use)\n\nLanguage Model List: ", "(Please list all the models you use)\n\nAnswer:\n\nLanguage Model List: ")):
    assert report.count(old) == 1, old; report = report.replace(old, new)
i = next(k for k, t in enumerate(TEMPLATE) if t.startswith("Language Model List:")); assert TEMPLATE[i + 1:i + 3] == ["", "Answer:"]; TEMPLATE[i:i + 3] = ["Answer:", "", TEMPLATE[i]]
it = iter(report.split("\n")); assert all(any(l == t or (t and l.startswith(t)) for l in it) for t in TEMPLATE), "a template line is missing"
S = (H / "nb101_src.py").read_text(); S = S.replace("@@SCORE_EN@@", SCORE or "not uploaded yet"); assert "@@" not in S; cells = []
for part in re.split(r"(?m)^# %%", S)[1:]:
    md = part.startswith(" [markdown]"); s = part.split("\n", 1)[1].strip("\n"); c = {"cell_type": "markdown" if md else "code", "id": f"c{len(cells):02d}", "metadata": {}, "source": s.splitlines(True)}
    if not md: c.update(execution_count=None, outputs=[])
    cells.append(c)
texts = plain94.cells(["".join(c["source"]) if c["cell_type"] == "markdown" else None for c in cells]); a = "with step 8b (version 92) 0.9500."; assert sum(t.count(a) for t in texts if t) == 1
texts = [t and t.replace(a, f"with step 8b (version 92) 0.9500; with step 8c and what the judge is told about the exact descriptions (version 94) {N['SCORE94']}; with six beginnings of the plain programs (version 95) {N['SCORE95']}" + (f"; with the proof by steps (version 97) {N['SCORE97']}" if re.fullmatch(r"0\.\d{4}", N["SCORE97"]) else "") + f"; with the proof by steps and the programs that try every step (version 98) {N['SCORE98']}" + (f"; with up to four calls in the comparison of the short descriptions (version 99) {N['SCORE99']}" if re.fullmatch(r"0\.\d{4}", N["SCORE99"]) else "") + (f"; with the spelling rule for the exact descriptions (version 100) {N['SCORE100']}" if re.fullmatch(r"0\.\d{4}", N["SCORE100"]) else "") + ".") for t in texts]
for c, t in zip(cells, texts):
    if t is not None: c["source"] = t.splitlines(True)
cells.append({"cell_type": "markdown", "id": "report", "metadata": {}, "source": report.splitlines(True)})
nb = {"cells": cells, "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}, "language_info": {"name": "python"}}, "nbformat": 4, "nbformat_minor": 5}
Path(sys.argv[1]).write_text(json.dumps(nb, ensure_ascii=False, indent=1) + "\n"); print(len(cells), "cells; report", len(report), "characters; template intact; score", SCORE)
