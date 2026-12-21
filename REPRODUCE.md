# HW4

| 步驟 | 模型                           | 設定                                                                                                | 每題候選 |
| ---- | ------------------------------ | --------------------------------------------------------------------------------------------------- | -------- |
| 1    | Qwen2.5-Coder-1.5B-Instruct    | LoRA（q/v，r=8，α=16）、lr 5e-5、batch 2、5 epochs，只用 train 訓練；0-shot                         | 10       |
| 2    | Qwen2.5-Coder-7B-Instruct      | 只推論；Jaccard 檢索 3-shot（dev 題從 train 挑，test 題從 train + dev 挑）+ 列出呼叫參數；seed 2026、2027 | 20 × 2   |
| 3    | —                              | 步驟 1 的 10 個與 seed 2026 的 20 個候選中，最大一組不到 9 成的題，交給步驟 4                       | —        |
| 4    | Qwen3-8B（revision `b968826`） | 只推論；thinking 模式，推理最多 6144 tokens，答案最多 1024 tokens；T=0.6、top_p 0.95、top_k 20；FP8 | 4        |
| 5    | Qwen3-8B（同上）               | 自我修正：把步驟 4 每個候選在題目呼叫參數上的執行結果給它看，再修正一次；設定同步驟 4，不用預期答案 | 4        |
| 6    | —                              | 投票（見下方）                                                                                      | —        |
| 7    | Qwen3-8B（同上）               | 檢查：把步驟 6 投票選出的答案在題目呼叫參數上的執行結果給它看，獨立 4 次；至少 3 次改成同一組新輸出才換掉；所有題目都做 | 4        |

- 步驟 1、2 的取樣設定都是 T=0.8、top_p 0.95、最多 512 個新 token。
- **投票（步驟 6）：** 每個候選在沙箱裡用 test 的輸入執行，輸出相同的分成一組。1.5B 與 7B 的候選每個 1 票，Qwen3 自我修正後的每個 10 票，票數最多的組勝出。每個輸入都回傳 `None` 的組不列入，除非每一組都是這樣。

## Prompt

題目格式：7B 與 Qwen3 在題目原文後列出呼叫參數，最多 5 個，每行超過 300 字元截斷並加 ` ...`；test 用題目的 `inputs`，dev 從 assert 只取參數。1.5B 不列呼叫參數。

~~~
{prompt 原文，含 "Implement this Python function:\ndef f(...):"}

It will be called like this (results not shown):
f(1, 2)
f([3, 4], 5)
~~~

**1.5B（步驟 1）**：system + 題目原文（不列呼叫參數），和訓練時相同。

~~~
system: Return only concise Python source. Define the requested function with its exact name. Include any required standard-library imports. Follow all rules and edge cases. Do not include a docstring, test or explanation.
user:   {題目原文}
~~~

**7B（步驟 2）**：system 同上，3 個範例以多輪對話放在題目前面。

~~~
system:    （同上）
user:      {範例 1 的題目 + 呼叫參數}
assistant: ```python
           {範例 1 的參考程式}
           ```
...（共 3 組）
user:      {本題 + 呼叫參數}
~~~

**範例從哪裡挑：**
- dev 題只從 train 103 題挑，所以 dev 的準確率沒有用到 dev 自己的答案。
- test 題從 train + dev 134 題挑，所以 **dev 的參考程式會出現在 test 的 prompt 裡**：600 題中有 415 題至少有 1 個範例來自 dev。
- 不會挑到題目本身（比對 `task_id`）。
- 相似度：把 `prompt` 欄位（含函式簽名那段）轉成小寫，用正規式 `[a-z]+` 取出單字集合，算 Jaccard（交集大小 ÷ 聯集大小）。
- 取最高的 3 個。同分時保留範例池原本的順序：train 依檔案順序在前，dev 在後。
- 在對話裡也依相似度由高到低排列，最像的範例最先出現。

