"""Makes every answer of the report readable on its own: s1.md ... s5.md from q1.md ... q5.md (which edit_q1.py and edit_q4.py write). Each answer gets its own background, terms and references; references
to other questions disappear; measured numbers stay as they are, except the rows named below that did not match the log. Every replaced passage has to be there exactly once. Written with Claude."""
import re
from pathlib import Path
H = Path(__file__).resolve().parent


class Text:
    def __init__(self, name): self.s = (H / name).read_text(encoding="utf-8").rstrip("\n")
    def sub(self, a, b):
        assert self.s.count(a) == 1, (self.s.count(a), a[:100]); self.s = self.s.replace(a, b)
    def after(self, a, b): self.sub(a, a + b)
    def before(self, a, b): self.sub(a, b + a)
    def cut(self, start, end):
        """Takes out the passage from start up to (not including) end and returns it."""
        assert self.s.count(start) == 1 and self.s.count(end) == 1, (self.s.count(start), self.s.count(end), start[:60], end[:60])
        i, j = self.s.index(start), self.s.index(end); assert i < j; part = self.s[i:j]; self.s = self.s[:i] + self.s[j:]; return part
    def shift(self, first, by=1):
        """Section headings from (first) on get a higher number; references in the text are changed one by one."""
        self.s = re.sub(r"(?m)^\*\*\((\d+)\)", lambda m: f"**({int(m[1]) + (by if int(m[1]) >= first else 0)})", self.s)
    def save(self, name): (H / name).write_text(self.s.rstrip("\n") + "\n", encoding="utf-8"); print(name, len(self.s), "characters")


REF = {
    "austin": "Austin et al. (2021). Program Synthesis with Large Language Models（MBPP）. arXiv:2108.07732.",
    "hui": "Hui et al. (2024). Qwen2.5-Coder Technical Report. arXiv:2409.12186.",
    "yang": "Yang et al. (2025). Qwen3 Technical Report. arXiv:2505.09388.",
    "qwen35": "Qwen Team (2026). Qwen3.5: Towards Native Multimodal Agents. https://qwen.ai/blog?id=qwen3.5",
    "seed": "ByteDance Seed (2025). Seed-Coder: Let the Code Model Curate Data for Itself. arXiv:2506.03524.",
    "yi": "Yi-Coder-1.5B-Chat（01.AI，2024，公開的模型）. https://huggingface.co/01-ai/Yi-Coder-1.5B-Chat",
    "opencoder": "Huang et al. (2024). OpenCoder: The Open Cookbook for Top-Tier Code Large Language Models. arXiv:2411.04905.",
    "acecoder": "Zeng et al. (2025). AceCoder: Acing Coder RL via Automated Test-Case Synthesis. ACL 2025. arXiv:2502.01718.",
    "vllm": "Kwon et al. (2023). Efficient Memory Management for Large Language Model Serving with PagedAttention（vLLM）. SOSP 2023. arXiv:2309.06180.",
    "lora": "Hu et al. (2022). LoRA: Low-Rank Adaptation of Large Language Models. ICLR 2022. arXiv:2106.09685.",
    "prompt": "Lester, Al-Rfou, Constant (2021). The Power of Scale for Parameter-Efficient Prompt Tuning. EMNLP 2021. arXiv:2104.08691.",
    "prefix": "Li & Liang (2021). Prefix-Tuning: Optimizing Continuous Prompts for Generation. ACL 2021. arXiv:2101.00190.",
    "grpo": "Shao et al. (2024). DeepSeekMath（GRPO）. arXiv:2402.03300.",
    "passk": "Chen et al. (2025). Pass@k Training for Adaptively Balancing Exploration and Exploitation of Large Reasoning Models. arXiv:2508.10751.",
    "unlikely": "He, Fried, Welleck (2025). Rewarding the Unlikely: Lifting GRPO Beyond Distribution Sharpening. arXiv:2506.02355.",
    "debug": "Chen et al. (2024). Teaching Large Language Models to Self-Debug. ICLR 2024. arXiv:2304.05128.",
    "algo": "Zhang et al. (2023). ALGO: Synthesizing Algorithmic Programs with LLM-Generated Oracle Verifiers. NeurIPS 2023. arXiv:2305.14591.",
    "plan": "Jiang et al. (2024). Self-planning Code Generation with Large Language Models. ACM TOSEM. arXiv:2303.06689.",
    "scot": "Li et al. (2023). Structured Chain-of-Thought Prompting for Code Generation. arXiv:2305.06599.",
    "cgo": "Yeo, Hwang, Ma (2025). Chain of Grounded Objectives: Bridging Process and Goal-oriented Prompting for Code Generation. ECOOP 2025. arXiv:2501.13978.",
    "mot": "Pan, Zhang (2025). MoT: Modularization-of-Thought Prompting for Effective Code Generation. arXiv:2503.12483.",
    "clarify": "Mu et al. (2024). ClarifyGPT. FSE 2024. arXiv:2310.10996.",
    "tos": "Katz, Kokel, Srinivas, Sohrabi (2024). Thought of Search: Planning with Language Models Through The Lens of Efficiency. NeurIPS 2024. arXiv:2404.11833.",
    "wray": "Wray, Kirk, Laird (2024). Eliciting Problem Specifications via Large Language Models. arXiv:2405.12147.",
    "recite": "Sun et al. (2023). Recitation-Augmented Language Models. ICLR 2023. arXiv:2210.01296.",
    "reviewer": "Zhang et al. (2022). Coder Reviewer Reranking for Code Generation. arXiv:2211.16490.",
    "round": "Allamanis, Panthaplackel, Yin (2024). Unsupervised Evaluation of Code LLMs with Round-Trip Correctness. ICML 2024. arXiv:2402.08699.",
    "rsa": "Cao et al. (2025). Pragmatic Reasoning improves LLM Code Generation. arXiv:2502.15835.",
    "expair": "Yuviler, Drachsler-Cohen (2025). ExPairT-LLM: Exact Learning for LLM Code Selection by Pairwise Queries. arXiv:2511.10855.",
    "deep": "Zhou et al. (2026). OpenDeepThink: Parallel Reasoning via Bradley–Terry Aggregation. arXiv:2605.15177.",
    "collapse": "Richter, Papadakis (2026). Underspecification does not imply Incoherence: The Risks of Semantic Collapse in Coding Models. arXiv:2607.01953.",
    "ising": "Balasubramanian, Podkopaev, Kasiviswanathan (2026). Dependence-Aware Label Aggregation for LLM-as-a-Judge via Ising Models. ICML 2026. arXiv:2601.22336.",
    "xu": "Xu et al. (2024). Does Few-Shot Learning Help LLM Performance in Code Synthesis? arXiv:2412.02906.",
    "afrin": "Afrin et al. (2026). Large Language Models for Code Generation from Multilingual Prompts: A Curated Benchmark and a Study on Code Quality. arXiv:2607.14816.",
    "ma": "Ma, Zhang (2026). When Does Overriding the Majority Vote Help? arXiv:2611.31165.",
    "ladha": "Ladha (1992). The Condorcet Jury Theorem, Free Speech, and Correlated Votes. American Journal of Political Science 36(3).",
    "mbr": "Shi et al. (2022). Natural Language to Code Translation with Execution. EMNLP 2022. arXiv:2204.11454.",
    "minp": "Nguyen et al. (2025). Turning Up the Heat: Min-p Sampling for Creative and Coherent LLM Outputs. ICLR 2025. arXiv:2407.01082.",
    "topn": "Tang, Liu, Xu, Huang (2024). Top-nσ: Not All Logits Are You Need. arXiv:2411.07641.",
    "cd": "Li et al. (2023). Contrastive Decoding: Open-ended Text Generation as Optimization. ACL 2023. arXiv:2210.15097.",
    "uscd": "Wang et al. (2024). USCD: Improving Code Generation of LLMs by Uncertainty-Aware Selective Contrastive Decoding. arXiv:2409.05923.",
    "anchor": "Tian, Zhang (2025). Selective Prompt Anchoring for Code Generation. ICML 2025. arXiv:2408.09121.",
    "adadec": "He et al. (2025). AdaDec: A Uncertainty-Guided Lookahead Decoding Framework for LLM-Based Code Generation. FSE 2026. arXiv:2506.08980.",
    "repeat": "Leviathan, Kalman, Matias (2025). Prompt Repetition Improves Non-Reasoning LLMs. arXiv:2512.14982.",
    "turn": "Du, Yang, Welleck (2025). Optimizing Temperature for Language Models with Multi-Sample Inference. ICML 2025. arXiv:2502.05234.",
}
refs = lambda number, keys: f"\n\n**({number}) 參考文獻**\n\n" + "\n".join("- " + REF[k] for k in keys.split())
TASK = "每一題有一句英文敘述、函式的標頭和幾個呼叫的輸入，要寫出 Python 函式；提交的是每個呼叫執行之後的回傳值。"

