# Report

Your Kaggle username: 

Your public leaderboard score: 0.8950

Your private leaderboard score:

1. (10%) Please describe the details of your implementation for the code generation system. (Please list all the models you use)

Language Model List: 

**最終提交系統（本 notebook 的程式碼）只使用以下 2 個模型，兩個都只做推論、不計算梯度：**

| 模型 | 參數量 | 在系統中的角色 | 規則 |
|---|---:|---|---|
| ByteDance-Seed/Seed-Coder-8B-Instruct | 8,250,462,208（名稱 8B） | 主要生成模型。每題產生 1 個 greedy 答案與 8 個取樣答案，平手時優先 | 只推論，< 10B |
| Qwen/Qwen2.5-Coder-7B-Instruct | 7,615,616,512（名稱 7B） | 第二個生成模型。每題產生 1 個 greedy 答案與 8 個取樣答案 | 只推論，< 10B |

**報告實驗**（`report_experiments/` 中的 7 個 notebook，第 2、3 題的基本比較）使用第 3 個模型：

| 模型 | 參數量 | 用途 | 規則 |
|---|---:|---|---|
| Qwen/Qwen2.5-Coder-1.5B-Instruct | 1.54B | zero-shot、few-shot、LoRA、prompt tuning、prefix tuning、beam search、temperature | 有梯度，< 2B |

最終提交的程式碼加上報告實驗，共 3 個模型（≤ 3）。few-shot 範例的檢索只用字詞比對（Jaccard、BM25），沒有使用 embedding 模型。

**只在離線比較實驗中使用的模型**：這些模型不在最終提交的程式碼中。它們在獨立的腳本或版本 notebook 中評估，用來挑選模型與驗證方法。每個被評估的組合同時最多使用 3 個模型。需要梯度的模型名稱都 ≤ 2B，其餘只做推論，名稱 ≤ 10B。

- 只推論：Qwen3.5-9B、DeepSeek-Coder-6.7B-Instruct、Granite-8B-Code-Instruct-4K、Granite-4.1-8B、GLM-4-9B-0414、Yi-Coder-9B-Chat、OpenCoder-8B-Instruct、Qwen3-8B、NextCoder-7B、AceCoder-Qwen2.5-Coder-7B-Ins-Rule、DPO-Coder-7B、Qwen2.5-Coder-7B（MBPP 微調版）、CodeQwen1.5-7B-Chat、Gemma-4-E4B-it、Ministral-3-8B-Instruct、Seed-Coder-8B-Reasoning、Nemotron 3.5 Bolt E4B、TwIL-8B、Nimbus-9B、Stable-DiffCoder-8B-Instruct
- 名稱 ≤ 2B（有訓練或只推論）：CodeT5+ 220M、SmolLM2-1.7B、Maincoder-1B、Yi-Coder-1.5B-Chat、OpenCoder-1.5B-Instruct、DeepSeek-Coder-1.3B-Instruct、Qwen3-1.7B、Qwen3.5-2B、Qwen3.5-0.8B、VerlTool AceCoder-GRPO-1.5B、qwen-1.5b-coder-sft-v1、DeepCoder-1.5B-Preview、Granite-4.0-1B

Answer:

**重點摘要**

- 最終系統是 version 21（本 notebook）。它使用兩個只做推論的程式碼模型：Seed-Coder-8B-Instruct 與 Qwen2.5-Coder-7B-Instruct。每個模型對每題產生 1 個 greedy 答案與 8 個取樣答案（T=1.0）。18 個候選都在沙箱中執行，最後選出「最多候選給出相同輸出」的答案（執行投票）。
- Public LB **0.8950**，dev 25/31。只用 7B 的第一版是 0.8300。
- 我一共做了 28 個 notebook 版本，以及近 90 個離線實驗。下面的版本表列出每一版改了什麼、分數多少。第 2–4 題說明各類實驗的細節。

**本題用到的名詞**

- **dev**：競賽提供、附 assert 的 31 題。1 題約等於 3.2 個百分點。
- **131 題 benchmark**：dev 31 題，加上 `train.jsonl` 中沒有被當作 few-shot 範例的 100 題。只做推論的方法不會看到這些題目的答案，所以可以用它們評分。這個集合比 dev 大 4 倍，比較穩定。
- **greedy**：每一步都選機率最高的 token，結果固定。**取樣**：依 temperature T 隨機選 token，每次結果不同。
- **候選**：一題產生的每一份程式。**執行投票**：執行所有候選，輸出相同的候選分成一群，最大的一群勝出。

**系統流程**

1. **Prompt**：兩個模型使用相同內容，各自套用自己的 chat template。system prompt 要求模型「只輸出精簡的 Python 原始碼、使用題目指定的函式名稱、加上需要的標準函式庫 import、遵守所有規則與邊界情況、不要寫 docstring／測試／解釋」。接著放入 3 個從 `train.jsonl` 隨機選出的已解題目（seed 2026，固定為 MBPP/623、MBPP/728、MBPP/757），以 user／assistant 對話呈現，答案包在 ```python 區塊中。最後是題目原文（含函式簽名）。範例來自競賽提供的資料，不是外部資料。
2. **模型**：兩個模型都只做推論。權重設為 `requires_grad_(False)`，生成都在 `torch.inference_mode()` 下執行。notebook 會檢查每個模型的參數量，達到 10B 就停止。兩個模型無法同時放進兩張 T4，所以依序執行：7B 產生所有 dev 與 test 答案後卸載，再換 Seed-Coder。T4 不支援 bf16，所以用 fp16。我確認過 Seed-Coder 用 fp16 時 dev greedy 仍是 25/31，與 bf16 相同。
3. **產生候選**：每個模型每題 1 個 greedy 答案與 8 個取樣答案，最多 512 個新 token。取樣用 T=1.0，關閉 top-p 與 top-k（第 3 題）。每題共 18 個候選。為了不超過 Kaggle 的 12 小時限制，超過 10.5 小時後只產生 greedy 答案，超過 11.3 小時就停止生成，確保一定會寫出提交檔。
4. **擷取程式碼**：先刪除可能出現的 `<think>…</think>` 區塊，再優先取 ```python 區塊中定義目標函式（`def <entry_point>(`）的片段。如果模型只輸出函式本體，就補上題目給的函式簽名。
5. **沙箱執行**：每個候選在 wasi-python（WebAssembly 中的 CPython）沙箱裡，對該題所有 test inputs 執行。限制為 2 秒、1 億 fuel、256 MB 記憶體、512 KB 輸出。回傳值依競賽規則正規化：tuple 轉 list，set 依 JSON 排序，dict 保留。相同的程式碼只執行一次。
6. **執行投票**：把每個候選在所有輸入上的輸出正規化後分群（浮點數取 10 位有效數字，3 與 3.0 視為相同），票數最多的一群勝出。候選順序是 Seed-Coder greedy、7B greedy、Seed-Coder 取樣、7B 取樣；平手時排在前面的候選優先。這個順序由 dev 上 greedy 準確率決定，Seed-Coder 較高。當機、逾時或回傳數量不對的候選不投票；全部失敗時輸出 `[]`。
7. **Dev 評估**：dev 題目有 assert，全部通過才算對。投票時只用從 assert 解析出的呼叫參數，不用期望值，與 test 的情況一致。

**最終系統的結果**（`submission-21.csv` 是在本機兩張 RTX 3090 上以 bf16 執行同一份 notebook 產生的，共 1.39 小時：7B 32 分鐘、Seed-Coder 50 分鐘）

| Dev 設定 | 準確率 |
|---|---|
| 7B greedy | 67.7%（21/31） |
| 7B 投票（greedy + 8 個取樣） | 74.2%（23/31） |
| Seed-Coder greedy | 80.6%（25/31） |
| Seed-Coder 投票（greedy + 8 個取樣） | 80.6%（25/31） |
| **兩個模型合併投票（18 個候選）** | **80.6%（25/31）** |

- Test 中所有候選都執行失敗的題目有 2/600 題。投票改變第一個 greedy 答案的題目有 70/600 題。與 version 3 的提交檔不同的有 57/600 題。
- 在 131 題 benchmark 上，用 300 次不同的隨機取樣估計，version 21 的期望分數為 **102.8/131**（標準差 1.6），所有候選合起來的覆蓋上限是 121/131。

**為什麼是這個設計**

- 用 3 個隨機範例的 few-shot，而不是微調：在約 100 題的訓練資料下，沒有任何微調方法比 few-shot 好（第 2 題）。7B／8B 模型也超過可訓練的 2B 上限。
- 用 T=1.0 取樣加執行投票：投票能把取樣的多樣性轉成準確率（第 3 題）。
- 用 Seed-Coder-8B + Coder-7B：在 131 題 benchmark 上比較 20 多個模型後選出（第 4 題）。換掉 version 3 的 Qwen3.5-9B 是整個作業中最大的一次進步（LB 0.8500 → 0.8950）。

**版本演進（全部 28 版）**

「—」表示只在本機評估，沒有 public 分數可以比較。「51 題」是 dev 31 題加 20 題保留題（從 `train.jsonl` 切出、不參與訓練的題目）。