**Qwen3-8B（步驟 4）**：沒有 system，chat template 用 `enable_thinking=True`。

~~~
user: {本題 + 呼叫參數}

Write the complete Python function `{entry}`. Follow every detail of the description exactly (return value and type, ordering, bounds, edge cases). Give the final code in one ```python block with the imports it needs and no tests or examples.
~~~

推理到上限還沒結束時，接上這段再寫答案：

~~~
\n\nConsidering the limited time, I have to give the solution based on the thinking directly now.\n</think>\n\n
~~~

**自我修正（步驟 5）與檢查（步驟 7）**：在步驟 4 的對話後面接兩輪。步驟 7 的程式是投票選出的答案，同一個 prompt 跑 4 次。

~~~
user:      {步驟 4 的 user 訊息}
assistant: ```python
           {要修正或檢查的程式}
           ```
user:      Below are the values that your function returned when it was run on the calls above. They come from your code, not from the task: they are not expected answers and may be wrong.
           {執行結果}

           First, ignoring these values, your code and the function name, work out from the task description alone what each call should return: the value, its type and format. Then compare that with the value your function returned. If any of them differs from what the description asks for, find the cause and fix the function. If all of them match, keep the function as it is. Give the final code in one ```python block with the imports it needs and no tests or examples.
~~~

執行結果每個呼叫一行，用的是 prompt 裡列出的那些呼叫（最多 5 個）；repr 與錯誤訊息超過 300 字元截斷：

~~~
f(1, 2) -> 3
f([3, 4], 5) raises TypeError: ...
f(10**9) gives no result within the time and memory limits
~~~

修正後的回答沒有可用的程式時，保留原本的程式。

## SFT（步驟 1）

- Qwen2.5-Coder-1.5B-Instruct 以 bf16 載入。LoRA：`q_proj`、`v_proj`，r=8，α=16，dropout 0，bias none。
- 訓練樣本：上面 1.5B 的 prompt（`add_generation_prompt=True`）接參考程式（去掉結尾空白）與 eos，loss 只算參考程式與 eos。
- 只用 train 103 題。batch 2，用 seed 2026 打亂，右側 padding。
- AdamW：lr 5e-5，其他用 PyTorch 預設，weight decay 0.01。沒有 warmup 與 scheduler，梯度裁到 1.0，訓練 5 個 epoch。
- 每個 epoch 結束後在 dev 每題取 10 個樣本投票，用 assert 判斷準確率。保留準確率最高的 epoch，同分時取較早的。dev 不參與 SFT 訓練，只用來挑 epoch；但 dev 的參考程式會當作 test 題的 7B 範例（見 Prompt）。
- 把該 epoch 的 LoRA 合併回模型，再取樣 dev 與 test 的候選。

## 生成

- **1.5B、7B（transformers）：**
  - 以 bf16 載入，左側 padding。
  - 只用這裡的取樣設定：`GenerationConfig` 只放 pad 與 eos。
  - `do_sample`，T=0.8、top_p 0.95，最多 512 個新 token。
  - 每次 `generate` 只放 1 題，一次產生該題全部的候選（1.5B 10 個，7B 20 個）。
  - 每個模型載入前設 `random.seed`、`torch.manual_seed`：1.5B 和 7B 第一次用 2026，7B 第二次用 2027。
- **Qwen3-8B（vLLM）：**
  - `LLM(dtype="bfloat16", quantization="fp8", gpu_memory_utilization=0.92, enable_prefix_caching=True, seed=2026)`。
  - `max_model_len` = 6144 + 1024 + 2048；步驟 5、7 改為 + 4096。
  - 分兩段生成，每次 64 題：
    1. 推理：步驟 4 每題 n=4，步驟 5、7 每個 prompt n=1。最多 6144 token，遇到 `</think>` 停止。
    2. 每個樣本接上推理內容；如果推理被截斷，再接上面那句話；最後接 `\n</think>\n\n`，寫答案（n=1，最多 1024 token）。
  - 兩段都用 T=0.6、top_p 0.95、top_k 20。