# ================================================================ question 1
t = Text("q1.md")
t.sub("| Qwen/Qwen2.5-Coder-7B-Instruct | 7,615,616,512 |", "| Qwen/Qwen2.5-Coder-7B-Instruct（revision `c03e6d3`；Hui et al., 2024） | 7,615,616,512 |")
t.sub("| Qwen/Qwen3-8B（revision `b968826`） |", "| Qwen/Qwen3-8B（revision `b968826`；Yang et al., 2025） |")
t.sub("| Qwen/Qwen3.5-9B（revision `c202236`） |", "| Qwen/Qwen3.5-9B（revision `c202236`；Qwen Team, 2026） |")
t.sub("第 2–4 題的比較實驗另外評估過其他模型，例如微調過的 Qwen2.5-Coder-1.5B、Seed-Coder-8B 與多個 1.5B 模型。它們不在提交的程式碼中。",
      "開發過程中另外評估過其他模型，例如微調過的 Qwen2.5-Coder-1.5B、Seed-Coder-8B 與多個 1.5B 模型。它們不在提交的程式碼中。")
t.after("**(1) 摘要**\n\n", f"- 作業：{TASK}\n")
t.sub("本題依序說明資料與規則 (3)、系統總覽 (4)、共用的設定 (5)、每個步驟的做法 (6)、一題從頭到尾的例子 (7)、避免針對單一題目的做法 (8)、結果 (9) 與執行環境 (10)。完整的 prompt 與 37 條讀題規則放在第 4 題最後的附錄 A 與 B。",
      "內容依序是：名詞 (2)、資料與規則 (3)、系統總覽 (4)、共用的設定 (5)、每個步驟的做法 (6)、一題從頭到尾的例子 (7)、避免針對單一題目的做法 (8)、結果 (9)、執行環境 (10)、參考文獻 (11)、完整的 prompt (12) 與 37 條讀題規則 (13)。")
t.cut("**(2) 本報告用到的名詞**", "**(3) 資料與作業規則**")
t.before("**(3) 資料與作業規則**", """**(2) 名詞**

- **7B**（或 Coder-7B）：Qwen2.5-Coder-7B-Instruct。**推理模型**：Qwen3-8B 與 Qwen3.5-9B，寫回答之前先寫一段推理。
- **In-context learning**：把幾題已解的題目放進 prompt 當範例，不更新模型的參數。
- **候選**：模型替一題寫的一份程式。**覆蓋**：至少有一份候選正確的題數，也就是投票的上限。
- **執行投票**：執行所有候選，輸出完全相同的分成一組，票數最多的組勝出。
- **對手**：同一題中，和目前的答案不同的另一個結果。**裁判**：比較兩個結果的 Qwen3.5-9B。**證據**：支持或反對一個對手的訊號。
- **主要的檔案**：步驟 12 寫出的 `submission.csv`。**第二個檔案**：步驟 13 寫出的 `submission_second.csv`。
- **版本**：開發時每個系統有一個編號。版本 87 是步驟 1–6 的答案；版本 101 是最終系統（步驟 1–12），也就是主要的檔案。
- **簡短的敘述**與**精確的敘述**：test 敘述的兩種寫法，由步驟 7 分辨。
- **有標籤的題目**：train 與 dev 的題目，有參考答案。
- **分離度**（AUC）：任選一個正確的對手和一個錯誤的對手，證據給正確的那個較高分的機率。0.5 等於亂猜，1 是完全分開。

""")
t.sub("- 只使用競賽提供的檔案。Test 的每個輸入", "- 只使用競賽提供的檔案。題目來自 MBPP（Austin et al., 2021），test 有一部分的敘述由主辦單位改寫得更精確。Test 的每個輸入")
t.sub("其他步驟都用 vLLM。7B 用", "其他步驟都用 vLLM（Kwon et al., 2023）。7B 用")
t.sub("提示中寫明這些值來自它自己的程式，不是正確答案，而且可能是錯的。", "提示中寫明這些值來自它自己的程式，不是正確答案，而且可能是錯的。讓模型看執行結果來修正程式的想法來自 Chen et al.（2024）。")
t.sub("至少 7 份輸出相同時，直接採用這個答案（第 4 題 (7)）。這次因此改變 1 題。",
      "至少 7 份輸出相同時，直接採用這個答案。門檻先寫好，再用 98 題 train 測試：這 8 份中至少 7 份一致、但和 7B 的多數不同的有 14 題，推理模型對 7 題，7B 對 2 題，兩邊都錯 5 題。這次因此改變 1 題 test。")
t.sub("**步驟 9：比較兩個結果。** 結果不同時，敘述通常說得出要的是哪一個。", "**步驟 9：比較兩個結果。** 結果不同時，敘述通常說得出要的是哪一個（兩兩比較候選的做法，也見於 Yuviler & Drachsler-Cohen, 2025 與 Zhou et al., 2026）。")
t.sub("再從 37 條讀題規則中選出最多 2 條（附錄 B）。", "再從 37 條讀題規則中選出最多 2 條（原文見 (13)）。")
t.sub("然後計算原敘述的機率，不產生文字。", "然後計算原敘述的機率，不產生文字。用敘述的機率挑選程式的想法來自 Zhang et al.（2022）與 Cao et al.（2025）；由程式回到敘述的檢查也見於 Allamanis et al.（2024）。")
t.sub("直接相加等於把同一個意見算了好幾次，所以", "直接相加等於把同一個意見算了好幾次（Balasubramanian et al., 2026 也指出，把有共同錯誤的裁判當成互相獨立，會很有把握卻是錯的），所以")
t.sub("理由是寫測試的人會讓兩種結果都出現（第 4 題 (5)）。這個檢查只看執行的結果，每一題都相同。",
      "理由是寫測試的人會讓兩種結果都出現：train 與 dev 的 17 題「是／否」函式，每一題的呼叫都同時有 True 與 False；我們的程式在這些題目上給過 10 個「每個呼叫都相同」的結果（原始敘述 7 個、改寫後的敘述 3 個），全部是錯的。這個檢查只看執行的結果，每一題都相同。")
t.sub("精確的敘述在這裡改用另一段文字，寫明上面這件事，並附一個虛構的例子（附錄 B）。", "精確的敘述在這裡改用另一段文字，寫明上面這件事，並附一個虛構的例子（原文見 (13) 的最後）。")
t.sub("這兩題的證據，以及為什麼不放進主要的檔案，寫在第 4 題 (5) 與 (6)。", """**為什麼這兩題不放進主要的檔案？** 兩題幾乎都只靠推理這一種證據，把握較小：

| 題號 | 敘述要什麼 | 主要的檔案（一個呼叫） | 第二個檔案 | 沒有放進主要檔案的原因 |
|---:|---|---|---|---|
| 534 | 在文字中尋找一個字串，並找出它的位置 | 只有起點：`7` | 字串、起點、終點：`['programming', 7, 18]` | 附例子的推理兩次都選新的答案，沒有例子的推理（步驟 11）四次都選原本的答案，兩者相反 |
| 490 | 反過來也出現的 pair，不重複，小的數在前 | 依出現的順序：`[[8, 9], [10, 11]]` | 集合，依文字排序：`[[10, 11], [8, 9]]` | 只差在順序。規則二是看著這一題想到的，有標籤的題目裡也沒有回傳集合的答案可以檢查它 |

規則一用有標籤的簡短敘述和一組練習題檢查過（練習題是由精確的 test 敘述縮短成的簡短句子，用系統對精確敘述的答案當作答案）：只用步驟 12 時 6 題換對、1 題換錯；接著再用規則一，合計 12 題換對、2 題換錯。""")
t.sub("過程中沒有使用標準答案（詳見第 4 題 (5)）。", "過程中沒有使用標準答案。")
t.sub("| 階段 | dev（31 題） |", "先看 dev 的 31 題。1 題約 3.2 個百分點，所以 1–2 題的差距視為雜訊：\n\n| 階段 | dev（31 題） |")
t.sub("Dev 在加入推理模型後沒有進步，public 卻明顯進步（第 4 題）。31 題太少，看不出這種差別。",
      "Dev 在加入推理模型後沒有進步，public 卻明顯進步：沒有推理模型的版本最高是 0.8950，版本 87 是 0.9300。31 題太少，看不出這種差別。")