| 版本 | 相對基準的改動 | Dev 投票 /31 | 其他本機評估 | Public LB | 結果 |
|---|---|---:|---|---:|---|
| 1 | Coder-7B、3 個 few-shot 範例、1 greedy + 8 取樣（T=1.0）、執行投票 | 23 | – | 0.8300 | 第一個基準 |
| 2 | v1 + prompt tuning 過的 Coder-1.5B（1 greedy + 4 取樣） | 24 | 相對 v1 改了 29 題 test | 0.8300 | 沒有提升 |
| 3 | v1 + Qwen3.5-9B（1 greedy + 8 取樣，T=0.7、top-p 0.8、top-k 20） | 24 | 相對 v1 改了 60 題 test | 0.8500 | 採用，直到 v21 |
| 4 | v3，9B 改用 T=1.0、關閉 top-p／top-k | 23 | 改了 27 題 | 0.8500 | 持平 |
| 5 | v3，prompt 加入最多 5 個呼叫範例（不含期望值） | 24 | 執行失敗 6.7% → 3.9% | 0.8450 | 略降 |
| 6 | v3 的低共識題目改用 v5 的答案（兩模型都支持才換） | 24 | 改了 11 題 | — | 未採用 |
| 7 | v3 + 微調過的 CodeT5+ 220M 修補候選程式 | 24 | 保留題 15/20 → 15/20 | — | 沒有效果 |
| 8 | 第二個模型改成 DeepSeek-Coder-6.7B | 23 | 改了 81 題 | 0.8000 | 變差 |
| 9 | 第二個模型改成 Granite-8B-Code | 24 | 改了 73 題 | 0.8100 | 變差 |
| 10 | 只用 Granite 生成，CodeT5+ 檢查器重排候選 | 19 → 21 | 保留題 10 → 8 | — | 不一致 |
| 11 | v3 低共識題目加取樣（7B + DeepSeek）並檢查型別／排序 | 24 | 改了 15 題 | 0.8300 | 變差 |
| 12 | 強調函式簽名與回傳規格的 system prompt（7B） | 23 → 21 | 保留題 15 → 16 | — | 未採用 |
| 13 | v3 + GLM-4-9B 當第三個投票模型 | 24 | 保留題 15 → 14 | — | 未採用 |
| 14 | SmolLM2-1.7B（LoRA）當檢查器重排候選 | 24 → 19 | 保留題 15 → 8 | — | 變差 |
| 15 | 用模型生成的測試排除候選（+ DeepSeek） | 24 | 保留題 15 → 16 | — | 沒有效果 |
| 16 | 小模型（Maincoder-1B、Coder-1.5B）LoRA | 最佳 22 | 51 題最佳 33（v3 為 39） | — | 太弱 |
| 17 | 凍結的 Maincoder-1B 修補候選 | 24 | 沒有改動任何答案 | — | 沒有效果 |
| 18 | 7B 換成 TwIL-8B、Nimbus-9B 或 Stable-DiffCoder-8B | 21–22 | 都低於 v3 | — | 變差 |
| 19 | BM25 檢索 3 或 6 個範例取代固定範例 | 23–24 | 51 題 38（固定範例 39） | — | 沒有效果 |
| 20 | 合併 v3／v4／v5 的候選（每題 45 個） | 23 | 改了 31 題 | — | 未採用 |
| **21** | **第二個模型改成 Seed-Coder-8B（本 notebook）** | **25** | 131 題 98 → 108 | **0.8950** | **最終提交** |
| 22 | v21，Seed-Coder 改用 T=0.7、top-p 0.95 | 25 | 131 題 107 | 0.8700 | 變差 |
| 23 | v21 + 輸出預測加分（第 4 題） | 26 | 131 題 111 | 0.8800 | 變差 |
| 24 | v21 + Seed-Coder 權重 1.5 + 輸出預測加分 + 執行錯誤修正 | 26 | 131 題期望值 102.8 → 105.8 | 0.8850 | 變差（高於 v23） |
| 25a | v21 + 執行錯誤修正（不用輸出預測、不加權） | 25 | 只改 v21 一定錯的 2 題 | 0.8950 | 最終提交之一 |
| 25b | 25a + Seed-Coder 權重 1.5 | — | 與 25a 差 5 題；131 題期望值 +0.93 | 0.8950 | 最終提交之一 |
| 26 | v21 + test 風格的 few-shot 範例敘述 + 執行錯誤修正（兩個模型重新生成） | 25 | test 風格 131 題 109.7 → 112.5（非成對） | 0.8650 | 變差 |
| 27 | v21 + Coder-7B 改用 self-planning prompt + 執行錯誤修正（只重新生成 7B） | 26/31 | 131 題成對 +1.58（300 次中 212 次較好、50 次較差）；test 風格 131 題 −0.17 | （未提交） | 不採用 |
| 28 | v21 + Coder-7B 改用「先寫呼叫範例」prompt + 執行錯誤修正（只重新生成 7B） | 25/31 | 131 題成對 +4.07（300 次中 293 次較好、3 次較差）；test 風格 131 題 +1.22 | 0.8650 | 變差 |

v21–v23 的 131 題數字是當時的單次估計。之後發現 7B 有 80 題的候選只有 2 個取樣（應為 8 個）。補齊後重新估計，期望值為 v21 102.8、v23 105.1、v24 105.8。

**Version 24（已提交，public 0.8850，低於 v21）**：保留 version 21 的所有候選，只改兩件事。

1. **選擇規則**：Seed-Coder 的每一票算 1.5 票。另外加上「輸出預測」分數：兩個模型只看題目敘述和呼叫，直接猜回傳值；某一群輸出與這些猜測越一致，就加越多分。
2. **執行錯誤修正**：如果某題的 18 個候選全都無法執行，就把錯誤訊息回饋給模型重寫。這只會改到原本一定錯的題目。

在 131 題上，期望分數從 102.8 升到 105.8（300 次抽樣中 283 次較好、3 次較差）。完整執行 notebook（本機 0.96 小時，重用 v21 的候選）的 dev 為 26/31（v21 為 25/31），test 沒有空輸出，有 34/600 題與 version 21 不同。Public 為 0.8850：比 v23（0.8800）多 1 題，但比 v21（0.8950）少 2 題，所以最終提交仍是 v21。細節見第 4 題。

**最終選擇的提交（25a、25b）**：v23、v24 顯示輸出預測加分在 public 上是負的，所以我把它拿掉，只保留另外兩個改動，用 v21 已存的 test 候選離線重新投票（`outputs-v25/offline25.py`，不重新生成）：

- **25a = v21 + 執行錯誤修正**：只改 2 題（MBPP/252、363）。這 2 題在 v21 一定錯，所以 25a 不可能比 v21 差。Public 0.8950，與 v21 相同，表示這 2 題不在 public 部分（或修正後仍不對）；如果在 private 部分，最多 +2 題。
- **25b = 25a + Seed-Coder 每票 1.5**：與 25a 差 5 題（MBPP/39、110、125、311、776）。Public 也是 0.8950。

兩者的 public 都與 v21 相同，但沒有下行風險（25a）或在 131 題上有正的期望值（25b），所以選為最終提交。本 notebook 的程式碼仍是 v21；25a／25b 只改最後的投票步驟。

**Version 26（public 0.8650，變差）**：把三個 few-shot 範例的敘述換成 test 風格（見第 4 題 (7)），兩個模型重新生成 600 題。與 25a 有 34 題答案不同，public 少約 6 題。

**Version 27（self-planning，見第 2 題 B 與第 4 題 (10)）**：Seed-Coder 維持 v21 的 prompt；Coder-7B 先寫幾個編號的計畫步驟再寫程式（self-planning，Jiang et al., 2024）。在 131 題上，7B 單獨投票從 94.0 升到 102.0，但 Seed-Coder 用同樣的 prompt 會從 102.3 降到 98.0，所以只有 7B 換 prompt。兩個模型合併投票（成對比較 300 次）101.0 → 102.6。完整執行：dev 26/31，600 題都有答案（2 題修正後可執行），與 v21 的提交差 37 題、與 25a 差 35 題。v28 的結果出來後，我在 test 風格的 131 題上重測，self-planning 為 −0.17（300 次中 103 次較好、136 次較差），所以沒有提交。

**Version 28（先寫呼叫範例，public 0.8650，變差）**：與 v27 相同，但 Coder-7B 改成先寫 2–3 行 `Example: f(...) == ...`（模型自己推出的期望結果）再寫程式（test-driven，參考 Mu et al., 2024）。這是所有 prompt 中離線最好的：131 題成對 +4.07（300 次中 293 次較好），再生成 2 組新的取樣仍 +4.12。完整執行：dev 25/31，600 題都有答案，與 v21 差 32 題、與 25a 差 30 題。但 public 從 0.8950 降到 0.8650，與 v26 一樣少約 6 題。事後在 test 風格的 131 題上成對重測，增益從 +4.4 縮小到 +1.22（202／31），self-planning 則變成負的。原始 MBPP 敘述的 131 題明顯高估了 prompt 改動的效果；test 風格的評估集比較接近 public，但仍偏樂觀（見第 4 題 (10)）。

**規則與資源**

- 最終系統 2 個模型，都只推論；加上報告實驗的 1.5B 共 3 個。
- 不使用外部訓練資料：few-shot 範例來自 `train.jsonl`，執行時只用競賽提供的 test inputs。
- 本機為兩張 RTX 3090；Kaggle 為兩張 T4（fp16）。

2. (10%) Have you compared other methods like In-context learning? Can its performance be better than supervised fine-tuning? Please present your analysis. 

Answer:

**重點摘要**

- 有，分兩層比較。
  - **基本比較**：同一個 Qwen2.5-Coder-1.5B，比較 zero-shot、few-shot（in-context learning，ICL）、LoRA、prompt tuning 與 prefix tuning，在 dev 31 題上評估。
  - **延伸實驗**：在 51 題沒有參與訓練的題目上，比較約 40 種微調設定，包括 SFT、自產正確解微調（RFT）、強化學習（GRPO）、15 種 PEFT、全參數微調與不同 LoRA rank。另外也比較了大模型上的多種 ICL prompt。
- **結論：在本作業的資料量（約 80–103 題訓練題）下，ICL 比監督式微調好，至少一樣好。** 3 個隨機範例在 dev 上比 zero-shot 多 3 題；沒有任何一種微調在投票分數上穩定超過未訓練的模型。
- 微調只在資料量很大時有效。公開的 VerlTool AceCoder-GRPO-1.5B 用同一個 1.5B 底模、約 87K 題做強化學習，在 131 題上比底模多 18 題。
- 因此最終系統用 3 個隨機範例的 ICL，不做微調。