- **取出程式（`clean_code`）：**
  - 在 ```` ``` ```` 區塊中（可標 `python` 或 `py`），取第一個定義了該函式名稱的區塊。
  - 沒有這種區塊時，取第一個區塊；回答裡完全沒有區塊時，用整段回答。
  - 那個區塊裡沒有 `def` 時，在前面補上題目的函式簽名，再把內容縮排放進函式裡。

## 執行與投票

- **沙箱：** wasi-python，每個候選在一個行程裡依序跑完該題所有輸入。限制合計 2 秒、fuel 1e8、記憶體 256MB、輸出 512KB；候選程式的 stdout、stderr 都不收。每個輸入是參數 tuple 的字串，用 `ast.literal_eval` 解開後以 `f(*args)` 呼叫。
- **回傳值正規化：**
  - list、tuple 都變成 list。
  - set、frozenset 變成 list，依每個元素的 JSON 排序。
  - dict 只正規化值。
  - 最後整份結果用 JSON 編碼（`ensure_ascii=True`、`allow_nan=False`）。
- **失敗：** 任何一個輸入出錯，整個候選就算失敗，不參與投票。出錯包括：
  - 例外、超時、超過記憶體或輸出上限。
  - 無法轉成 JSON，例如 NaN、tuple 當 dict 的 key。
  - 回傳的個數和輸入數不同。
- **分組：** 所有輸入的輸出一模一樣才同組，比對的是整份輸出的 JSON（`sort_keys=True`）。
- **低占比（步驟 3）：** 1.5B 的 10 個加上 7B seed 2026 的 20 個，最大一組的候選數除以 30，失敗的候選也算在分母。小於 0.9 的題交給 Qwen3。
- **投票（步驟 6）：**
  - 候選依序放入：7B seed 2026 的 20 個、7B seed 2027 的 20 個、1.5B 的 10 個，每個 1 票；Qwen3 自我修正後的 4 個，每個 10 票。
  - 每組的分數是票數總和。同分時，先出現的組勝出。勝出的組取第一個放入的候選當答案。
  - 所有輸入都回傳 `None` 的組不列入，除非每一組都是這樣。
- **檢查（步驟 7）的換掉規則：**
  - 4 次檢查各得到一份程式，以下情況不算：執行失敗、輸出和原答案相同、所有輸入都回傳 `None`。
  - 剩下的依輸出分組，最大一組至少 3 個時，換成那組的第一個程式。
- **dev 的對錯：** 在沙箱裡執行 `test_imports` 與 `test_list` 的 assert，全部通過才算對。投票時只用 assert 裡的呼叫參數，不看預期值。
- **寫出 submission：** 依 `sample_submission.csv` 的題目順序，每題一列 `task_id, outputs`，`outputs` 是 JSON 編碼的輸出 list。沒有任何候選執行成功的題寫 `[]`。

## 驗收

- `submission.csv`：
  - 表頭是 `task_id,outputs`，共 600 列資料，順序和 `sample_submission.csv` 相同。
  - 每列的 `outputs` 是 JSON list，長度等於該題 `inputs` 的個數；沒有輸出的題是 `[]`。
- 對照數字（我們這次的結果；重新取樣會有小差異）：
  - 交給 Qwen3 的題：dev 20/31，test 384/600。
  - 自我修正改了 dev 4/80、test 54/1536 個候選。
  - 檢查換掉 test 5 題：MBPP/138、684、906、218、452。
  - dev 準確率：1.5B 22/31、7B 26/31、7B + 1.5B 26/31、最終 25/31。
  - 不含步驟 5、7 的版本換過一次 Qwen3 的樣本，public 分別是 0.930 和 0.925，可以當作波動範圍的參考。