t.sub("步驟 7–12 用 train 與 dev 中可以用 JSON 比對的 128 題評估，敘述有原始與改寫兩種寫法。程式和 test 完全相同，題目不會出現在自己的例子裡：",
      "步驟 7–12 用有標籤的 128 題評估，也就是 train 與 dev 的 134 題中，答案可以用 JSON 完全比對的部分。敘述有兩種：原始的簡短敘述，以及由 Qwen3-8B 改寫成 test 寫法的精確敘述（只用來評估，答案不變）。流程和 test 相同，題目不會出現在自己的例子裡：")
t.sub("步驟 13 的第二個檔案再改變 2 題，public 同樣是 0.9650。每一題改了什麼、為什麼改，列在第 4 題 (6)。",
      "這 19 題中，5 題是簡短的敘述，14 題是精確的敘述；9 題差在結果的形式（字串或 list、有沒有攤平、順序、大小寫），10 題差在算的是什麼（個數、次數、定義、特殊情況）。步驟 13 的第二個檔案再改變 2 題，public 同樣是 0.9650。")
t.s += refs(11, "austin hui yang qwen35 vllm debug recite expair deep wray tos reviewer rsa round ising")
# 12-26, 15:15: the notebook carries the saved answers itself (asked for by the user; the homework allows only the .ipynb in the zip)
t.sub("- **顯示的輸出**：本 notebook 顯示的輸出，是用存下的模型回答重新執行得到的（設定 `HW4_REUSE_DIR`）。沙箱執行", "- **直接執行就能重現**：這份 notebook 的第二個程式格 `SAVED_ANSWERS` 內含三個模型的回答，所以直接執行就會得到提交的檔案，不需要 GPU，約 13 分鐘。這裡顯示的輸出就是這樣得到的。沙箱執行")
t.sub("- **存下的回答**：這些回答是逐版累積的，prompt 改過的題目才重新生成。每一個 prompt 都與本 notebook 產生的相同，沒有缺少的回答。", "- **內含的回答**：這些回答是逐版累積的，prompt 改過的題目才重新生成。每一個 prompt 都與本 notebook 產生的相同，沒有缺少的回答。每份回答只留下 notebook 會讀的部分（程式、機率或最後的選擇）；逐一檢查過，讀出來的內容和完整的回答相同。")
t.sub("- **隨機性**：不設定 `HW4_REUSE_DIR` 時，所有步驟都從頭執行，取樣差異會改變少數題目。", "- **從頭產生**：把第一個程式格的 `USE_SAVED_ANSWERS` 改成 `False`，三個模型就會重新寫出所有的回答。取樣有隨機性，會改變少數題目。")
t.save("s1.md")

# ================================================================ question 2
t = Text("q2.md")
t.sub("**in-context learning（ICL）比監督式微調好，至少一樣好**。", "**in-context learning（ICL）比監督式微調好，至少一樣好**：最好的 ICL 是 61.3%；最好的微調是 51.6%，和既不微調也不放範例時相同（dev 31 題，每題一個答案）。")
t.sub("所以最終系統沒有微調。較早的版本 31 用過一個微調過的 1.5B。它在投票中只多對 1 題（見 (6)），", "所以最終系統沒有微調，三個模型都只做推論。較早的版本 31 用過一個微調過的 1.5B。它在投票中只多對 1 題（見 (7)），")
t.sub("因此這個名額改給只做推論的 Qwen3.5-9B。", "因此這個名額改給只做推論的 Qwen3.5-9B。\n\n內容依序是：背景與名詞 (2)、實驗設定 (3)、ICL 與微調的直接比較 (4)、其他微調設定 (5)、強化學習 (6)、兩種方法在完整系統中的貢獻 (7)、ICL 的 prompt 設計 (8)、分析 (9) 與參考文獻 (10)。")
t.shift(2)
t.before("**(3) 實驗設定**", f"""**(2) 背景與名詞**

**作業。** {TASK}題目來自 MBPP（Austin et al., 2021）。`train.jsonl` 有 103 題、`dev.jsonl` 有 31 題，都附參考程式與 assert；`test.jsonl` 有 600 題，沒有答案。作業規定，要計算梯度的模型必須小於 2B，只做推論的模型必須小於 10B，最多 3 個模型。所以微調只能用 1.5B 左右的模型，ICL 則可以用到 9B 的模型。

**最終系統**（public 0.9650）用三個只做推論的模型：

- Qwen2.5-Coder-7B-Instruct（以下稱 7B；Hui et al., 2024）使用 ICL：prompt 中放 3 題最相似的已解題目，每題寫 40 份程式。
- Qwen3-8B（Yang et al., 2025）與 Qwen3.5-9B（Qwen Team, 2026）沒有範例，先推理再寫程式，每題各 4 份。
- 所有程式在沙箱中執行，用執行投票選出答案。程式的結果不同時，Qwen3.5-9B 再把目前的答案和其他結果一一比較；加上來源不同的其他證據之後，另一個結果的勝算至少 3：1 時才換掉答案。

這個答案用到的名詞：

| 名詞 | 意思 |
|---|---|
| In-context learning（ICL） | 把幾題已解的題目放進 prompt 當範例，不更新模型的參數。「檢索最相似 3 例」是依共同的字詞，替每一題挑出最像的 3 題 |
| Zero-shot | prompt 中沒有範例 |
| 監督式微調 | 用「題目 → 參考程式」更新模型的參數。LoRA、prompt tuning 與 prefix tuning 只訓練另外加上的少量參數（adapter）；全參數微調更新整個模型 |
| 強化學習（GRPO） | 模型自己寫程式，依通過多少 assert 給分，再提高高分寫法的機率 |
| Greedy | 每一步選機率最高的 token，每題只有一個答案 |
| 候選 | 模型替一題寫的一份程式 |
| 執行投票 | 執行所有候選，輸出完全相同的分成一組，票數最多的組勝出 |
| pass@1 | 單一取樣答案的平均正確率 |
| 覆蓋 | 至少有一份候選正確的題數，也就是投票的上限 |
| 版本 31 | 較早的系統，public 0.9150：用 LoRA 微調過的 Qwen2.5-Coder-1.5B、使用 ICL 的 7B，不確定的題目再加上會推理的 Qwen3-8B，最後投票 |

評分用的題目（test 沒有答案，所以都來自 train 與 dev）：

| 評分的題目 | 內容 |
|---|---|
| dev 31 題 | 競賽提供的 `dev.jsonl`。1 題約 3.2 個百分點，所以 1–2 題的差距視為雜訊 |
| 51 題 | dev 31 題，加上從 train 切出、不參與訓練的 20 題（保留題） |
| 131 題 | dev 31 題，加上 train 中沒有當作固定範例的 100 題。只用來評估我沒有訓練過的模型 |
| 驗證集（128 題） | 由 Qwen3-8B 把 train 與 dev 的 134 題敘述改寫成 test 的寫法（較完整、較精確），答案不變。其中 128 題可以用 JSON 完全比對評分 |

""")
t.sub("| 項目 | 直接比較（(3)） | 其他微調設定（(4)、(5)） |", "| 項目 | 直接比較（(4)） | 其他微調設定（(5)、(6)） |")
t.sub("投票看的是一群候選合起來的品質，和最終系統比較接近。", "投票看的是一群候選合起來的品質，和最終系統比較接近。(7) 與 (8) 用到較大的模型，題組寫在各自的表中。")
t.sub("- **LoRA**：加在 q、v 兩個投影層，", "- **LoRA**（Hu et al., 2022）：加在 q、v 兩個投影層，")
t.sub("- **Prompt tuning**：20 個 virtual token，", "- **Prompt tuning**（Lester et al., 2021）：20 個 virtual token，")
t.sub("- **Prefix tuning**：20 個 token，", "- **Prefix tuning**（Li & Liang, 2021）：20 個 token，")
t.sub("- 對 1.5B 來說，檢索的範例越多反而越差；7B 則相反（見 (7)）。隨機 3 例只試了一組範例，", "- 對 1.5B 來說，檢索的範例越多反而越差；較大的模型在 3 個範例時最好（見 (8)）。隨機 3 例只試了一組範例，")
t.sub("下表是用 80 題訓練、在 51 題未訓練題上投票的結果。±3 題以內視為雜訊。", "下表是用 80 題訓練、在 51 題未訓練題上投票的結果。沒有註明模型的都是 Qwen2.5-Coder-1.5B。±3 題以內視為雜訊。")
t.sub("| 15 種 PEFT 方法（下一張表） |", "| 15 種只訓練少量參數的方法（PEFT，下一張表） |")
t.sub("15 種 PEFT 方法（同樣的 80 題參考解、3 個 epoch）：",
      "15 種 PEFT 方法用同樣的 80 題參考解，訓練 3 個 epoch，有效 batch size 8。Learning rate 是 LoRA 系列 1e-4、LoHa 與 LoKr 3e-4、VeRA 與 IA3 3e-3、BitFit 1e-3。「A → B」表示先訓練 A，合併之後再訓練 B：")
