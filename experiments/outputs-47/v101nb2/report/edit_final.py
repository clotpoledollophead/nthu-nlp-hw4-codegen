"""Last wording fixes of the report after a strict reading (12-27). Run after standalone.py and before build_report3.py.
Only the text of s1.md ... s5.md changes: no measured number, no answer and no code cell. Every replaced passage has to be there exactly once.
  rule wording that comes from test descriptions is said openly (question 1 (8), question 4 (14), question 5);
  the readings of test outputs were also a condition for adopting some changes (question 4 (2), question 5);
  the labelled set: only for error types while steps 1-6 were built, the main pass condition for steps 7-12 (question 4 (10));
  why the judge note of version 94 is in both final files, and where the 6 : 1 limit of rule one comes from (question 4 (6));
  FP8: vLLM converts the official bf16 weights when it loads them (question 1 (5)); all package versions (question 1 (10));
  names and links of three public models (questions 2, 3, 4); the first code cell installs the other packages (question 4 (15)).
Usage: python3 edit_final.py. Written with Claude."""
from pathlib import Path

H = Path(__file__).resolve().parent
VERLTOOL = "https://huggingface.co/VerlTool/acecoder-fsdp_agent-qwen_qwen2.5-coder-1.5b-instruct-grpo-69k-sys12-mtrl-d1fo-280-step"
YI = "- Yi-Coder-1.5B-Chat（01.AI，2024，公開的模型）. https://huggingface.co/01-ai/Yi-Coder-1.5B-Chat\n"
LADHA = "- Ladha (1992). The Condorcet Jury Theorem, Free Speech, and Correlated Votes. American Journal of Political Science 36(3)."
EDITS = {
    1: [("敘述中常見的說法整理，每條附一個其他題目的例子。我看過 test 的敘述，沒有看過任何 test 的答案。",
         "敘述中常見的說法整理，每條附一個其他題目的例子。這些敘述也包括 test 的敘述，所以有些規則的用詞只出現在 test、train／dev 都沒有："
         "even or odd、individually、additions 與 standalone 各只出現在一題 test（第 387、857、218、143 題），either、impossible 與 using map "
         "各出現在 3–4 題，using lambda 與 string representation 各出現在 8 題。步驟 7–12 改變答案的 19 題（見 (9)）中，有 8 題含有這些用詞"
         "（第 104、143、218、387、709、838、857、899 題），所以這 8 題的改變不是獨立的證據。我看過 test 的敘述，也看過系統在 test 上的輸出；"
         "test 沒有附標準答案，我也沒有從其他地方取得。"),
        ("7B 用 bf16 權重；Qwen3-8B 與 Qwen3.5-9B 用 FP8 權重，才能放進 24 GB 的 GPU。",
         "7B 用 bf16 權重。Qwen3-8B 與 Qwen3.5-9B 下載的也是官方的 bf16 權重，由 vLLM 在載入時轉成 FP8（`quantization=\"fp8\"`），"
         "才能放進 24 GB 的 GPU；權重檔本身沒有改變，也沒有訓練。"),
        ("**套件**：transformers 5.17.0、vLLM 0.35.0（裝在獨立的環境，以子程序呼叫）、wasi-python 0.1.6、wasmtime 51.0.0。",
         "**套件**：Python 3.12、torch 2.5.1、transformers 5.17.0、accelerate 1.15.0、wasi-python 0.1.6、wasmtime 51.0.0；"
         "vLLM 0.35.0 裝在獨立的環境（torch 2.14.0、transformers 5.25.1），以子程序呼叫。")],
    2: [(YI, YI + f"- VerlTool AceCoder-GRPO-1.5B（VerlTool，公開的模型）. {VERLTOOL}\n")],
    3: [("| 監督式微調的 1.5B（公開模型） | 69 | 71 | +2 |", "| 監督式微調的 1.5B（公開模型 qwen-1.5b-coder-sft-v1） | 69 | 71 | +2 |"),
        (YI, YI + f"- VerlTool-GRPO-1.5B（VerlTool，公開的模型）. {VERLTOOL}\n"
                  "- qwen-1.5b-coder-sft-v1（dmaheshwar22，公開的模型）. https://huggingface.co/dmaheshwar22/qwen-1.5b-coder-sft-v1\n")],
    4: [("沒有，只用來比較整個方法，沒有用來改任何一題 |",
         "沒有。用來比較整個方法；有幾個修改要求它不能變差才採用（見 (6)）。沒有用來修改任何一題的答案 |"),
        ("再依敘述判讀一次 | 沒有，只當作最後的檢查 |",
         "再依敘述判讀一次 | 沒有。當作最後的檢查；簡短的敘述要所有證據都一致，是看過一次判讀之後想到的（見 (5)） |"),
        ("保留它，是因為最後可以選兩個提交、以較好的一個計分，兩個版本不同才有意義。",
         "當時保留它，是因為最後可以選兩個提交、以較好的一個計分，版本 92 與版本 94 不同才有意義。之後的版本都以版本 94 為底，所以最後的兩個檔案都包含它。"),
        ("規則一的門檻設成 6：1、10：1 或 20：1，得到的檔案都相同。設成 3：1 會多改變第 429 題，依敘述判讀是換錯。",
         "規則一的條件與 6：1 的門檻，取自一組在看到結果之前寫好的候選規則（在練習題與有標籤的題目上比較過）。事後也試過其他門檻："
         "設成 10：1 或 20：1，得到的檔案和 6：1 相同；設成 3：1 會多改變第 429 題，依敘述判讀是換錯。"),
        ("這份驗證集也太小，所以我只用它找錯誤類型、否決明顯較差的做法，不用它選版本。",
         "這份驗證集也太小。建立步驟 1–6 時，我只用它找錯誤類型、否決明顯較差的做法，不用它選版本；步驟 7–12 的每個修改，"
         "則以它和其他有標籤的題目為主要的通過條件（見 (6)）。"),
        ("每次都用有標籤的題目確認沒有變差，但它們對其他題目的好處還沒有獨立的證明。",
         "每次都用有標籤的題目確認沒有變差，但它們對其他題目的好處還沒有獨立的證明。37 條讀題規則也一樣：有些用詞只出現在 test 的敘述裡"
         "（例如 standalone、individually 各只出現在一題 test），含有這些用詞的題目，改變也不算獨立的證據。"),
        ("pip install torch nbconvert ipykernel\nexport", "pip install torch nbconvert ipykernel        # 其他套件由 notebook 的第一個程式格安裝\nexport"),
        ("--output executed.ipynb\n```\n\n**方法二：",
         "--output executed.ipynb\n```\n\nNotebook 的第一個程式格會用 pip 安裝固定版本的 transformers、accelerate、wasi-python 與 wasmtime，所以需要網路；"
         "套件已經裝好時，設 `HW4_SKIP_INSTALL=1` 跳過這一步。下面的第一個測試是在套件已經裝好、也不能下載的環境中做的。\n\n**方法二："),
        (LADHA, LADHA + "\n- Ornith-1.5-9B（ornith-ai，2026，公開的模型）. https://huggingface.co/ornith-ai/Ornith-1.5-9B")],
    5: [("規則來自 train／dev 的題目、一般慣例與敘述中常見的說法，不含任何 test 的答案。",
         "規則來自 train／dev 的題目、一般慣例與敘述中常見的說法；這些敘述也包括 test 的敘述，有些規則的用詞只出現在 test 裡"
         "（例如 standalone、individually）。規則不含任何 test 的答案。"),
        ("這些判讀用來比較整個方法的好壞，決定敘述簡短的題目要所有證據都一致才換掉答案，並比較候選的第二個最終提交。",
         "這些判讀用來比較整個方法的好壞，也是幾個修改是否採用的條件之一（判讀的結果不能變差）；它們也讓我決定敘述簡短的題目要所有證據都一致"
         "才換掉答案，並用來比較候選的第二個最終提交。")],
}
for n, pairs in EDITS.items():
    path = H / f"s{n}.md"; text = path.read_text(encoding="utf-8")
    for old, new in pairs:
        assert text.count(old) == 1, (n, text.count(old), old[:80]); text = text.replace(old, new)
    path.write_text(text, encoding="utf-8")
print("changed", sum(map(len, EDITS.values())), "passages in", len(EDITS), "answers")