**本題用到的名詞**

- **dev**：附 assert 的 31 題。1 題約 3.2 個百分點，1–2 題的差距視為雜訊。
- **80 題訓練題／20 題保留題**：`train.jsonl` 共 103 題，扣掉 3 個 few-shot 範例，分成 80 題訓練與 20 題保留。保留題不參與訓練。
- **51 題未訓練題**：dev 31 題 + 20 題保留題，用來公平比較微調前後。同一個模型只換一組隨機樣本，51 題上的投票就可能差 2–3 題，所以 ±3 題以內視為雜訊。
- **131 題 benchmark**：dev 31 題 + 100 題非範例的訓練題。只能評估沒有用這些題目訓練的模型。
- **投票**：每題 1 個 greedy + 8 個取樣（T=1.0），執行後選最多候選支持的輸出。**pass@1**：單一取樣答案的平均正確率。**覆蓋**：至少有一個候選正確的題數，也就是投票的上限。

**A. 基本比較（Qwen2.5-Coder-1.5B，dev 31 題，greedy）**

微調設定：在 `train.jsonl` 的 103 題上訓練。輸入為 chat prompt，目標為「```python 區塊包住的參考解答 + 結束 token」，loss 只算答案部分。有效 batch size 8，3 個 epoch（共 39 個 optimizer step），AdamW，learning rate 為 LoRA 2e-4、prompt／prefix tuning 3e-3，前 10% 線性 warmup。每個 epoch 後評估 dev。

| 方法 | 可訓練參數 | Dev 準確率 |
|---|---|---|
| Zero-shot greedy（基準） | 0 | 51.6%（16/31） |
| Few-shot，隨機 3 例 | 0 | **61.3%（19/31）** |
| Few-shot，檢索最相似 1 / 3 / 5 例 | 0 | 58.1% / 54.8% / 48.4% |
| LoRA（q/v proj，r=8，α=16），epoch 1 / 2 / 3 | 1.09M（0.07%） | 48.4% / 45.2% / 48.4% |
| Prompt tuning（20 個 virtual token），epoch 1 / 2 / 3 | 30.7K | 51.6% / 45.2% / 38.7% |
| Prefix tuning（20 個 token，以真實文字初始化），epoch 1 / 2 / 3 | 287K | 48.4% / 45.2% / 45.2% |
| Prefix tuning，PEFT 預設隨機初始化（未訓練） | 287K | 0.0% |

- 最好的 ICL（61.3%）比最好的微調（prompt tuning epoch 1，51.6%）高約 10 個百分點，也就是 3 題。三種微調都沒有超過未訓練的模型。
- 訓練 loss 持續下降（LoRA 0.62 → 0.48），dev 準確率卻沒有上升，prompt tuning 一路掉到 38.7%，是過擬合。
- LoRA 的最佳 epoch 是 epoch 0（未訓練），所以它產生的 test 提交與 zero-shot 完全相同。
- Prefix tuning 用 PEFT 預設的隨機初始化時，每一層的 attention 都被加入隨機 key／value，輸出完全是亂碼（0%）。我參考 Li & Liang (2021)，改用 system prompt 前 20 個 token 在各層的 key／value 當初始值，未訓練時就有 48.4%。

**B. ICL 的設計：範例數、範例怎麼選、prompt 內容**

| 實驗 | 模型與評估集 | 比較 | 結果 |
|---|---|---|---|
| 範例數與檢索 | 1.5B，dev，greedy | 0 例、隨機 3 例、Jaccard 檢索 1／3／5 例 | 51.6%、**61.3%**、58.1／54.8／48.4% |
| 範例數（大模型） | Seed-Coder-8B + 7B，123 題投票 | 0／1／3／5 例、另兩組隨機 3 例 | **3 例（原設定）103**；1 例 101、5 例 98、0 例 96、其他 3 例 99 |
| 檢索範例（v19） | 7B + Qwen3.5-9B，51 題投票 | 固定 3 例 vs BM25 檢索 3／6 例 | 固定 **39**；檢索 38／38（覆蓋 42 → 45） |
| system prompt 用語 | Seed-Coder-8B + 7B，123 題投票 | 6 種手寫 system prompt（強調邊界、照範例風格、字面解讀等） | 原 prompt **103**；其他 98–102 |
| 回傳規格 prompt（v12） | 7B，dev 與保留題 | 強調函式簽名、回傳結構的 system prompt | dev 23 → 21，保留題 15 → 16 |
| 加入呼叫範例（v5） | 7B + 9B，dev 與 LB | prompt 中加入 test 的呼叫方式（不含期望值） | 執行失敗 6.7% → 3.9%；dev 24 → 24；LB 0.8500 → 0.8450 |
| 先推理再寫程式 | Seed + 7B，88 題候選有分歧 | 零樣本 CoT，最後一個 code block 為答案 | 14 題無正確候選只修好 1 題；加入投票最好 108（持平） |
| Structured CoT（Li et al., 2025） | Seed + 7B，131 題，成對 300 次 | 先寫 Input／Output 與 sequence／branch／loop 步驟（3 個手寫範例） | 7B 單獨 94.0 → 97.5、Seed 102.3 → 95.0；加入低共識題投票 −0.79；只讓 7B 用 −0.41 |
| Self-planning（Jiang et al., 2024） | 同上 | 先寫幾個編號的計畫步驟 | 7B 單獨 94.0 → **102.0**、Seed 102.3 → 98.0；加入低共識題投票 +0.08；**只讓 7B 用 +1.58**（→ v27） |
| CGO（Yeo et al., 2025） | 同上 | 先列出函式要達成的目標（條列） | 7B 單獨 94.0 → 98.0、Seed 102.3 → 98.5；加入低共識題投票 −0.04；只讓 7B 用 +2.40 |
| 先寫呼叫範例（test-driven，參考 Mu et al., 2024） | 同上 | 先寫 2–3 行 `Example: f(...) == ...`（模型自己推出的期望結果，不看任何 test） | 7B 單獨 94.0 → **102.5**、Seed 102.3 → 97.5；加入低共識題投票 **+2.19**；**只讓 7B 用 +4.07**（300 次中 293 次較好、3 次較差，→ v28，public 0.8650）；test 風格 131 題只有 +1.22 |
| MoT（Pan & Zhang, 2025） | 同上 | 先寫 H／I／D 三層的模組化推理樹 | 7B 單獨 94.0 → 99.5、Seed 102.3 → 99.5；加入低共識題投票 −0.23；只讓 7B 用 +0.38 |

另外，test 的題目敘述是改寫過的（見第 4 題 (7)）。我用 Seed-Coder 把 train／dev 的敘述改寫成 test 的風格，再比較「原始範例」與「改寫成 test 風格的範例」：在 test 風格的 131 題上，兩個模型合併投票為 109.7 → **112.5**（+2.75，300 次抽樣平均）。但兩組來自不同的生成（非成對），用在 v26 上 public 反而從 0.8950 降到 0.8650。

**先推理再寫程式**：參考 Li et al.（2025）、Jiang et al.（2024）、E. Wang et al.（2025）的 PlanSearch、Yeo et al.（2025）、Mu et al.（2024）與 Pan & Zhang（2025），我比較了五種「模型先寫一段推理再寫程式」的 prompt。三個 few-shot 範例都在原本的參考解前加上手寫的推理，system prompt 要求先寫推理。結果有三個共同點：(1) 兩個模型的反應相反：每一種推理都讓較弱的 Coder-7B 變好（94.0 → 97.5～102.5），卻都讓較強的 Seed-Coder 變差（102.3 → 95.0～99.5）。因此「每個模型用自己最好的 prompt」比「所有模型用同一個 prompt」好（v27、v28）。(2) 抽象的計畫（SCoT、MoT）幫助最小；最具體的「先寫呼叫範例與期望結果」最好。寫出具體的輸入與輸出，等於讓模型先決定題目的解讀（例如回傳型態、邊界情況），再依這個解讀寫程式，這正是 test 題目敘述改寫後最容易出錯的地方（見第 4 題 (7)）。(3) 把計畫式（SCoT、self-planning、MoT）的候選直接加入投票（不取代原本的候選）沒有幫助，與 T. Wang et al.（2025）「多樣性對多數投票無效」的分析一致；只有「先寫呼叫範例」的候選加入低共識題也有 +2.19，代表它提高的是候選的正確率，而不只是多樣性。但 v28 的 public 從 0.8950 降到 0.8650：這些增益都是在原始 MBPP 敘述上量到的，在改寫過的 test 敘述上，模型自己推出的例子可能依錯誤的解讀寫出，反而把答案帶偏。

123 題是 131 題扣掉在某個 prompt 變體中被當作範例的題目，所有變體在同一批題目上比較。

**C. 微調：用 80 題訓練，在 51 題未訓練題上評估**

每一列都與「同一個實驗中的未訓練模型」比較。數字是 51 題的投票分數，括號是未訓練模型。

| 實驗 | 底模 | 方法與設定 | 51 題投票（未訓練） | 觀察 |
|---|---|---|---|---|
| v16 | Coder-1.5B／Maincoder-1B | LoRA r=8，參考解，2 epochs | 29（28）／29（33） | 持平或變差 |
| SFT vs RFT | Yi-Coder-1.5B | LoRA r=16；參考解 vs 參考解 + 模型自己答對的答案（RFT） | 參考解 32–33→27；RFT epoch 2 **36**（33） | 參考解讓 pass@1 從 52% 降到 34%；RFT 不會 |
| GRPO | Coder-1.5B | 以 assert 通過率為獎勵的強化學習，LoRA r=16，8 epochs | 30–32（25） | dev pass@1 31.9% → 62.7%，保留題覆蓋 14 → 10 |
| GRPO | Yi-Coder-1.5B／OpenCoder-1.5B | 同上 | 32／30–32（33／31） | pass@1 +5～+11 個百分點，投票持平 |
| 獎勵改法 | Coder-1.5B | pass@k 獎勵；unlikeliness 獎勵 | 30；32（25） | unlikeliness 保住多樣性，但 pass@1 較低 |
| 共同訓練 | 3 個 1.5B 模型 | 互相學對方答對的答案（2 輪），對照只學自己的 | 三模型投票 33／35（38） | 都變差 |
| 重訓 GRPO | 3 個 1.5B 模型 | 同 GRPO 設定，三模型投票 | 33–35（34） | 持平 |
| 資料加權 | Coder-1.5B | 每題 1 次、2 次、string／math ×3、難題 ×3 | 25–29（29） | pass@1 34.8% → 43%，投票沒有變好 |
| Multi-LoRA | Coder-1.5B | 每種題型一個 LoRA 專家；路由、合併 | 26–28；完美路由 31（29） | 專家沒有學到專長 |
| 15 種 PEFT | Coder-1.5B | LoRA、DoRA、rsLoRA、LoRA+、PiSSA、AdaLoRA、LoHa、LoKr、VeRA、OFT、IA3、BitFit 與疊加 | 23–31（29）；IA3 31、LoRA 30 | 全在 ±3 題內，greedy 都沒有超過未訓練 |
| 練習任務 | Coder-1.5B | 加入輸出預測、寫描述、寫測試、修正錯誤等練習資料 | 23–28（29） | 練習沒有轉移到寫程式 |
| 逐行訓練 | Coder-1.5B | 每一行程式當一筆資料 | 31（29） | pass@1 最高（42.9%），投票在雜訊內 |
| 全參數微調 | Coder-1.5B | Adafactor，lr 1e-5／3e-6 | 28／30（29） | lr 1e-5 記住訓練題，greedy 下降 |
| LoRA rank | Coder-1.5B | r = 1–256、α = 2r，以及 rsLoRA | 25–28.5（29）；r=64 最好 28.5，r=128／256 為 26.5／25 | 13 種設定（r=1–256 與 rsLoRA）都沒有超過未訓練；rank 太大反而較差 |

微調過的模型拿來當輔助工具也沒有幫助：

- v2 的 prompt-tuned 1.5B 當第二個投票模型，LB 沒有變化。
- v7 微調 CodeT5+ 修補程式，保留題 15 → 15。
- v10 微調 CodeT5+ 當檢查器，dev +2、保留題 −2。
- v14 用 LoRA 訓練 SmolLM2-1.7B 當檢查器，dev 24 → 19、保留題 15 → 8。

**D. 用大量資料微調的公開模型（只推論，131 題投票）**

| 模型 | 微調資料 | 131 題投票 |
|---|---|---:|
| Qwen2.5-Coder-1.5B-Instruct（底模） | – | 74 |
| VerlTool AceCoder-GRPO-1.5B（同底模） | 約 87K 題的測資做 GRPO | **92** |
| qwen-1.5b-coder-sft-v1（同底模） | MBPP train 的自產正確解（LoRA SFT） | 74 |
| Qwen2.5-Coder-7B-Instruct（底模） | – | 91–98（6 組取樣，平均 94） |
| AceCoder-Qwen2.5-Coder-7B-Ins-Rule（同底模） | 約 87K 題做 RL | 93 |

**分析**

1. **ICL 在這裡比監督式微調好。** dev 上 3 個隨機範例比 zero-shot 多 3 題，比任何微調都好。51 題上約 40 種微調設定的投票分數都在未訓練模型的 ±3 題內，沒有一種穩定變好。
2. **為什麼微調沒有幫助。**
   - 資料太少：只有 80–103 題。模型很快記住訓練題。例如有一組加權 SFT 在 131 題上有 104 分，但幾乎都來自訓練過的 80 題，51 題未訓練題上沒有進步。
   - 參考解的寫法與模型自己的風格不同：只用參考解訓練時 pass@1 從 52% 降到 34%；改用模型自己答對的答案（RFT）就不會下降。
   - instruct 模型本來就會照格式回答，微調最主要的好處（學會輸出格式）在這裡用不上。
3. **強化學習提高單一答案，但降低多樣性。** GRPO 讓 dev pass@1 從 31.9% 升到 62.7%，接近 7B 的水準。但答案越來越集中，保留題覆蓋從 14 降到 10，投票就沒有變好。unlikeliness 獎勵能保住多樣性，代價是 pass@1 較低。
4. **方法種類與 rank 不是瓶頸，資料才是。** 15 種 PEFT 與不同 LoRA rank 都落在同一個雜訊範圍內。同一個 1.5B 底模用 87K 題做 RL（VerlTool）就能多 18 題，而我們只用 80 題的 GRPO 在 51 題上是 29，VerlTool 是 36。
5. **ICL 的設計很簡單就夠了。** 3 個隨機範例最好。0 個範例明顯較差，5 個範例或檢索範例沒有更好。改寫 system prompt 的差距都在 1–4 題內。範例的作用主要是示範輸出格式與 MBPP 的慣例。
6. **結論。** 在「資料很少、模型已經過指令微調」的情況下，ICL 可以比監督式微調更好，而且不需要訓練成本。微調要有大量資料（數萬題）才會超過 ICL。最終系統的 7B／8B 模型也超過可訓練的 2B 上限，所以採用 3 個隨機範例的 ICL。

3. (10%) Have you tried Beam search, different temperatures, etc. How will they affect the final performance? Please present your analysis. 

Answer:

**重點摘要**

- **Beam search** 讓單一答案變好，而且在每個模型上都成立：1.5B 在 dev 上 51.6% → 64.5%；131 題上，5 個 1.5B 模型多 2–7 題，Coder-7B 84 → 94，Seed-Coder 100 → 103。但 beam 之間太相似，把 8 個 beam 拿來投票沒有幫助。
- **Temperature** 是在「單一答案品質」與「多樣性」之間取捨。只看單一答案時，T 越低越好。搭配執行投票時需要多樣性：1.5B 在 T=1.0 最好（dev 71.0%）。最終的兩個大模型在一般投票下，T=0.4 略好（131 題 +0.5～+1.0 題）；但搭配 version 24 的選擇規則時，T=1.0 最好。Version 22 把 Seed-Coder 改成 T=0.7，public 從 0.8950 降到 0.8700。
- **取樣數**：每個模型 8 個就夠了，16–48 個反而略降。
- **其他解碼方法**（AdaDec、多模型逐字融合、先推理再寫程式）能讓單一答案變好，但都沒有讓投票變好。

**本題用到的名詞**

- **greedy**：每步選機率最高的 token。**beam search**：同時保留 k 條機率最高的序列，最後取整體機率最高的一條（top-1）。
- **temperature T**：T 越高，取樣越隨機。**top-p／top-k**：只從機率最高的部分 token 中取樣。
- **pass@1**：單一取樣答案的平均正確率。**pass@8／覆蓋**：至少一個候選正確的比例，也就是投票的上限。
- **投票**：執行所有候選，選最多候選給出相同輸出的答案。
- **dev**：31 題。**131 題 benchmark**：dev 31 題 + 100 題非範例的訓練題（只推論，所以可以評分）。
- **300 次抽樣平均**：從同一模型的多組取樣中隨機抽 8 個，重複 300 次取平均，去掉「剛好抽到哪幾個樣本」的雜訊。同一個系統只換一組樣本，131 題的分數標準差約 1.6 題。

**A. 報告實驗（1.5B，zero-shot，dev 31 題）**

Beam search（時間為跑完 31 題 dev 的秒數）：

| 設定 | Top-1 準確率 | 8 個中至少 1 個正確 | 投票後 | 時間 |
|---|---|---|---|---|
| Greedy | 51.6% | – | – | 3.8 s |
| Beam = 2 | 61.3% | – | – | 8.0 s |
| Beam = 4 | 61.3% | – | – | 12.9 s |
| Beam = 8 | **64.5%** | – | – | 21.3 s |
| Beam = 8，回傳全部 8 個 beam 並投票 | 64.5% | 80.6% | 64.5% | 24.4 s |

Temperature（每題取樣 8 個，關閉 top-k／top-p，只改 temperature）：

| Temperature | pass@1 | pass@8 | 8 個樣本投票 | greedy + 8 個樣本投票 | 時間（greedy + 8） |
|---|---|---|---|---|---|
| 0（greedy） | 51.6% | – | – | – | 3.9 s |
| 0.2 | 53.2% | 67.7% | 58.1% | 54.8% | 20.0 s |
| 0.4 | 54.0% | 71.0% | 61.3% | 54.8% | 23.2 s |
| 0.6 | 53.2% | 80.6% | 61.3% | 61.3% | 29.8 s |
| 0.8 | 45.6% | 74.2% | 51.6% | 58.1% | 35.2 s |
| 1.0 | 49.6% | 77.4% | **71.0%** | **71.0%** | 37.0 s |
| 1.2 | 35.1% | 77.4% | 64.5% | 58.1% | 66.6 s |
| 0.7，top-p 0.95（原始 notebook 的設定） | 52.8% | 80.6% | 64.5% | 61.3% | 30.4 s |

在沒有標註的 test 上也看得到效果。所有候選都執行失敗（只能輸出 `[]`）的題目數：zero-shot greedy 47/600，beam 8 為 44/600，T=1.0 的 greedy + 8 個樣本投票只有 5/600。

**B. Beam search 的延伸（131 題）**

| 模型 | Greedy | Beam 8 的 top-1 | 只用 8 個 beam 投票 |
|---|---:|---:|---:|
| VerlTool AceCoder-GRPO-1.5B | 79 | 82 | 85 |
| Qwen2.5-Coder-1.5B | 72 | 77 | 80 |
| SFT-1.5B（qwen-1.5b-coder-sft-v1） | 69 | 71 | 76 |
| Yi-Coder-1.5B | 74 | 81 | 85 |
| OpenCoder-1.5B | 71 | 77 | 79 |
| **Coder-7B（最終系統）** | 84 | **94** | – |
| **Seed-Coder-8B（最終系統）** | 100 | **103** | – |

小模型的「greedy + 8 個取樣」投票為 74–92，與只用 8 個 beam 投票差不多或更好。

把 beam 放進最終系統的投票（300 次抽樣平均，131 題）：

| 設定 | 一般投票 | 搭配 v24 選擇規則 |
|---|---:|---:|
| greedy 當第一個候選（v21／v24） | 102.84 | 105.84 |
| 改用 beam top-1 當第一個候選 | 103.98（+1.14） | **106.41（+0.57）** |
| beam top-1 + 8 個 beam 也投票（每票 0.5） | 104.39 | 105.62 |
| beam top-1 + 8 個 beam 也投票（每票 1） | 104.21 | 104.62 |

**C. Temperature 的延伸**

1.5B 小模型（131 題，凍結模型；每個 T 有兩組各 8 個取樣，投票為 greedy + 從 16 個中抽 8 個的 300 次平均）：

| 模型 | T | Greedy | pass@1 | 覆蓋（17 個候選） | 投票（greedy + 8） |
|---|---:|---:|---:|---:|---:|
| Qwen2.5-Coder-1.5B | 0.2 | 72 | 55.6% | 88 | 76.7 |
| Qwen2.5-Coder-1.5B | 0.4 | 72 | 52.5% | 96 | 75.8 |
| Qwen2.5-Coder-1.5B | 0.6 | 72 | 50.9% | 102 | **78.7** |
| Qwen2.5-Coder-1.5B | 0.8 | 72 | 45.1% | 107 | 78.6 |
| Qwen2.5-Coder-1.5B | 1.0 | 72 | 37.3% | 102 | 74.5 |
| Qwen2.5-Coder-1.5B | 1.2 | 72 | 22.3% | 96 | 73.5 |
| VerlTool-GRPO-1.5B | 0.2 | 79 | 62.7% | 94 | 82.9 |
| VerlTool-GRPO-1.5B | 0.4 | 79 | 62.2% | 100 | 84.6 |
| VerlTool-GRPO-1.5B | 0.6 | 79 | 60.2% | 101 | 84.8 |
| VerlTool-GRPO-1.5B | 0.8 | 79 | 58.4% | 110 | 85.0 |
| VerlTool-GRPO-1.5B | 1.0 | 79 | 58.6% | 108 | **90.1** |
| VerlTool-GRPO-1.5B | 1.2 | 79 | 50.1% | 106 | 84.7 |
| Yi-Coder-1.5B | 0.2 | 74 | 56.8% | 91 | 78.5 |
| Yi-Coder-1.5B | 0.4 | 74 | 55.3% | 94 | 81.0 |
| Yi-Coder-1.5B | 0.6 | 74 | 52.4% | 100 | 81.8 |
| Yi-Coder-1.5B | 0.8 | 74 | 51.5% | 103 | **84.6** |
| Yi-Coder-1.5B | 1.0 | 74 | 46.7% | 106 | 82.2 |
| Yi-Coder-1.5B | 1.2 | 74 | 41.6% | 107 | 81.2 |

三個小模型都一樣：T 越高，pass@1 越低，覆蓋先升後降。投票最好的溫度在 0.6–1.0 之間（與其他溫度差 1–5 題），比單一答案最好的 T=0.2 高。

最終系統的兩個模型（131 題，單一模型，每個 T 有 4–7 組取樣，取平均）：

| 模型 | T | Greedy | pass@1 | 投票（greedy + 8） | 覆蓋（9 個候選） |
|---|---:|---:|---:|---:|---:|
| Seed-Coder-8B | 0.4 | 100 | 76.2% | 103.5 | 111.2 |
| Seed-Coder-8B | 0.7 | 100 | 72.3% | 102.8 | 111.5 |
| Seed-Coder-8B | 1.0 | 100 | 67.1% | 102.3 | 114.1 |
| Coder-7B | 0.4 | 84 | 66.4% | 92.0 | 104.8 |
| Coder-7B | 0.7 | 84 | 65.0% | 91.8 | 109.5 |
| Coder-7B | 1.0 | 84 | 61.8% | 94.0 | 110.8 |

兩個模型合併（每個模型 greedy + 8 個取樣，300 次抽樣平均，131 題）：

| Seed-Coder T | Coder-7B T | 一般投票 | 搭配 v24 選擇規則 |
|---:|---:|---:|---:|
| **1.0** | **1.0**（v21） | 102.84 | **105.84** |
| 0.4 | 0.4 | 103.35 | 104.64 |
| 0.4 | 0.7 | **103.89** | 104.58 |
| 0.4 | 1.0 | 103.66 | 104.41 |
| 0.7 | 0.7 | 102.21 | 104.57 |
| 0.7 | 1.0 | 102.53 | 104.31 |

Leaderboard 上的證據：

- v4 把 Qwen3.5-9B 從 T=0.7（top-k 20）改成 T=1.0，public 都是 0.8500。
- v22 把 Seed-Coder 從 T=1.0 改成 T=0.7（top-p 0.95）。Seed-Coder 單獨在 131 題上較好（105 vs 102），與 7B 合併卻少 1 題（107 vs 108），public 從 0.8950 降到 0.8700。

**D. 每個模型的取樣數（v21 的兩個模型，131 題，300 次抽樣平均）**

| 每個模型的取樣數 | 0（只用兩個 greedy） | 2 | 4 | **8（v21）** | 16 | 24 | 48 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 平均分數 /131 | 100.0 | 101.9 | 102.4 | **102.8** | 102.6 | 102.4 | 101.2 |
| 標準差 | 0 | 1.9 | 1.8 | 1.6 | 1.5 | 1.3 | 0.6 |

自適應版本（先取 8 個，共識低的題目再加 8–40 個，參考 Adaptive-Consistency）為 101.2–102.9，也沒有超過固定 8 個。

**E. 其他解碼方法**

| 方法 | 設定 | 單一答案 | 投票 |
|---|---|---|---|
| AdaDec | 下一個 token 的熵 > τ 時，取前 3 個候選 token 各往前看 8 步再決定（131 題） | GRPO-1.5B 81 → 87（τ=0.5）；Coder-1.5B、SFT-1.5B ±2 | 未改善；每題時間 3–4 倍 |
| 多模型逐字融合 | 每一步由所有模型評分各模型提出的下一個字（不同 tokenizer 也能比較） | 三個 1.5B：79 → 87；Seed + 7B：99（Seed greedy 100） | 小組 94 → 93；大組 108 → 105–106 |
| 先推理再寫程式（CoT） | Seed + 7B，在 88 題有分歧的題目上，1 greedy + 4 取樣 | 沒有產生新的正確答案（只修好 1 題） | 102–108（v21 108） |

**分析**

1. **Beam search 讓單一答案更好。** beam search 找的是整體機率較高的序列，可以避免 greedy 在前幾個 token 選錯就走錯方向。這在 1.5B 到 8B 的所有模型上都成立，7B 在 131 題上多了 10 題。時間大致隨 beam 數線性增加：beam 8 約為 greedy 的 5.6 倍，Seed-Coder 在 131 題上 14.4 分鐘，greedy + 8 個取樣約 10 分鐘。
2. **Beam 之間缺乏多樣性，所以不適合投票。** 8 個 beam 大多只有表面差異，錯誤也一起犯，票會集中在 top beam 上。把 beam 加進投票反而變差（105.84 → 104.62）；只把 top-1 當第一個候選才有幫助（+0.57）。
3. **Temperature 是品質與多樣性的取捨。** 溫度越低，單一答案越好（Seed-Coder pass@1：T=0.4 為 76%，T=1.0 為 67%）；溫度越高，候選越多樣（覆蓋 111 → 114）。執行投票把多樣性轉成準確率：錯誤答案的輸出各不相同、票很分散，正確答案的輸出一致，容易成為多數。所以 1.5B 在 T=1.0 投票最好；但 T=1.2 時正確答案不再佔多數，投票下降。
4. **最佳溫度取決於選擇規則。** 只靠一般投票時，強模型在 T=0.4 略好，因為取樣答案本身較準。v24 的選擇規則會額外檢查「輸出是否符合題意」，這時候選的多樣性更有價值，T=1.0 最好。兩種情況的差距都只有 0.5–1.5 題，比 131 題上的雜訊（標準差約 1.6）小。
5. **取樣數 8 個就夠。** T=1.0 的樣本平均比 greedy 差（Seed-Coder pass@1 67% vs greedy 76%）。樣本越多，greedy 決勝的作用越小，分數反而略降。
6. **最終選擇。** 最終系統維持 T=1.0、每個模型 8 個取樣。beam search 雖然能讓單一答案更好，但會增加 Kaggle 時間，在 v24 規則下的增益（+0.57 題）也小於雜訊，所以沒有放進提交版本。

4. (10%) Anything that can strengthen your report.

Answer:

**重點摘要**

- **評估方法**：dev 只有 31 題，太小，無法分辨 1–2 題的改變。我另外建立 131 題 benchmark 與 51 題未訓練題，並用 300 次隨機抽樣估計期望值與誤差。131 題 benchmark 正確預測了最大的一次進步（v3 → v21：+10 題，public +0.045），但 1–3 題的差距無法預測 public 分數。
- **最大的進步來自第二個模型的選擇**：比較 20 多個模型後，用 Seed-Coder-8B 取代 Qwen3.5-9B，public 0.85 → 0.895。
- **候選選擇（重排序）**：試了 15 種以上方法。有效的只有「Seed-Coder 權重 1.5」與「輸出預測加分」，合併後 131 題期望值 +3.0 題（version 24）。但 v24 的 public 是 0.8850，比 v21 少 2 題，離線增益沒有反映在 LB 上。
- **從資料集本身找方向**：test 的題目敘述被改寫得比 train／dev 清楚很多。我建立了「test 風格」的評估集，發現兩個模型在上面都強很多，而且 test 風格的 few-shot 範例再多 +2.75 題；之前在原始 131 題上有效的選擇規則（Seed 權重、輸出預測）在這個評估集上沒有效果，與 LB 一致。
- **錯誤分析**：v21 在 131 題的錯誤，多數是期望值無法從題目敘述推得。Test 的錯誤集中在候選意見分歧的約 100 題。有 2 題 test 沒有任何能執行的候選，version 24 用執行錯誤回饋修好。

**本題用到的名詞**

- **dev**（31 題）、**131 題 benchmark**（dev + 100 題非範例的訓練題，只推論的方法可以用來評分）、**51 題未訓練題**（dev + 20 題不參與訓練的保留題）。
- **候選**：一題產生的每份程式。最終系統每題 18 個：兩個模型各 1 greedy + 8 取樣。
- **執行投票**：輸出相同的候選分成一群，最大的一群勝出。**共識**：勝出群的大小（最多 18）。
- **300 次成對抽樣**：從每個模型的多組取樣中隨機抽 8 個，重複 300 次。每條規則都用同一批抽樣比較，所以差異只來自規則本身。
- **task-se**：換一批題目時增益的不確定性（√131 × 每題增益的標準差），用來判斷增益能不能推廣。

**(1) 評估方法與可信度**

- **雜訊有多大**：同一個 v21 系統只換一組取樣，131 題的分數從 98 到 107 都有可能（標準差 1.6）。1.5B 模型只換一組 8 個樣本，投票可以差 9 題。
- **Public LB 的大小**：所有 public 分數都是 0.005 的倍數，所以 public 約 200 題，1 題 = 0.005。
- **離線預測與 LB 的對照**：

| 比較 | 改動 | 離線差距 | Dev 差距 | Public 差距 |
|---|---|---|---:|---:|
| v21 vs v3 | 第二個模型換成 Seed-Coder | 131 題 +10 | +1 | **+0.045** |
| v22 vs v21 | Seed-Coder 改 T=0.7 | 131 題 −1 | 0 | −0.025 |
| v23 vs v21 | 輸出預測加分 | 131 題 +3（修正後期望值 +2.25） | +1 | −0.015 |
| v24 vs v21 | Seed 權重 1.5 + 輸出預測 + 執行錯誤修正 | 131 題期望值 +3.0 | +1 | −0.010 |
| v24 vs v23 | 加上 Seed 權重 1.5 與執行錯誤修正 | 131 題期望值 +0.75 | 0 | +0.005 |
| 25a vs v21 | 只加執行錯誤修正 | 只改 2 題一定錯的題目 | 0 | 0 |
| 25b vs 25a | 加上 Seed 權重 1.5 | 131 題期望值 +0.93 | 0 | 0 |
| v3 vs v1 | 加入 Qwen3.5-9B | 只有 dev | +1 | +0.020 |
| v2 vs v1 | 加入 prompt-tuned 1.5B | 只有 dev | +1 | 0 |
| v11 vs v3 | 低共識題目重選 | 只有 dev | 0 | −0.020 |
| v8／v9 vs v3 | 第二個模型換成 DeepSeek／Granite | 只有 dev | −1／0 | −0.050／−0.040 |

- **結論**：131 題 benchmark 能抓到大的改變（+10 題），但 1–3 題的改變在雜訊內。例如 v23 與 v21 在 test 上不同的約 32 題，落在 public 的約 11 題；單憑雜訊，public 的差距標準差就約 3.3 題。v23 預期 +3.4 題，實際 −3 題，約差 1.9 個標準差。v24 預期 +3.0 題（131 題換算到 public 約 +4–5 題），實際 −2 題。兩次都往同一個方向偏，表示輸出預測加分在 test 上很可能沒有 131 題上那麼有效（test 的題目敘述較清楚，投票本身的正確率已經較高）。只看 dev 更不可靠：v8、v9 的 dev 與 v3 差不多，public 卻掉了 0.04–0.05。
- **一個需要更正的數字**：E64 實驗發現，舊的 7B 候選在 80 題只有 2 個取樣（notebook 實際用 8 個）。補齊後，v21 在 131 題的期望值是 102.8，不是早期估計的 108。v21 的進步仍然成立，因為 v3 與 v21 的早期估計用的是同一批 7B 候選。

**(2) 模型選擇：第二個模型是最大的進步來源**

單一模型（131 題，greedy + 8 取樣投票，只推論）：

| 模型 | 投票 /131 | 模型 | 投票 /131 |
|---|---:|---|---:|
| **Seed-Coder-8B-Instruct** | **102** | Gemma-4-E4B-it | 88 |
| Yi-Coder-9B-Chat | 101 | NextCoder-7B | 86 |
| Granite-4.1-8B | 98 | Ministral-3-8B | 85 |
| Nemotron Bolt E4B（thinking，慢 8 倍） | 96 | Yi-Coder-1.5B | 81 |
| **Qwen2.5-Coder-7B-Instruct** | 91–98 | OpenCoder-1.5B | 79 |
| DPO-Coder-7B | 94 | Qwen3-8B | 78 |
| GLM-4-9B-0414 | 93 | DeepSeek-Coder-1.3B | 78 |
| AceCoder-7B | 93 | DeepCoder-1.5B（推理模型，慢 50 倍） | 75 |
| VerlTool AceCoder-GRPO-1.5B | 92 | Qwen2.5-Coder-1.5B | 74 |
| OpenCoder-8B | 90 | Granite-4.0-1B | 73 |
| MBPP 微調的 Coder-7B | 89 | Qwen3-1.7B | 61 |
| CodeQwen1.5-7B | 88 | Qwen3.5-2B／0.8B | 55／37 |

兩個模型合併投票（131 題，早期估計，用同一批候選比較）：

| 組合 | 131 題 | 組合 | 131 題 |
|---|---:|---|---:|
| **Seed-Coder + Coder-7B（v21）** | **108** | Seed + DPO-Coder-7B | 104 |
| Seed + MBPP-Coder-7B | 106 | Yi-Coder-9B + Coder-7B（不用 Seed 的最佳組合） | 103 |
| Seed + NextCoder-7B | 106 | Seed + GLM-4-9B | 102 |
| Seed + Qwen3.5-9B | 105 | Seed + AceCoder-7B | 101 |
| Seed + Granite-4.1／Gemma-4／VerlTool／Yi-9B | 105 | Seed + OpenCoder-8B | 99 |
| Coder-7B + Qwen3.5-9B（v3） | 98 | Seed + Qwen3-8B | 92 |

- **第三個模型沒有幫助**：在 v21 上加第三個投票模型（11 種候選，每票權重 1／0.5／0.25 或只決勝），全權重時為 100–106，最好只到 109（權重 0.25），在雜訊內。三個 ≤2B 模型合併最好只有 100。
- **路由與專家也沒有幫助**：每題只交給一個模型（依信心或學習式路由）最多 102；即使是完美路由也只有 108，等於合併投票。依題型分專家，每種題型最好的都是同一個模型。
- **教訓**：第二個模型要夠強、又要與第一個模型互補。只看 dev 會選錯：GLM-4-9B 在 dev 上很高（24/31），在 100 題訓練題上卻較弱（131 題 93），與 Seed 合併只有 102。

**(3) 候選選擇（重排序）方法**

數字是 131 題上相對 v21 一般投票（102.84）的增益，300 次成對抽樣平均，除非另外註明。

| 方法 | 做法 | 結果 |
|---|---|---|
| 調整第二模型權重（v2、v3） | 每票 1、0.5 或只決勝 | dev 相同，只差在改動多少 test 答案 |
| 低共識題目重選（v6、v11） | 加取樣、型別／排序檢查、加權分數 | v11 public −0.020 |
| 合併多版候選（v20） | 每題 45 個候選 | dev 24 → 23 |
| 學習式檢查器（v10、v14） | 微調 CodeT5+ 220M／SmolLM2-1.7B 預測候選對錯 | dev +2／−5，保留題 −2／−7 |
| 生成測試（v15） | 7B 提出測試輸入，9B 預測輸出，用來排除候選 | 沒有改變 |
| 模型機率（log-prob） | 候選的平均 token 機率；由程式反推題目的機率（coder-reviewer） | 全部 ≤ 基準 |
| 兩模型交叉檢查 | 給模型看兩個輸出不同的程式，問哪個符合題意 | 裁判正確率 64–75%，最好 +1 題 |
| greedy 加權 | greedy 答案每票 ×1.5／×2／×6 | +0.11／−0.22／−1.20 |
| 逐輸入投票、SRank 軟投票 | 每個輸入分開投票；依輸出相似度給分 | −0.46／−0.40 |
| 信心加權（CISC） | 依候選的平均 token 機率加權，τ = 0.05–0.2 | −1.1～−3.4 |
| 信心過濾（DeepConf） | 只保留信心最高的 50–90% 候選 | 0～+0.35 |
| **Seed-Coder 權重** | Seed-Coder 每票 ×1.5／×2 | **+0.93**／+1.12 |
| **輸出預測加分**（v23） | 見下方說明，μ=2 | **+2.25**（public −0.015） |
| **Seed ×1.5 + 輸出預測 μ=2**（v24） | 兩者合併 | **+3.00**（300 次中 283 次較好、3 次較差；task-se 1.13） |
| 更好的輸出預測 | 更多預測樣本、先推理再預測、第三個模型當預測者 | 相對 v24：更多預測樣本 −0.45～+0.38；先推理再預測 −1.38～+0.16；加第三個模型當預測者，最好是 Yi-Coder-9B（μ=3）+1.45（task-se 1.18），但在雜訊內，且要多用一個模型，未採用 |

**輸出預測加分**怎麼做：每個模型只看題目敘述和一個呼叫，例如 `find_Odd_Pair([5, 4, 7, 2, 1], 5)`，直接回答回傳值（1 greedy + 4 取樣，T=0.7）。它不看任何候選程式，也不使用期望值。某一群輸出的分數是「票數 + μ ×（在每個輸入上，與預測相同的比例，對兩個模型加總）」。想法類似 MPSC（Huang et al., 2024）：程式的輸出應該與「只讀規格得到的預期」一致。這能幫助選擇，因為投票選錯的題目多半是題意模稜兩可、多數候選猜錯。

**(4) 修補候選程式**

| 方法 | 做法 | 結果 |
|---|---|---|
| CodeT5+ 修補器（v7） | 用 80 題的失敗候選微調 CodeT5+，把候選改成正確程式 | 保留題 15 → 15、dev 24 → 24 |
| Maincoder 修補器（v17） | 凍結的 Maincoder-1B 看題目、程式與輸出後重寫 | 99 次修補，沒有改變任何答案 |
| **執行錯誤回饋（v24）** | 只在 18 個候選全都無法執行時，把呼叫與錯誤訊息（例如 `TypeError: 'int' object is not iterable`）回饋給兩個模型重寫，再投票 | test 的 2 題（MBPP/252、363）都得到可執行、與題意相符的答案 |

執行錯誤回饋類似 Self-Debugging（Chen et al., 2023）。它只用在「完全沒有可執行候選」的題目，所以不可能讓分數變低。我在 131 題上檢查過：如果把它用在「部分候選可執行」的題目，修補後只答對 5 題，而原本投票答對 8 題，所以不能擴大使用。

**(5) 錯誤分析**

v21 在 131 題上答錯的題目（早期估計 23 題）：

| 類型 | 題數 | 例子 |
|---|---:|---|
| 期望值無法從題目敘述推得 | 10 | MBPP/574 用 π ≈ 3.1415；584 要固定字串 '0-7: Clearly'；615 敘述說每個 tuple 平均，測試是每欄平均；640 要回傳字串而非 list |
| 知識或推理錯誤 | 4 | 580 巢狀 tuple 遞迴；603 ludic 數（題目誤拼為 lucid）；765 polite 數 |
| 有正確候選但投票選錯 | 9 | 610（k 從 1 開始）、753（排序鍵）等，多數是題意模稜兩可、多數候選猜錯 |

用共識校準 test（131 題上各共識區間的正確率，套到 600 題 test）：

| 共識（勝出群 /18） | 131 題正確率 | Test 題數 | 預估 test 錯題 |
|---|---:|---:|---:|
| 18 | 10/10 | 156 | 0 |
| 15–17 | 15/17 | 194 | 22.8 |
| 12–14 | 21/22 | 87 | 4.0 |
| 9–11 | 36/38 | 63 | 3.3 |
| 5–8 | 19/29 | 66 | 22.8 |
| 0–4 | 7/15 | 34 | 18.1 |

- 預估 test 正確率 0.882，實際 public 0.895。
- 錯誤集中在共識 ≤ 8/18 的 100 題，預估約 41 題錯在這裡，這就是重排序與 v24 要處理的地方。
- 依題型看（131 題）：string 22/29、collection 54/63、math 26/32，沒有特別弱的題型。輸出轉換（tuple／list、浮點、set）也沒有系統性錯誤。
- 2 題 test（MBPP/252、363）的 18 個候選全都無法執行，原本只能輸出 `[]`。原因是題目敘述與實際輸入不符：252 說「多個複數」，輸入是一個整數；363 說「tuple」，輸入是 tuple 的 list。這 2 題由 v24 的執行錯誤回饋修好。

**(6) Version 24 的結果**

v24 合併了三個在 131 題上有正向證據的改動：Seed-Coder 權重 1.5、輸出預測加分、執行錯誤回饋。131 題期望值 102.8 → 105.8，dev 25 → 26/31，test 有 34/600 題與 v21 不同。

| 版本 | 改動 | Public LB |
|---|---|---:|
| v21 | 一般投票 | **0.8950** |
| v23 | + 輸出預測加分 | 0.8800 |
| v24 | + 輸出預測加分 + Seed 權重 1.5 + 執行錯誤修正 | 0.8850 |

- v24 比 v23 多 1 題：Seed 權重與執行錯誤修正在 public 上是正的或持平（執行錯誤修正只改原本一定錯的 2 題，不可能變差）。
- v24 與 v23 都比 v21 差，共同的改動是輸出預測加分，所以輸出預測加分在 public 上大約是 −2～−3 題。
- 原因推測：131 題的敘述較模糊，模型的「預測輸出」常能補足投票；test 的敘述較清楚，投票本身已經較準，預測反而把一些原本對的答案改掉。131 題上 +3 題的增益（task-se 約 1.1）也是從多條規則中挑出的，有選擇偏差。
- 因此我拿掉輸出預測加分，改提交 25a（v21 + 執行錯誤修正）與 25b（再加 Seed 權重 1.5），public 都是 0.8950，與 v21 相同。執行錯誤修正的 2 題與 Seed 權重改動的 5 題在 public 上都沒有淨變化；它們可能落在 private 部分。最終選擇 25a 與 25b。

**(7) 從資料集本身找方向：test 的題目敘述被改寫過**

比較三個檔案的欄位與內容後發現：

| 觀察 | train／dev | test |
|---|---|---|
| 欄位 | `prompt`、`entry_point`、`code`（參考解）、`test_list`（assert）、`test_imports`（全部為空）、`source`（原始 MBPP 的 split） | 只有 `prompt`、`entry_point`、`inputs`（每題 3–6 組） |
| 敘述有寫回傳格式或邊界情況（例如 return、otherwise、order） | 18%／10% | **34%** |
| 例子 | 「Write a function to get all lucid numbers…」（還拼錯） | 「Write a function to return 'Matched!' if any supplied regex matches the text, otherwise 'Not Matched!'」 |

test 的敘述是改寫過、比較明確的版本，而 train／dev 保留原始 MBPP 的模糊敘述。所以我的 131 題評估集（來自 train／dev）和 test 不像：

- 這解釋了為什麼 public（89.5%）明顯高於 131 題的估計（約 78%）。
- 也解釋了 v23、v24 為什麼離線有效、LB 卻變差：輸出預測加分主要修好「敘述模糊、期望值猜不到」的題目，這類題目在 test 上少很多。

**建立 test 風格的評估集**：用 Seed-Coder（最終系統的模型之一，只推論）看著參考解與 assert，把 134 題 train／dev 的敘述改寫成 test 的風格（以 8 個 test 敘述當風格範例，要求不要寫出測試的輸入與期望值）。有寫回傳格式的敘述從 22 題增加到 81 題。這只改評估用的題目，沒有改動 test。

結果（131 題，每個模型 2 組「1 greedy + 8 取樣」，T=1.0；合併投票為 300 次抽樣平均）：

| 設定 | Seed-Coder 單獨投票 | Coder-7B 單獨投票 | 合併投票 |
|---|---:|---:|---:|
| 原始敘述、原始範例（v21） | 102.3 | 94.0 | 102.8 |
| test 風格敘述、原始範例 | 107.0 | 104.0 | 109.7 |
| **test 風格敘述、test 風格範例** | 108.0 | 105.0 | **112.5** |

在 test 風格的評估集上再比較選擇規則（相對一般投票）：

| 規則 | 原始範例 | test 風格範例 |
|---|---:|---:|
| Seed-Coder 權重 1.5 | −0.25 | −0.09 |
| 依敘述的回傳型別過濾輸出群 | −1.37 | −0.91 |

- **兩個模型在 test 風格的敘述上都強很多**：Coder-7B 的 greedy 從 84 升到 100，與 Seed-Coder 的差距大幅縮小。這也是為什麼 Seed 權重 1.5 在 test 風格的評估集上沒有效果，和 25b 在 public 上與 25a 同分一致。
- **test 風格的 few-shot 範例 +2.75 題**：範例的敘述和要解的題目風格一致時，模型更會照著明確的規格寫。但兩組結果來自不同的生成（不是成對比較）。**用在 v26（重新生成 600 題）後 public 為 0.8650，比 25a 少約 6 題**。可能原因：+2.75 在雜訊範圍內；評估集的敘述與範例敘述都是 Seed-Coder 自己改寫的，風格比真正的 test 更接近，高估了效果；重新生成也讓 v21 原本答對的題目重新抽樣。
- **型別過濾沒有用**：用關鍵字判斷「應該回傳什麼型別」常把輸入的型別誤當成輸出的型別。我也檢查了 test：規則會作用的 101 題中有 40 題與 25a 的答案不同，逐題看全部都是誤判，25a 的答案都符合 test 敘述寫的格式（包括「回傳 Python 字串表示」這類特殊規定）。
- **限制**：改寫時模型看得到參考解，敘述可能比真正的 test 更有幫助，所以絕對分數偏高；但同一評估集內的比較（範例風格、選擇規則）仍有參考價值。
- **教訓**：離線評估集要和 test 長得一樣。如果一開始就用 test 風格的評估集，就不會花兩次提交去測輸出預測加分。

**(8) 工程與可重現性**

- **安全**：所有模型產生的程式都在 WebAssembly 沙箱中執行，限制時間、運算量、記憶體與輸出大小，也能防止無窮迴圈卡住流程。
- **Kaggle 限制**：兩個模型依序載入；時間保護確保 12 小時內一定寫出提交檔；Seed-Coder 的 fp16 結果確認與 bf16 相同。
- **可重現**：所有隨機種子固定為 2026。v21 的 7B 在不同 transformers 版本下，投票結果與 v1 的提交檔 600 題完全相同。每個實驗的設定、時間與結果都記錄在 repo 的 `EXPERIMENTS.md`，原始候選與分數存在各 `outputs-*` 資料夾。
- **下載問題**：伺服器的單一連線下載會卡住，我寫了平行分段下載器，並用 Hub 公布的 SHA-256 驗證檔案。

**(9) 整體心得**

1. 在這個作業中，「選對模型」比「訓練模型」重要得多：換第二個模型帶來 +0.045，所有微調都沒有幫助。
2. 「生成得出正確答案」與「選得到正確答案」是兩件事。所有候選合起來的覆蓋是 121/131，投票只選對約 103 題。
3. 評估集太小時，要先量化雜訊，再相信差距；但更重要的是評估集要像 test。v23、v24、v26、v28 在 131 題上都有 +2～+4 題的增益（v28 甚至 300 次中 293 次較好），public 卻都下降。成對比較只能消除取樣雜訊，無法消除「離線題目敘述和 test 不同」造成的偏差。
4. public 約 200 題，0.89 左右的分數標準誤約 ±0.02（√(0.9×0.1/200)），所以 0.880–0.895 之間的版本在統計上無法區分；只有 v26、v28 的 −0.030 是明確的下降。

**(10) Prompt 結構的文獻與實驗（E75–E85）**

我查了「先規劃再寫程式」的相關論文，並在 131 題上以成對比較（300 次抽樣，V21 的 18 個候選固定，題目、範例程式碼與取樣設定都相同）測試。每種方式都用相同的 3 個 few-shot 範例，只是在參考解前加上手寫的推理。「低共識題」指最大輸出群 ≤ 8/18 的題目（約佔 test 錯誤的三分之二，見 (5)）。

| Coder-7B 的 prompt | 論文 | Seed 單獨投票 | 7B 單獨投票 | 兩模型都用此 prompt 的候選加入低共識題 | 只讓 7B 用（Seed 維持原 prompt） | 300 次中較好／較差 |
|---|---|---|---|---|---|---|
| 原 prompt（v21） | — | 102.3 | 94.0 | — | 101.01（基準） | — |
| Structured CoT | Li et al., 2025 | 95.0 | 97.5 | −0.79 | −0.41 | 103／134 |
| Self-planning | Jiang et al., 2024 | 98.0 | 102.0 | +0.08 | +1.58 | 212／50（v27） |
| Chain of Grounded Objectives | Yeo et al., 2025 | 98.5 | 98.0 | −0.04 | +2.40 | 262／12 |
| 先寫呼叫範例（test-driven） | Mu et al., 2024 | 97.5 | **102.5** | **+2.19** | **+4.07** | **293／3**（v28） |
| Modularization-of-Thought | Pan & Zhang, 2025 | 99.5 | 99.5 | −0.23 | +0.38 | 145／101 |

單獨投票是兩組取樣（各 1 greedy + 8 samples）的平均；成對比較的標準誤（以題目計）約 1.2–2.0 題，所以只有「先寫呼叫範例」的 +4.07（約 2.2 個標準誤、300 次中 293 次較好）是明確的改善。這些結論都來自同一份 131 題的離線集，v26 的經驗提醒我 public 不一定跟著變好，所以 v27、v28 都只換 Coder-7B 的 prompt，Seed-Coder 的答案與 v21 完全相同。

**v28 的結果與 test 風格的重測**：v28 的 public 為 0.8650（v21 0.8950）。為了找原因，我讓 Coder-7B 用 self-planning 與「先寫呼叫範例」在 test 風格的 131 題（E74，把 train／dev 的敘述改寫成 test 的風格，題目與評分不變）上各生成 2 組，與 v21 prompt 在同一批題目上成對比較（Seed-Coder 都用 v21 prompt）：

| Coder-7B 的 prompt | 原始敘述 131 題 | test 風格 131 題 | Public |
|---|---|---|---|
| Self-planning（v27） | +2.10（231／22） | −0.17（103／136） | 未提交 |
| 先寫呼叫範例（v28） | +4.40（295／1） | +1.22（202／31） | −0.030 |

（原始敘述的兩個數字來自另一次 300 次成對抽樣，所以與上表的 +1.58、+4.07 略有不同。）兩個 prompt 在 test 風格的題目上增益都大幅縮小，self-planning 甚至變成負的，方向與 public 一致，但 test 風格的評估集仍高估了 v28。public 改變的答案只有約 10 題，−0.030 本身也有雜訊，比較合理的解讀是：這些 prompt 在 test 上的真實效果接近 0。結論是：只在原始敘述上量到的 prompt 增益不能相信；之後的實驗都以 test 風格的評估集為準，最終提交維持 25a／25b。

**參考文獻**

- Austin et al. (2021). Program Synthesis with Large Language Models. arXiv:2108.07732.（MBPP）
- Hui et al. (2024). Qwen2.5-Coder Technical Report. arXiv:2409.12186.
- ByteDance Seed (2025). Seed-Coder: Let the Code Model Curate Data for Itself. arXiv:2506.03524.
- Chen et al. (2023). CodeT: Code Generation with Generated Tests. ICLR 2023. arXiv:2207.10397.
- To, Nguyen, Bui (2024). Functional Overlap Reranking for Neural Code Generation（SRank）. Findings of ACL 2024. arXiv:2311.03366.
- Huang et al. (2024). Enhancing Large Language Models in Coding Through Multi-Perspective Self-Consistency（MPSC）. ACL 2024. arXiv:2309.17272.
- Chen et al. (2024). Teaching Large Language Models to Self-Debug. ICLR 2024. arXiv:2304.05128.
- Aggarwal et al. (2023). Let's Sample Step by Step: Adaptive-Consistency for Efficient Reasoning and Coding with LLMs. EMNLP 2023. arXiv:2305.11860.
- Taubenfeld et al. (2025). Confidence Improves Self-Consistency in LLMs（CISC）. Findings of ACL 2025. arXiv:2502.06233.
- Fu et al. (2025). Deep Think with Confidence（DeepConf）. arXiv:2508.15260.
- Towards Better Code Generation: Adaptive Decoding with Uncertainty Guidance（AdaDec）. arXiv:2506.08980.
- Shao et al. (2024). DeepSeekMath: Pushing the Limits of Mathematical Reasoning in Open Language Models（GRPO）. arXiv:2402.03300.
- He, Fried, Welleck (2025). Rewarding the Unlikely: Lifting GRPO Beyond Distribution Sharpening. EMNLP 2025. arXiv:2506.02355.
- Chen et al. (2025). Pass@k Training for Adaptively Balancing Exploration and Exploitation of Large Reasoning Models. arXiv:2508.10751.
- Hu et al. (2022). LoRA: Low-Rank Adaptation of Large Language Models. ICLR 2022. arXiv:2106.09685.
- Lester, Al-Rfou, Constant (2021). The Power of Scale for Parameter-Efficient Prompt Tuning. EMNLP 2021. arXiv:2104.08691.
- Li & Liang (2021). Prefix-Tuning: Optimizing Continuous Prompts for Generation. ACL 2021. arXiv:2101.00190.
- Li, Li, Li, Jin (2025). Structured Chain-of-Thought Prompting for Code Generation. ACM TOSEM. arXiv:2305.06599.
- Jiang et al. (2024). Self-planning Code Generation with Large Language Models. ACM TOSEM. arXiv:2303.06689.
- E. Wang et al. (2025). Planning in Natural Language Improves LLM Search for Code Generation（PlanSearch）. ICLR 2025. arXiv:2409.03733.
- Yeo, Hwang, Ma (2025). Chain of Grounded Objectives: Bridging Process and Goal-oriented Prompting for Code Generation. ECOOP 2025. arXiv:2501.13978.
- Mu et al. (2024). ClarifyGPT: A Framework for Enhancing LLM-Based Code Generation via Requirements Clarification. FSE 2024. arXiv:2310.10996.
- Pan & Zhang (2025). Modularization is Better: Effective Code Generation with Modular Prompting（MoT）. arXiv:2503.12483.
- Gao et al. (2023). What Makes Good In-context Demonstrations for Code Intelligence Tasks with LLMs? arXiv:2304.07575.
- T. Wang et al. (2025). On the Effect of Sampling Diversity in Scaling LLM Inference. arXiv:2502.11027.
- Zhu et al. (2025). Uncertainty-Guided Chain-of-Thought for Code Generation with LLMs. arXiv:2503.15341.

5. Generative AI Usage Statement

Answer:

本作業使用 Claude（Anthropic 的 Claude Code）協助以下工作：

- **程式撰寫協助（code assistance）**：所有 notebook（version 1–28 與 `report_experiments/` 的 7 個 notebook），以及 `outputs-*` 資料夾中的離線腳本（benchmark、微調與強化學習訓練、投票與重排序模擬、錯誤分析）。使用到生成式 AI 的程式都在程式碼註解中標註。
- **檢索相關論文（retrieve related papers）與實驗設計**：以網路搜尋查找並整理相關論文（列在第 4 題的參考文獻），提出實驗方向並依論文實作，例如 GRPO、pass@k 與 unlikeliness 獎勵、Self-Debugging、MPSC、SRank、CISC、DeepConf、AdaDec、Adaptive-Consistency、各種 PEFT 方法，以及 structured CoT、self-planning、CGO、test-driven 與 MoT 等 prompt 結構。v27 的 self-planning 範例計畫與 v28 的呼叫範例（3 個 few-shot 範例的推理文字）也是在 Claude 協助下撰寫的，並在程式碼註解中標註。
- **執行與整理**：在本機兩張 GPU 上排程與監看實驗、下載模型、把結果整理到 `EXPERIMENTS.md`。
- **報告**：協助撰寫本報告。報告中的數字都取自實際執行的紀錄檔。

實驗方向與要提交到 Kaggle 的版本由我決定，Kaggle 提交也由我操作。