t.sub("我也為版本 31 使用的 1.5B 做了兩次超參數網格，", "我也為版本 31 使用的 1.5B（LoRA）做了兩次超參數網格，")
t.sub("- 改用獎勵多樣性的方法（unlikeliness）時，保留題的覆蓋升到 15，代價是 dev 的 pass@1 只到 52.7%；改用 pass@k 當目標時覆蓋維持 12，pass@1 是 48.4%。投票都在雜訊範圍內。",
      "- 改用獎勵少見解法的方法（He et al., 2025）時，保留題的覆蓋升到 15，代價是 dev 的 pass@1 只到 52.7%；改用 pass@k 當目標（Chen et al., 2025）時覆蓋維持 12，pass@1 是 48.4%。投票都在雜訊範圍內。")
t.sub("我建立了一份 test 風格的驗證集：把 train 與 dev 的 134 題敘述改寫成 test 的寫法（第 4 題 (9)）。1.5B 依 5 折重新訓練，所以每題都由沒看過它的模型作答。其中 128 題可以用 JSON 完全比對評分。",
      "這裡用驗證集的 128 題，敘述的寫法和 test 相近。1.5B 依 5 折重新訓練，所以每題都由沒看過它的模型作答。")
t.sub("| 只有 Qwen3-8B（推理） | 110 |", "| 只有 Qwen3-8B（推理，沒有範例） | 110 |")
t.sub("| 只有 Qwen3.5-9B（推理） | 112 |", "| 只有 Qwen3.5-9B（推理，沒有範例） | 112 |")
t.sub("| 7B + Qwen3-8B | 113 |\n| 再加微調的 1.5B | 114 |\n| 再加 Qwen3.5-9B（步驟 5 的投票） | 115 |\n| 步驟 7–12：比較兩個結果，並加入來源不同的證據（**最終系統**） | **119** |\n| 步驟 5 的投票拿掉 7B | 110 |\n| 步驟 5 的投票拿掉 Qwen3-8B | 113 |",
      "| 7B + Qwen3-8B | 113 |\n| 7B + Qwen3-8B + 微調的 1.5B | 114 |\n| 7B + Qwen3-8B + Qwen3.5-9B（最終系統的投票） | 115 |\n| 最終系統的投票，拿掉 7B | 110 |\n| 最終系統的投票，拿掉 Qwen3-8B | 113 |\n| 投票之後再比較不同的結果，並加入來源不同的證據（**最終系統**） | **119** |")
t.sub("但這裡同時差了模型大小，不能只歸因於方法。公平的比較是 (3) 的表。", "但這裡同時差了模型大小，不能只歸因於方法。公平的比較是 (4) 的表。")
t.sub("同左，另有 Yi-Coder-1.5B 與 OpenCoder-1.5B |", "同左，另有 Yi-Coder-1.5B 與 OpenCoder-1.5B（Huang et al., 2024） |")
t.sub("| 0／1／3／5 個範例（Seed-Coder-8B + 7B，123 題） |", "| 0／1／3／5 個範例（Seed-Coder-8B（ByteDance Seed, 2025）+ 7B 投票；131 題中沒有當過任何一組範例的 123 題） |")
t.sub("| 檢索範例 3 個或 5 個（版本 31 的流程，51 題） | 最終都是 42 |", "| 檢索範例 3 個或 5 個（版本 31 的完整流程，51 題） | 都答對 42 題 |")
t.sub("| 五種「先規劃再寫程式」的 prompt（131 題） |", "| 五種「先規劃再寫程式」的 prompt（131 題；Jiang et al., 2024；Li et al., 2023；Yeo et al., 2025；Pan & Zhang, 2025；Mu et al., 2024） |")
t.sub("| 接續程式碼時，每個樣本換一組不同的 8 個範例（步驟 8） | 分離度 +0.010（練習題）與 −0.003（有標籤的題目），等於沒有變 |",
      "| 7B 接續 Python 檔案時（說明見下），每份程式換一組不同的 8 個範例 | 分辨對錯的能力 +0.010（練習題）與 −0.003（train／dev 的題目），等於沒有變 |")
t.sub("- 步驟 8 的接續程式碼單看正確率比對話格式低，但它犯的錯不同，所以不拿來投票，只當作另一種證據。這是 ICL 在最終系統中的第二個用途：8 題已解題目告訴模型「這份資料的作者怎麼寫」。",
      """- **ICL 在最終系統中的第二個用途：接續 Python 檔案。** 7B 不用對話格式，而是接續一份普通的 Python 檔案：前面是 8 題相似的已解題目，最後是新題目的註解，每題 40 份。8 題已解題目告訴模型「這份資料的作者怎麼寫」。單看正確率，它比對話格式低，但它犯的錯不同，所以不拿來投票，只當作一種證據：兩個結果不同時，看接續的程式比較常寫出哪一個。
- 表中最後一列的「分辨對錯的能力」是分離度（AUC）：任選一個正確的結果和一個錯誤的結果，這種證據給正確的那個較高分的機率，0.5 等於亂猜。「練習題」是由 Qwen3.5-9B 把寫得精確的 test 敘述縮短成簡短的句子，用系統對原本敘述的答案當作答案。""")
t.sub("**什麼時候微調有效？** 資料夠多的時候。VerlTool AceCoder-GRPO-1.5B 用同一個 1.5B 底模，以約 87,000 題做強化學習，131 題的投票從 74 升到 92。",
      "**什麼時候微調有效？** 資料夠多的時候。公開模型 VerlTool AceCoder-GRPO-1.5B 用同一個 1.5B 底模，以 AceCode-87K 資料集（Zeng et al., 2025）中的數萬題做強化學習，131 題的投票從 74 升到 92。")
t.s += refs(10, "austin hui yang qwen35 seed yi opencoder lora prompt prefix grpo passk unlikely acecoder plan scot cgo mot clarify")
# checked against the log on 12-26: the GRPO table adds up to 32, 32, 29 and 30 of 51 (not 30-32), and its starting point was a low sample
t.sub("| 強化學習（GRPO，以 assert 通過率為獎勵） | 30–32 | 25 |", "| 強化學習（GRPO，以 assert 通過率為獎勵；epoch 2–8） | 29–32 | 25 |")
t.sub("- 這是所有微調中進步最大的（投票 +5～+7 題），沒有訓練過的題目 pass@1 也大約加倍。", "- 這是所有微調中進步最大的：沒有訓練過的題目，pass@1 是原來的 1.8–2 倍，投票多 4–7 題（51 題）。不過這次起點的投票（25 題）偏低，同一個模型在別次取樣是 29 題，所以投票的進步要保守看待；pass@1 是多份答案的平均，比較可靠。")
t.sub("| 投票（51 題） | 27.0 | 28.5 | 27.5 | 27.0 | 27.0 | 28.5 | 28.5 | 26.5 | 25.0 |\n", "| 投票（51 題） | 27.0 | 28.5 | 27.5 | 27.0 | 27.0 | 28.5 | 28.5 | 26.5 | 25.0 |\n\n上一張表的 LoRA 也是 r＝16，那次是 30 題，這裡是 27.0 題。設定相同，差別只是取樣的雜訊。\n")
t.before("| LoRA rank | 1 | 2 | 4 |", "只改變 LoRA 的 rank（訓練所有 linear 層，其他設定相同；兩組取樣的平均，未訓練是 29.0）：\n\n")
t.save("s2.md")

# ================================================================ question 3
t = Text("q3.md")
t.sub("以下 (2) 到 (5) 每次只改變一個設定；(6) 是對完整系統的影響；(7) 說明原因。", "內容依序是：背景與名詞 (2)；每次只改變一個設定的比較 (3)–(6)；完整系統的取樣設定 (7)；分析 (8)；參考文獻 (9)。")
t.sub("- 其他解碼方法（min-p、top-nσ、對比解碼、往前看幾步的解碼、多個模型逐字融合）都沒有讓投票變好。\n- 所以最終系統用中等溫度取樣加投票，不用 beam search。",
      "- 其他解碼方法（min-p、top-nσ、對比解碼、往前看幾步的解碼、多個模型逐字融合等）都沒有讓投票變好。\n- 所以最終系統用中等溫度取樣加投票，不用 beam search：Qwen2.5-Coder-7B 的 T＝0.8，Qwen3-8B 與 Qwen3.5-9B 的 T＝0.6。Public 是 0.9650。")
t.shift(2)
t.before("**(3) Beam search**", f"""**(2) 背景與名詞**

**作業。** {TASK}所以解碼方法的影響要看兩件事：單一答案準不準，以及一群答案合起來能不能選出正確的結果。

**最終系統**用三個只做推論的模型：Qwen2.5-Coder-7B-Instruct（以下稱 7B；Hui et al., 2024）、Qwen3-8B（Yang et al., 2025）與 Qwen3.5-9B（Qwen Team, 2026）。後兩個先寫一段推理再回答，稱為推理模型。所有程式在沙箱中執行，輸出相同的分成一組，票數最多的組勝出（7B 每份 1 票，推理模型每份 10 票）。程式的結果不同時，再用下表後三列的回答比較不同的結果，決定要不要換掉投票的答案。

| 用途 | 模型 | 每題的量 | T | top-p | top-k |
|---|---|---|---:|---:|---:|
| 看 3 題相似的已解題目，寫程式 | 7B | 40 份（兩個 seed 各 20） | 0.8 | 0.95 | – |
| 先推理（最多 6,144 個 token）再寫程式 | Qwen3-8B、Qwen3.5-9B | 各 4 份 | 0.6 | 0.95 | 20 |
| 接續一份普通的 Python 檔案，看資料集作者的習慣 | 7B | 每種開頭 40 份 | 0.8 | 0.95 | – |
| 比較目前的答案和另一個結果 | Qwen3.5-9B | 兩種順序各 2 份 | 0.7 | 0.8 | 20 |
| 接近的題目，推理之後再比較一次 | Qwen3.5-9B | 兩種順序各 2 份 | 0.6 | 0.95 | 20 |

這個答案用到的名詞：

| 名詞 | 意思 |
|---|---|
| Greedy | 每一步選機率最高的 token，每題只有一個答案 |
| Beam search（beam n） | 同時保留 n 條機率最高的寫法，最後取整體機率最高的一條，或把 n 條都拿來投票 |
| Temperature（T） | 取樣的隨機程度。T 越高，越常選到機率較低的 token |
| Top-p、top-k | 只從累積機率達到 p 的 token，或機率最高的 k 個 token 中取樣 |
| Zero-shot | prompt 中沒有已解的範例 |
| pass@1 | 單一取樣答案的平均正確率 |
| 投票 | 執行一題的所有答案，輸出相同的分成一組，票數最多的組勝出（Shi et al., 2022） |
| 至少一個正確（覆蓋） | 樣本中至少有一個正確答案的題目，也就是投票的上限 |

評分用的題目：

| 評分的題目 | 內容 |
|---|---|
| dev 31 題 | 競賽提供的 `dev.jsonl`。1 題約 3.2 個百分點，所以 1–2 題的差距視為雜訊 |
| 51 題 | dev 31 題，加上 train 中的 20 題 |
| 131 題 | dev 31 題，加上 train 中沒有當作固定範例的 100 題。只用來評估我沒有訓練過的模型 |
| test 600 題 | 沒有標準答案。「依敘述」的題數，是我（使用 Claude 協助）逐題閱讀敘述後判斷的估計。約 200 題計入 public，1 題等於 0.005 |

""")
t.sub("先用 Qwen2.5-Coder-1.5B 測試（zero-shot，dev 31 題）：", "先用 Qwen2.5-Coder-1.5B-Instruct 測試（zero-shot，dev 31 題）：")
t.sub("31 題太少，所以在 131 題上對七個模型重做：", "31 題太少，所以在 131 題上對七個模型重做（prompt 中有 3 個固定的範例）：")
t.sub("| OpenCoder-1.5B | 71 |", "| OpenCoder-1.5B（Huang et al., 2024） | 71 |"); t.sub("| Seed-Coder-8B | 100 |", "| Seed-Coder-8B（ByteDance Seed, 2025） | 100 |")
t.sub("- 每個模型的單一答案都變好。\n", "- 每個模型的單一答案都變好。VerlTool-GRPO-1.5B 是公開的模型，用大量題目對 Qwen2.5-Coder-1.5B 做過強化學習（AceCoder，Zeng et al., 2025）；「監督式微調的 1.5B」也是別人公開的版本。\n")
t.sub("- 用 beam 8 的第一名取代 greedy，當作投票的第一個候選，只多 0.6–1.1 題（131 題）；讓 8 個 beam 都投票則變差。", "- 用兩個較大的模型（Seed-Coder-8B + 7B）投票時，以 beam 8 的第一名取代 greedy，只多 0.6–1.1 題（131 題）；讓 8 個 beam 都投票則變差。")
t.sub("我也讓這兩個模型一起投票，做了 5×5 的溫度網格（0.4–1.6，3 個 seed）。最好的是 1.0／1.0（108.3 題），Seed-Coder 的 T 達到 1.3 以上時明顯變差（98.7–105.3 題）。",
      "我也讓這兩個模型一起投票，做了 5×5 的溫度網格（0.4–1.6，3 個 seed；這裡的投票另外加上模型預測輸出的加分，所以不能和其他表直接比較）。最好的是 1.0／1.0（108.3 題），Seed-Coder 的 T 達到 1.3 以上時明顯變差（98.7–105.3 題）。")
t.sub("除了最後一列，都用 131 題評估。通過的條件（通常是至少多 2 題）在看到結果之前寫好。",
      "除了最後兩列，都用 131 題評估，題數是和原本的取樣相比的變化。「test 寫法」是同樣的題目，由模型把敘述改寫成 test 的寫法。通過的條件（通常是至少多 2 題）在看到結果之前寫好。")
t.sub("| Min-p 0.1（去掉機率低於最高者一成的 token） |", "| Min-p 0.1（去掉機率低於最高者一成的 token；Nguyen et al., 2025） |")
t.sub("| Top-nσ（依 logit 的標準差截斷） | 沒有進步 | 否 |", "| Top-nσ（依 logit 的標準差截斷；Tang et al., 2024） | 兩個 seed −0.5 到 +1.5 題，沒有穩定的進步 | 否 |")
t.sub("| 對比解碼：減去 0.5B 小模型的 logit | −1.5／−1.0 題 | 否 |", "| 對比解碼：7B 的分數減去 0.5B 小模型的分數（Li et al., 2023） | −1.5 題（test 寫法 −1.0 題） | 否 |")
# the old row described this test wrongly (log: E136, the contrast is the same model without system prompt and examples)
t.sub("| 自我對比：減去沒有敘述時的 logit | −0.5 到 −1.5 題 | 否 |", "| 自我對比：不確定時，減去同一個模型沒有看到範例時的分數（USCD，Wang et al., 2024） | −0.5 到 −1.0 題（test 寫法 0 到 +1.5 題），時間約 1.7 倍 | 否 |")
t.sub("| 不確定時往前看幾步再決定（AdaDec） |", "| 不確定時往前看幾步再決定（簡化的 AdaDec，He et al., 2025） |")
t.sub("| 在 prompt 中重複一次題目 | 十個 seed 平均 +1.4 題，沒有達到 +2 題 | 否 |",
      "| 7B 的 prompt 中把題目重複一次（Leviathan et al., 2025） | 十個 seed 平均 +1.4 題，沒有達到 +2 題。這種 prompt 加上另一個模型的新格式（+1.3 題）上傳過一次，public 從 0.8950 降到 0.8700 | 否 |\n"
      "| 放大「有敘述」和「沒有敘述」時的差別，讓 7B 更看重敘述（Tian & Zhang, 2025；59 題程式結果不一致的 train／dev 題，test 寫法） | 正確程式的比例 59.0% → 55.4%，放大越多越低 | 否 |")
t.sub("| Qwen3-8B 的推理用 T＝1.0（85 題有標籤、程式結果不一致的簡短敘述） |", "| Qwen3-8B 的推理用 T＝1.0（85 題程式結果不一致的 train／dev 題，原始敘述） |")
t.sub("所以限制在於「選」，不在於「寫」。這也是步驟 7–12 的出發點。", "所以限制在於「選」，不在於「寫」。因此最終系統沒有增加樣本，而是在投票之後再比較不同的結果。")
t.sub("最終系統的 7B 用 T=0.8，落在上面較好的範圍內。Qwen3-8B 與 Qwen3.5-9B 用 T=0.6、top-p 0.95、top-k 20。下表在較早版本的流程上測量。test 沒有標準答案，所以「依敘述」的估計是逐題閱讀敘述後判斷的。",
      "最終系統的 7B 用 T=0.8，落在上面較好的範圍內。Qwen3-8B 與 Qwen3.5-9B 用 T=0.6、top-p 0.95、top-k 20，推理最多 6,144 個 token（推理上限），達到時停止推理，直接寫答案。下表的前五列在較早版本的流程上測量：")
t.sub("| 兩題最難的題目改用 24,576 個 token（Qwen3.5-9B，各 8 份） | 正確的樣本是 0/8 與 2/8，仍不是多數 |\n", "")
t.sub("| 達到推理上限的樣本票數減半 | 約 −2 題，雖然這些樣本在 dev 上較差（8/17，完整樣本 56/75） |",
      "| 達到推理上限的樣本票數減半 | 約 −2 題，雖然這些樣本在 dev 上較差（8/17，完整樣本 56/75） |\n"
      "| 同一題中，達到上限和沒有達到上限的程式比較（Qwen3.5-9B，297 題 test） | 和系統答案相同的比例是 0.916 與 0.921，幾乎一樣。達到上限是題目難的徵兆，不是答錯的原因 |")
t.sub("**步驟 8 的接續程式碼**的取樣設定也單獨測試過。這裡在意的不是正確率，而是「兩個結果的比例差」能不能分辨對錯，所以比較分離度。現在的設定是 T＝0.8、8 個範例：",
      "**接續 Python 檔案的取樣設定**也單獨測試過。這個用途不是投票：7B 接續一份普通的 Python 檔案，前面是 8 題已解題目，最後是新題目的註解；兩個結果不同時，看接續的程式比較常寫出哪一個。所以在意的不是正確率，而是兩個結果的比例差能不能分辨對錯，也就是分離度（AUC）：任選一個正確的結果和一個錯誤的結果，正確的那個分數較高的機率，0.5 等於亂猜。現在的設定是 T＝0.8、8 個範例，下面各列是和它相比的變化：")
t.sub("| 設定 | 練習題（143 題） | 有標籤的簡短敘述 |", "| 設定 | 練習題（143 題） | train／dev 題（原始敘述） |")
t.sub("從 0.4 到 1.2，練習題是 0.473 → 0.349，有標籤的題目是 0.549 → 0.416。", "從 0.4 到 1.2，練習題是 0.473 → 0.349，train／dev 的題目是 0.549 → 0.416。")
t.sub("練習題是把 test 的精確敘述縮短成簡短的句子，再以系統對精確敘述的答案當作答案（第 4 題 (5)）。",
      "練習題是由 Qwen3.5-9B 把寫得精確的 test 敘述縮短成簡短的句子，再以系統對原本敘述的答案當作答案。這些句子只用來檢查，提交的流程仍然用原本的敘述。兩組都只用程式結果不一致的題目；train／dev 的一組不含設計系統時看過的題目。")
t.sub("**溫度太高時，正確答案不再是多數**，投票開始下降。", "**溫度太高時，正確答案不再是多數**，投票開始下降。中等的溫度也符合 Du et al.（2025）的結果：在 MBPP 上每題取 128 份，Qwen2.5-Coder-7B-Instruct 最好的溫度是 0.7–1.1（看的是至少一份正確的比例），最終系統的 0.8 在這個範圍內。")
t.sub("換 seed、升高溫度或加長推理，錯的都是同樣的題目：", "換 seed、升高溫度或加長推理，錯的多半還是同樣的題目：")
t.sub("要改變的是它看到的東西，例如兩個具體的結果（步驟 9）或中性的名稱（步驟 8c），而不是取樣參數。", "要改變的是它看到的東西，例如給它兩個具體的結果來比較，或把函式換成中性的名稱，而不是取樣參數。")
t.s += refs(9, "hui yang qwen35 seed yi opencoder acecoder mbr turn minp topn cd uscd anchor adadec repeat")
t.save("s3.md")

# ================================================================ question 4
t = Text("q4.md")
t.sub("本題的內容：分數如何進步 (2)；怎麼處理讀錯的題目 (3)、(4)；每個版本的修改與檢查，以及第二個檔案 (5)；最後改變了哪些答案 (6)；一致規則與搜尋 prompt (7)；各部分的影響 (8)；離線評估的限制 (9)；錯誤分析 (10)、(11)；沒有成功的方法 (12)；心得與限制 (13)；參考文獻 (14)；完整的 prompt 與規則（附錄 A、B）。",
      "內容依序是：系統與名詞 (2)；分數如何進步 (3)；怎麼處理讀錯的題目 (4)、(5)；每個版本的修改與檢查，以及第二個檔案 (6)；最後改變了哪些答案 (7)；一致規則與搜尋 prompt (8)；各部分的影響 (9)；離線評估的限制 (10)；錯誤分析 (11)、(12)；沒有成功的方法 (13)；心得與限制 (14)；參考文獻 (15)。")
t.sub("有效的是讓模型**比較兩個具體的結果**，再把來源不同的證據相加（步驟 7–12）。", "有效的是讓模型**比較兩個具體的結果**，再把來源不同的證據相加（(2) 的步驟 7–12）。")
table = t.cut("| 資料 | 內容 | 有沒有標準答案 |\n", "**匿名判讀的結果。**").rstrip("\n")
t.sub("評估用的資料如下。門檻（勝算 3：1）與每次修改通過的條件，都在看到結果之前寫好。\n\n", "評估用的題目見 (2)。門檻（勝算 3：1）與每次修改通過的條件，都在看到結果之前寫好。\n\n")
a = "| 有標籤的 128 題，兩種寫法 | train 與 dev：原始的簡短敘述，以及改寫成 test 寫法的敘述 | 有，這是主要的依據 |"; assert table.count(a) == 1
table = table.replace("| 資料 | 內容 | 有沒有標準答案 |\n|---|---|---|\n", "| 評估用的題目 | 內容 | 有沒有標準答案 |\n|---|---|---|\n| dev 31 題 | 競賽提供的 `dev.jsonl`。1 題約 3.2 個百分點，所以 1–2 題的差距視為雜訊 | 有 |\n| 51 題、131 題 | dev 31 題，加上 train 中的 20 題或 100 題。用來比較模型與投票的方法 | 有 |\n")
table = table.replace(a, "| 有標籤的 128 題，兩種寫法 | train 與 dev 的 134 題中，可以用 JSON 完全比對評分的題目。敘述有兩種：原始的簡短敘述，以及由 Qwen3-8B 改寫成 test 寫法的敘述（答案不變；也稱為驗證集）。37 條讀題規則的例子有一部分來自其中 24 題，所以有些結果另外扣掉它們 | 有，這是主要的依據 |")
# the old text said 11; counted again from the reading list: 10 of the 14 tasks are in it, and all 14 are in the list of 24
t.sub("而且其中 11 題也在上面選擇方法的清單裡，所以這不是獨立的測試。", "而且這 14 題都在 (4) 的 24 題裡，其中 10 題也在判讀的 170 題裡，所以這不是獨立的測試。")
t.sub("（評估用的題目見 (5)）", "（評估用的題目見 (2)）"); t.sub("(3) 的 24 題中，約有 9 題是這一類", "(4) 的 24 題中，約有 9 題是這一類"); t.sub("為這類題目試過的一般方法列在 (12) 的第二張表。", "為這類題目試過的一般方法列在 (13) 的第二張表。")
t.sub("我試過的一般性方法（(3) 的表）", "我試過的一般性方法（(4) 的表）"); t.sub("卻有 16 題換錯（(12) 的第二張表）", "卻有 16 題換錯（(13) 的第二張表）"); t.sub("三個模型各自多對 8–13 題（見 (10)）", "三個模型各自多對 8–13 題（見 (11)）")
t.shift(2)
t.before("**(3) 分數如何進步**", f"""**(2) 系統與名詞**

**作業。** {TASK}題目來自 MBPP（Austin et al., 2021）。`train.jsonl` 有 103 題、`dev.jsonl` 有 31 題，都附參考程式與 assert；`test.jsonl` 有 600 題，沒有答案。

**最終系統**用三個只做推論的模型：Qwen2.5-Coder-7B-Instruct（以下稱 7B；Hui et al., 2024）、Qwen3-8B（Yang et al., 2025）與 Qwen3.5-9B（Qwen Team, 2026）。後兩個先寫一段推理再回答，稱為推理模型。所有程式都在沙箱中執行。步驟 1–6 用投票得到一個答案，步驟 7–12 決定要不要換掉它，步驟 13 寫出第二個檔案：

| 步驟 | 做什麼 |
|---|---|
| 1 | 7B 看 3 題相似的已解題目與呼叫的輸入，寫 40 份程式 |
| 2、3 | Qwen3-8B 推理之後寫 4 份程式，再看程式實際回傳的值，自我修正（Chen et al., 2024） |
| 4 | Qwen3.5-9B 推理之後寫 4 份程式，只在答案由數字或 True／False 組成時投票 |
| 5、6 | 執行投票：輸出相同的程式分成一組，票數最多的組勝出（7B 每份 1 票，推理模型每份 10 票）。Qwen3-8B 再檢查勝出的程式 |
| 7 | 用 7B 的機率分辨敘述是簡短的還是精確的 |
| 8 | 7B 接續一份普通的 Python 檔案，前面是 8 題已解題目，每題 40 份；簡短的敘述再接續五種固定的開頭（練習題的程式檔或網頁）。用來看作者的習慣，也找出其他可能的結果 |
| 8b、8c | 精確的敘述：請模型手算幾個呼叫，或把函式換成中性的名稱再寫程式，找出還沒有出現的結果 |
| 9 | Qwen3.5-9B 從 37 條讀題規則中選出最多 2 條，再逐個片語比較目前的答案和另一個結果 |
| 9b | 一步接一步的題目：Qwen3.5-9B 寫 8 份「每一步都試一遍」的程式，至少 7 份結果相同時採用 |
| 10 | 精確的敘述：Qwen3.5-9B 看過程式之後，計算原來的敘述有多可能出現 |
| 11 | 接近的題目由 Qwen3.5-9B 推理之後再比較一次，一定要選一個 |
| 12 | 把證據換成勝算相加，另一個結果的勝算至少 3：1 時才換掉答案，寫出主要的檔案 `submission.csv` |
| 13 | 用兩條較寬鬆的一般規則再改變 2 題，寫出第二個檔案 `submission_second.csv` |

**名詞：**

- **候選**：模型替一題寫的一份程式。**有爭議的題目**：程式得到不同結果的題目。
- **對手**：同一題中，和目前的答案不同的另一個結果。**裁判**：比較兩個結果的 Qwen3.5-9B。
- **證據**：支持或反對一個對手的訊號，在 −1（目前的答案對）到 +1（對手對）之間。共有四種：**比較**（步驟 9）、**接續**（步驟 8 的程式中，兩個結果的比例差）、**反推**（步驟 10）與**推理**（步驟 11）。比較、反推與推理來自同一個模型，錯誤會一起發生，所以相加時各乘 0.54。
- **簡短的敘述**：和 train／dev 一樣，例如 “Write a function to find the gcd of the given array elements.”，很多事沒有寫（test 有 256 題）。**精確的敘述**：主辦單位改寫成一句完整的說明，連結果的樣子都寫出來（test 有 344 題）。
- **分離度**（AUC）：任選一個正確的對手和一個錯誤的對手，證據給正確的那個較高分的機率。0.5 等於亂猜，1 是完全分開。
- **版本**：開發時每個系統的編號。版本 87 是步驟 1–6 的答案；版本 101 是步驟 1–12 的答案，也就是主要的檔案。
- **依敘述判讀**：test 沒有標準答案，所以我（使用 Claude 協助）只看敘述、函式名稱與輸入，判斷哪個結果較符合。這是估計，不是實際分數。

{table}

""")
t.sub("| 1 | Coder-7B，3 個範例，執行投票 | 0.8300 |", "| 1 | 7B，3 個範例，執行投票 | 0.8300 |")
t.sub("| 21 | 第二個模型改成 Seed-Coder-8B | 0.8950 |", "| 21 | 第二個模型改成 Seed-Coder-8B（ByteDance Seed, 2025） | 0.8950 |")
t.sub("| 31 | 1.5B LoRA + 7B 檢索範例 + 對不確定的題目用 Qwen3-8B 推理 | 0.9150 |", "| 31 | 用 LoRA（Hu et al., 2022）微調過的 Qwen2.5-Coder-1.5B、7B 改用檢索的相似範例，不確定的題目再加上會推理的 Qwen3-8B | 0.9150 |")
t.sub("| 2 | prompt tuning 過的 Qwen2.5-Coder-1.5B | 0.8300 |", "| 2 | prompt tuning（Lester et al., 2021）過的 Qwen2.5-Coder-1.5B | 0.8300 |")
t.sub("有些題目幾乎所有候選都錯，原因是同一個用詞被讀錯。這時多取樣、多投票都沒有用。", "有些題目幾乎所有候選都錯，原因是同一個用詞被讀錯（Richter & Papadakis, 2026 也發現，模型的程式可以全部一致卻是錯的）。這時多取樣、多投票都沒有用。")
t.sub("| 請模型先把敘述改寫清楚，再解題 |", "| 請模型先把敘述改寫清楚，再解題（相關的做法見 Mu et al., 2024） |")
t.sub("重新解題時，模型會重複同樣的誤解。給它兩個具體的結果，它就必須說出兩者差在哪裡，再回到敘述中找決定這一點的片語。",
      "重新解題時，模型會重複同樣的誤解。給它兩個具體的結果，它就必須說出兩者差在哪裡，再回到敘述中找決定這一點的片語。兩兩比較候選的做法也見於 Yuviler & Drachsler-Cohen（2025）與 Zhou et al.（2026）；用敘述的機率反推程式的想法來自 Zhang et al.（2022）、Allamanis et al.（2024）與 Cao et al.（2025）。")
t.sub("**版本 97：步驟證明。** 和版本 95 相比，test 改變 2 題。", "**版本 97：步驟證明。** 說的是一步接一步動作（交換、移動、從兩端取走）的題目，比較時先對每個呼叫寫出達到兩個結果的步驟，走得通的步驟就是證明。先寫出狀態與操作的想法來自 Wray et al.（2024）。和版本 95 相比，test 改變 2 題。")
t.sub("**版本 98：每一步都試一遍的程式（步驟 9b）。** 和版本 97 相比，", "**版本 98：每一步都試一遍的程式（步驟 9b）。** 模型先寫一個輔助函式，列出走一步能到的所有狀態，再走訪所有能到的狀態，不用公式（想法來自 Katz et al., 2024）。和版本 97 相比，")
t.sub("- **接續程式取六種開頭的平均。** 簡短敘述的對手需要 7B 接續程式的支持。原本只有一種開頭（8 題已解題目的檔案），偶爾會偏向一個奇怪的結果。",
      "- **接續程式取六種開頭的平均。** 簡短敘述的對手需要 7B 接續程式的支持。原本只有一種開頭（8 題已解題目的檔案），偶爾會偏向一個奇怪的結果。新的五種開頭是練習題的程式檔與網頁，其中一種先寫解釋再寫解答（Sun et al., 2023）。")
t.sub("改對了就賺到，改錯了還有主要的檔案。\n", "改對了就賺到，改錯了還有主要的檔案。它從版本 101 的答案出發，再用兩條較寬鬆的規則；規則對所有符合條件的題目都相同。\n")
t.sub("- **規則一（簡短的敘述，附例子的推理）。** 在練習題（188 題）", "- **規則一（簡短的敘述，附例子的推理）。** 作者的習慣不在句子裡，但是同一個資料集的其他題目看得到。模型先把精確的 test 敘述縮短成簡短的句子，做成「簡短的句子 -> 精確的敘述」的例子；接近的簡短敘述附上 12 題最相似的例子，由 Qwen3.5-9B 推理之後再比較一次。這條規則不要求「比較」也支持對手，但是勝算要至少 6：1。在練習題（188 題）")
t.sub("- **規則二（精確的敘述，集合的順序）。** 事先寫好的條件：", "- **規則二（精確的敘述，集合的順序）。** 評分時 set 會依元素的文字排序，所以「回傳 set」和「回傳依出現順序的 list」答案不同。精確的敘述要求不重複的項目、卻沒有寫順序時，裁判看到的規則文字改成「這是 set」，再用同樣的證據與 3：1 的門檻重新比較。事先寫好的條件：")
t.sub("| 讓 Qwen3-8B 寫暴力解當作對照（參考 ALGO） |", "| 讓 Qwen3-8B 寫暴力解當作對照（ALGO，Zhang et al., 2023） |")
t.sub("| 在 test 上做無標籤的強化學習（多數決當獎勵） |", "| 在 test 上做無標籤的強化學習（GRPO，Shao et al., 2024；多數決當獎勵） |")
t.cut("**(15) 參考文獻**", "- Austin et al. (2021)."); t.s = t.s[:t.s.index("- Austin et al. (2021).")].rstrip("\n")
t.s += refs(15, "austin hui yang qwen35 seed lora prompt grpo debug algo tos wray recite clarify reviewer round rsa expair deep collapse ising xu afrin ma ladha")
# last reading on 12-26: the 108 in this paragraph was measured before version 89 was finished, the table above it later (109)
t.sub("只把證據相加時（當時接續程式只有一種開頭），", "只把證據相加時（版本 89 定案之前的測量，當時接續程式只有一種開頭；上表是後來重算的，同樣的做法是 109 題），")
t.sub("| 平均多 −0.002（看結果）與 +0.014（看程式），需要 0.020 |", "| 分離度平均變化 −0.002（看結果）與 +0.014（看程式），需要 +0.020 |")
# 12-26: the link to the GitHub repository, asked for by the user, with what was really tested (outputs-47/v101nb2/repro)
REPO = "[github.com/clotpoledollophead/nthu-nlp-hw4-codegen](https://github.com/clotpoledollophead/nthu-nlp-hw4-codegen)"
t.sub("心得與限制 (14)；參考文獻 (15)。", "心得與限制 (14)；GitHub 與重現 (15)；參考文獻 (16)。")
t.after("- 離線分數常常無法預測 public 分數，這是整份作業最難的地方。\n", f"- 這份 notebook 內含三個模型的回答，不需要 GPU，直接執行約 13 分鐘就能重現兩個提交的檔案。做法在 (15)；完整的程式碼與回答在 GitHub：{REPO}。\n")
t.sub("**(15) 參考文獻**", f"""**(15) GitHub 與重現**

程式碼、三個模型的完整回答，以及重現的測試都在 GitHub：{REPO}

| 檔案 | 內容 |
|---|---|
| `NLP_HW4_NTHU_115065538.ipynb` | 本 notebook，內含重現需要的模型回答 |
| `REPRODUCE.md` | 重現的指令、設定，以及應該看到的數字 |
| `outputs-47/v101nb2/saved_answers.tar.xz` | 三個模型在每個步驟的完整回答（5.8 MB；解開後 44 個檔案，約 65 MB） |
| `outputs-47/submission-v101.csv` | 主要的檔案 |
| `outputs-47/e420/second101_order.csv` | 第二個檔案 |
| `outputs-47/v101nb2/repro/` | 下面兩個測試的腳本 |

**方法一：直接執行這份 notebook，約 13 分鐘，不需要 GPU。** 第二個程式格 `SAVED_ANSWERS` 內含三個模型對每個 prompt 的回答（壓縮後寫成文字，約 3 MB）。每份回答只留下 notebook 會讀的部分：程式、機率或最後的選擇。不啟動任何模型，其他部分（產生 prompt、在沙箱中執行程式、投票、證據的計算）都照常執行，會得到完全相同的兩個檔案。只需要 notebook 和競賽的資料：

```text
pip install torch nbconvert ipykernel
export HW4_DATA_DIR=競賽資料的資料夾 HW4_OUTPUT_DIR=$PWD/out
jupyter nbconvert --to notebook --execute NLP_HW4_NTHU_115065538.ipynb --output executed.ipynb
```

**方法二：從頭產生，約 13 小時，兩張 24 GB 的 GPU。** 把第一個程式格的 `USE_SAVED_ANSWERS` 改成 `False`，notebook 會自己下載模型並重新取樣。取樣有隨機性，所以會有少數答案不同，分數應該接近，但不會完全相同。

| 測試 | 結果 |
|---|---|
| 照方法一執行（套件是先裝好的，沒有重新安裝）：只有 notebook 和競賽的資料，只用 CPU，模型的資料夾是空的，也不能下載 | 沒有用到任何模型，兩個檔案和提交的檔案逐位元組相同 |
| 照方法二執行，並刪掉內含的回答；每次用 vLLM 執行模型時，改由替身程式重播存下的回答；不經過 vLLM 的步驟 1 與步驟 7，檔案事先放好 | 41 個步驟、16,421 個 prompt 都由 notebook 自己的程式產生，沒有錯誤，兩個檔案也相同 |

這兩個測試檢查的是程式，不是取樣的變化。開發時，真的模型是一個步驟、一個版本分開執行的，沒有把整個 notebook 用真的模型從頭跑過一次，所以沒有量過重新取樣會改變多少題。

**(16) 參考文獻**""")
t.save("s4.md")

# ================================================================ question 5
t = Text("q5.md")
t.sub("本作業使用 Claude（Anthropic 的 Claude Code）協助以下工作：", "提交的系統只用三個在本機執行的模型：Qwen2.5-Coder-7B-Instruct、Qwen3-8B 與 Qwen3.5-9B。它們寫程式，程式在沙箱中執行，再由投票與比較選出答案。Claude 不是系統的一部分。\n\n我使用 Claude（Anthropic 的 Claude Code）協助以下工作：")
t.sub("- **37 條讀題規則與步驟 7–13 的 prompt**：由 Claude 協助撰寫。規則來自 train／dev 的題目、一般慣例與敘述中常見的說法，不含任何 test 的答案。",
      "- **給模型看的文字**：系統的 prompt（寫程式、自我修正、比較兩個結果等），以及比較結果時附上的 37 條一般讀題規則（例如「範圍包含兩端」），都由 Claude 協助撰寫。規則來自 train／dev 的題目、一般慣例與敘述中常見的說法，不含任何 test 的答案。")
t.sub("- **比較方法**：Claude 依敘述判讀了 170 題有爭議的 test 題，以及每個版本改掉的答案，用來比較整個方法的好壞，決定簡短敘述的做法，並比較候選的第二個檔案（第 4 題 (4)、(5)）。這些判讀不是標準答案，也沒有放進程式。",
      "- **比較方法**：test 沒有標準答案。所以 Claude 依敘述判讀了 170 題有爭議的 test 題（程式得到不同結果的題目），以及每個版本改掉的答案。這些判讀用來比較整個方法的好壞，決定敘述簡短的題目要所有證據都一致才換掉答案，並比較候選的第二個最終提交。它們不是標準答案，也沒有放進程式。")
t.sub("它們幫助我決定要研究哪些錯誤。第 3、4 題中「依敘述」判斷對錯的題數，也是這樣得到的估計。", "它們幫助我決定要研究哪些錯誤。報告中所有「依敘述」判斷對錯的題數，都是由 Claude 協助閱讀得到的估計，不是實際分數。")
t.sub("Claude 沒有參與提交系統的推論：所有 test 答案都由上述三個本機模型的程式執行產生。", "Claude 沒有參與提交系統的推論：所有 test 答案都由上面三個本機模型寫的程式執行產生。")
t.save("s5.md")
