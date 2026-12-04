# Report

Your Kaggle username: 

Your public leaderboard score: 0.8950

Your private leaderboard score:

1. (10%) Please describe the details of your implementation for the code generation system. (Please list all the models you use)

Language Model List: 

- **Qwen2.5-Coder-7B-Instruct**（7.62B）：最終提交系統（本 notebook），只做推論、不計算梯度，符合「無梯度計算時 < 10B」的限制。
- **Seed-Coder-8B-Instruct**（8.25B）：最終提交系統（本 notebook），只做推論、不計算梯度，符合「無梯度計算時 < 10B」的限制。
- **Qwen2.5-Coder-1.5B-Instruct**（1.54B）：報告實驗（`report_experiments/` 中的 7 個 notebook）與 version 2 的比較實驗，包含 LoRA、prompt tuning、prefix tuning 等需要梯度的方法，符合「有梯度計算時 < 2B」的限制；最終提交系統沒有使用。

最終提交系統使用 2 個語言模型；連同報告實驗，全部共 3 個（≤ 3）。few-shot 範例檢索只用字詞重疊（Jaccard 相似度），沒有使用額外的 embedding 模型。

Answer:

**最終提交系統（本 notebook，即 version 21）流程**

最終系統以兩個只做推論的模型產生候選答案，再一起執行投票。few-shot 範例與 7B 的 temperature 是依第 2、3 題的實驗結果選的。

1. **Prompt**：兩個模型使用相同的內容，各自套用自己的 chat template。system prompt 要求模型「只輸出精簡的 Python 原始碼、使用題目指定的函式名稱、加上需要的標準函式庫 import、遵守所有規則與邊界情況、不要寫 docstring／測試／解釋」。接著放入 3 個從 `train.jsonl` 隨機選出的已解題目（seed 2026，固定為 MBPP/623、MBPP/728、MBPP/757），以 user／assistant 對話的形式呈現，答案包在 ```python 區塊中；最後才是題目原文（含函式簽名）。範例來自競賽提供的 `train.jsonl`，不是外部資料。
2. **模型**：Qwen2.5-Coder-7B-Instruct 與 Seed-Coder-8B-Instruct（ByteDance 公開的程式碼模型，Llama 架構），都只做推論：權重設為 `requires_grad_(False)`，生成都在 `torch.inference_mode()` 下執行；notebook 會檢查每個模型的參數量，達到 10B 就停止。兩個模型無法同時放進兩張 T4（fp16 約 15 GB + 16.5 GB），所以依序執行：7B 產生所有 dev 與 test 答案後卸載，再換 Seed-Coder。T4 不支援 bf16，所以在 T4 上用 fp16；我先確認過 Seed-Coder 用 fp16 的 dev greedy 結果與 bf16 相同（25/31，31 題中 25 題輸出文字完全相同）。
3. **產生候選答案**：每個模型每題 1 個 greedy 答案 + 8 個取樣答案，最多 512 個新 token。兩個模型都使用 temperature 1.0、關閉 top-p 與 top-k（第 3 題的實驗結果）。每題共 18 個候選。為了不超過 Kaggle 的 12 小時限制，超過 10.5 小時後只產生 greedy 答案，超過 11.3 小時就停止生成，確保一定會寫出提交檔。
4. **擷取程式碼**：先刪除可能出現的 `<think>…</think>` 推理區塊，再優先取 ```` ```python ```` 區塊中定義了目標函式（`def <entry_point>(`）的片段；若模型只輸出函式本體，則自動補上題目給的函式簽名。
5. **沙箱執行**：每個候選答案在 wasi-python（WebAssembly 中的 CPython）沙箱裡對該題所有測試輸入執行，限制 2 秒、1 億 fuel、256 MB 記憶體、512 KB 輸出。回傳值依競賽規則正規化：tuple 轉 list、set 依 JSON 排序、dict 保留。相同的程式碼只執行一次。
6. **執行投票（execution-based self-consistency）**：把每個候選的輸出正規化（浮點數取 10 位有效數字，3 與 3.0 視為相同）後分組，票數最多的一組勝出。候選的順序為：dev 上 greedy 準確率較高的模型的 greedy 答案、另一個模型的 greedy 答案、兩個模型的取樣答案；平手時排在前面的候選優先。實際執行時 Seed-Coder 在 dev 上較高，所以 Seed-Coder 的 greedy 答案排第一。當機、逾時或回傳數量不對的候選不投票；全部失敗則輸出 `[]`。
7. **Dev 評估**：dev 題目有 assert，全部通過才算對。投票時只使用從 assert 解析出的「呼叫參數」，不使用期望值，與 test 的情境一致。

**最終系統的結果**（提交的 `submission-21.csv` 是在本機兩張 GPU 上以 bf16 執行同一份 notebook 產生的，共 1.39 小時：7B 32 分鐘、Seed-Coder 50 分鐘）：

| Dev 設定 | 準確率 |
|---|---|
| 7B greedy | 67.7%（21/31） |
| 7B 投票（greedy + 8 個取樣） | 74.2%（23/31） |
| Seed-Coder greedy | 80.6%（25/31） |
| Seed-Coder 投票（greedy + 8 個取樣） | 80.6%（25/31） |
| **兩個模型合併投票（18 個候選）** | **80.6%（25/31）** |

Test 中所有候選都執行失敗的題數為 2/600，public leaderboard 為 **0.8950**。

**版本演進**（每一版都在本機執行並上傳到 Kaggle）：

| 版本 | 系統 | Dev（投票） | Public LB |
|---|---|---|---|
| version 1 | Coder-7B：3 個 few-shot 範例、greedy + 8 個取樣（T=1.0） | 74.2% | 0.8300 |
| version 2 | version 1 + prompt tuning 過的 Coder-1.5B（greedy + 4 個取樣） | 77.4% | 0.8300 |
| version 3 | version 1 + Qwen3.5-9B（greedy + 8 個取樣） | 77.4% | 0.8500 |
| **version 21** | version 1 + Seed-Coder-8B（取代 Qwen3.5-9B，greedy + 8 個取樣） | 80.6% | **0.8950** |

version 4–20 是在 version 3 上的各種嘗試（不同的取樣設定、prompt、重新排序、修補候選等），都沒有超過 version 3，因此不在此列出。

原本的設定（只用 7B、zero-shot、temperature 0.7、top-p 0.95）沒有在 7B 上實際評估，所以 few-shot 與 temperature 這兩項調整在 7B 上的幫助，只能說是依據 1.5B 實驗的結果。

**報告實驗的設定**：`report_experiments/` 下 7 個 notebook 都使用 Qwen2.5-Coder-1.5B-Instruct，共用同一份 system prompt、程式碼擷取、沙箱、投票與評分程式，只有實驗本身不同，因此結果可以直接比較。精度為 bf16（實驗在 RTX 3090 上執行），seed 固定為 2026。每個 notebook 都會輸出 `results_*.json`、每題的 dev 紀錄，以及用 dev 上最佳設定產生的 `submission.csv`。

**注意**：dev 只有 31 題，1 題 ≈ 3.2 個百分點，因此 1–2 題的差距應視為雜訊，以下分析著重在一致的趨勢。

2. (10%) Have you compared other methods like In-context learning? Can its performance be better than supervised fine-tuning? Please present your analysis. 

Answer:

有。我在相同的 1.5B 模型、相同的 prompt 與評分方式下，比較了 zero-shot、few-shot（in-context learning）與三種參數高效微調（LoRA、prompt tuning、prefix tuning）。所有結果都用 greedy decoding，在 dev（31 題）上評估。

**微調設定**：在 `train.jsonl` 的 103 題上訓練。輸入為 chat prompt，目標為「```python 區塊包住的參考解答 + 結束 token」，loss 只算答案部分。有效 batch size 8，訓練 3 個 epoch（共 39 個 optimizer step），AdamW，learning rate 為 LoRA 2e-4、prompt／prefix tuning 3e-3，前 10% 線性 warmup。每個 epoch 後評估 dev，保留最佳 epoch。

| 方法 | 可訓練參數 | Dev 準確率 |
|---|---|---|
| Zero-shot greedy（基準） | 0 | 51.6%（16/31） |
| Few-shot，隨機 3 例 | 0 | **61.3%（19/31）** |
| Few-shot，檢索最相似 1 / 3 / 5 例 | 0 | 58.1% / 54.8% / 48.4% |
| LoRA（q/v proj，r=8，α=16），epoch 1 / 2 / 3 | 1.09M（0.07%） | 48.4% / 45.2% / 48.4% |
| Prompt tuning（20 個 virtual token），epoch 1 / 2 / 3 | 30.7K | 51.6% / 45.2% / 38.7% |
| Prefix tuning（20 個 token，以真實文字初始化），epoch 1 / 2 / 3 | 287K | 48.4% / 45.2% / 45.2% |
| Prefix tuning，PEFT 預設隨機初始化（未訓練） | 287K | 0.0% |

**分析**

1. **在這個設定下，in-context learning 比監督式微調好。** 最好的 ICL（隨機 3 例，61.3%）比最好的微調結果（prompt tuning epoch 1，51.6%，只與基準持平）高約 10 個百分點（3 題）。三種微調方法都沒有超過未訓練的模型。
2. **微調出現過擬合。** 訓練 loss 持續下降（LoRA 0.62 → 0.48，prompt tuning 0.59 → 0.49），dev 準確率卻沒有上升，prompt tuning 甚至一路掉到 38.7%。原因推測為：(a) 只有 103 題，資料太少；(b) 訓練目標是 MBPP 的原始參考解答，風格不一（tab 縮排、分號等），模型學到的多半是模仿寫法而非解題能力；(c) instruct 模型本來就會照格式輸出，微調最主要的好處（學會輸出格式）在這裡用不上。
3. **LoRA 的最佳 epoch 其實是 epoch 0（未訓練，51.6%）**，因此 LoRA notebook 產生的 test 提交與 zero-shot 完全相同（600/600 題一致）。
4. **Few-shot：隨機範例比檢索範例好，範例越多反而越差。** 檢索 5 例時平均 prompt 長度從 zero-shot 的 82 個 token 增加到 513 個，準確率降到 48.4%。以字詞重疊檢索到的題目只是「看起來像」，解法往往不同，模型容易照抄錯誤的邏輯；對 1.5B 小模型來說，太長的上下文也會稀釋對真正題目的注意力。範例的主要作用是示範輸出格式與 MBPP 的慣例，3 個隨機範例就足夠。
5. **Prefix tuning 的初始化非常關鍵。** PEFT 預設的隨機 prefix 會在每一層的 attention 中加入與真實 activation 同量級的隨機 key/value，模型輸出完全是亂碼（0%），而且只有 39 步的訓練救不回來。我參考 Li & Liang (2021)，改用 system prompt 前 20 個 token 在各層的 key/value activation 作為初始值，未訓練時就有 48.4%。
6. **結論**：在「資料很少（103 題）＋ 已經過指令微調的小模型」的情況下，ICL 可以比監督式微調更好，而且不需要訓練成本。若有更多訓練資料、更多 epoch 或更完整的超參數搜尋，微調仍可能追上或超越 ICL；但以本作業的資料量，ICL 是更划算的選擇。此外，7B 模型因為超過 2B 的限制不能微調，所以最終系統採用了「3 個隨機範例」的 few-shot 設定。

3. (10%) Have you tried Beam search, different temperatures, etc. How will they affect the final performance? Please present your analysis. 

Answer:

有。兩組實驗都使用 1.5B 模型與 zero-shot prompt（與第 2 題的基準相同），所以差異只來自 decoding 方式。時間為跑完 31 題 dev 的秒數。

**Beam search**

| 設定 | Top-1 準確率 | 8 個中至少 1 個正確 | 投票後 | 時間 |
|---|---|---|---|---|
| Greedy | 51.6% | – | – | 3.8 s |
| Beam = 2 | 61.3% | – | – | 8.0 s |
| Beam = 4 | 61.3% | – | – | 12.9 s |
| Beam = 8 | **64.5%** | – | – | 21.3 s |
| Beam = 8，回傳全部 8 個 beam 並投票 | 64.5% | 80.6% | 64.5% | 24.4 s |

**Temperature**（每題取樣 8 個答案，關閉 top-k／top-p，只改變 temperature）

| Temperature | pass@1（單一樣本） | pass@8 | 8 個樣本投票 | greedy + 8 個樣本投票 | 時間（greedy + 8） |
|---|---|---|---|---|---|
| 0（greedy） | 51.6% | – | – | – | 3.9 s |
| 0.2 | 53.2% | 67.7% | 58.1% | 54.8% | 20.0 s |
| 0.4 | 54.0% | 71.0% | 61.3% | 54.8% | 23.2 s |
| 0.6 | 53.2% | 80.6% | 61.3% | 61.3% | 29.8 s |
| 0.8 | 45.6% | 74.2% | 51.6% | 58.1% | 35.2 s |
| 1.0 | 49.6% | 77.4% | **71.0%** | **71.0%** | 37.0 s |
| 1.2 | 35.1% | 77.4% | 64.5% | 58.1% | 66.6 s |
| 0.7，top-p 0.95（本 notebook 的設定） | 52.8% | 80.6% | 64.5% | 61.3% | 30.4 s |

pass@1 為單一隨機樣本的期望準確率；pass@8 為 8 個樣本中至少 1 個正確的比例（重新排序能達到的上限）。

**分析**

1. **Beam search 能提升 top-1 準確率**：beam 8 從 51.6% 提升到 64.5%（+4 題）。beam search 找的是整體機率較高的序列，可以避免 greedy 在前面幾個 token 選錯而走錯方向。代價是時間大致隨 beam 數線性增加（beam 8 約為 greedy 的 5.6 倍），而 beam 2 → 4 沒有額外幫助。
2. **Beam 之間缺乏多樣性**：回傳全部 8 個 beam 時，有 80.6% 的題目至少一個 beam 是對的，但投票後仍是 64.5%。beam 彼此大多只是表面上的差異，錯誤也一起犯，所以票會集中在 top beam 的答案上，投票幫不上忙。
3. **Temperature 是在「單一答案品質」與「多樣性」之間取捨**：T ≤ 0.6 時單一樣本的準確率與 greedy 差不多（53–54%），但多樣性快速增加（pass@8 從 67.7% 升到 80.6%）；T ≥ 0.8 後單一樣本品質明顯下降（T = 1.2 時只剩 35.1%），語法與邏輯錯誤變多，生成時間也明顯增加（T = 1.2 約為 T = 1.0 的 1.8 倍）。
4. **執行投票能把多樣性轉成準確率**：T = 1.0 時單一樣本只有 49.6%，投票後卻達到 **71.0%**（比 greedy 高 19.4 個百分點、6 題），是所有實驗中最好的結果。原因是錯誤答案的輸出各不相同、票很分散，正確答案的輸出彼此一致，容易成為多數。T 太高（1.2）時正確答案不再佔多數，投票效果反而下降。
5. **在沒有標註的 test 集上也看得到效果**：所有候選都執行失敗（只能輸出 `[]`）的題目數，zero-shot greedy 為 47/600、beam 8 為 44/600，而 T = 1.0 的 greedy + 8 個樣本投票只有 5/600；投票在 100/600 題中改變了 greedy 的答案。
6. **結論**：beam search 是穩定但有限的改善，「取樣 + 執行投票」最有效，代價是約 9.5 倍的生成時間。因此最終系統採用 greedy + 8 個取樣答案的執行投票，7B 的 temperature 依本實驗改為 1.0（關閉 top-p 與 top-k）。在 7B 上，投票把 dev 準確率從 greedy 的 67.7% 提升到 74.2%；只用 7B 的 version 1 在 public leaderboard 為 0.8300。不過 dev 只有 31 題、差距有雜訊，而且 temperature 是用 1.5B 選的，沒有在 7B 上重新調整。
7. **溫度與多樣性在 9B 上也看得到**：version 3 的 Qwen3.5-9B 用較保守的 Qwen 建議設定（T = 0.7、top-k 20），它的單一答案品質與 7B 相近（dev pass@1 62.7% vs 61.6%），但 9 個候選中至少一個正確的題數較少（22 vs 25 題），也就是候選的多樣性較低。這與上面「溫度在品質與多樣性之間取捨」的觀察一致。因此 version 21 的 Seed-Coder 直接沿用 7B 的 T = 1.0。

4. (10%) Anything that can strengthen your report.

Answer:

**(1) 錯誤分析**：zero-shot greedy 在 dev 上答錯的 15 題中，12 題是答案錯誤（assert 不通過），3 題是執行時當機。典型例子：

- **MBPP/573**：使用 `reduce` 卻沒有 `from functools import reduce`，造成 `NameError`。即使 system prompt 要求加上 import，小模型仍會漏掉。
- **MBPP/555**：題目要求「前 n 個自然數的立方和」，模型卻用了平方和公式，屬於理解錯誤。
- **MBPP/574**：圓柱表面積的期望值 942.45 是用 π ≈ 3.1415 算出的，模型使用 `math.pi` 得到 942.48，答案「更正確」卻不通過。這是資料集的慣例，從題目敘述無法推得。
- **MBPP/590**：題目是「極座標轉直角座標」，但測試期望的輸出是另一個函式（使用 `cmath`）的結果，題目敘述與測試不一致。

**(2) 上限分析**：把所有實驗設定的所有候選答案合在一起，31 題中有 27 題至少被某個候選答對；從未被答對的 4 題（574、584、590、595）多屬於上述資料慣例或敘述不一致的問題。也就是說，正確答案常常「生成得出來，但沒被選到」，dev 上的上限約為 87%。這正是採用執行投票、改善「選擇」而非只靠單一生成的理由。

**(3) Prefix tuning 初始化**：見第 2 題第 5 點。PEFT 預設的隨機初始化會讓模型完全失效（0%），改用真實文字的 activation 初始化後才能正常運作，這是一個實作上容易忽略的重點。

**(4) 可重現性**：7 個實驗 notebook 共用同一份程式碼，seed 固定為 2026，並在兩張 GPU 上排程執行。每個設定的指標（`results_*.json`）、每題每個候選的程式碼與對錯（`dev_*.jsonl`）、test 候選與投票結果（`candidates.jsonl`）都已保存在 `report_experiments/runs/`，所有表格數字都可由這些檔案重現。

**(5) 安全性**：模型產生的程式碼一律在 WebAssembly 沙箱中執行，並限制時間、運算量（fuel）、記憶體與輸出大小，不會影響主機環境，也能防止無窮迴圈卡住整個流程。

**(6) 第二個模型要夠強才有幫助**：我比較了兩種「在 7B 之外加入第二個投票模型」的做法（見第 1 題的版本演進）：

| | version 2：prompt-tuned Coder-1.5B | version 3：Qwen3.5-9B |
|---|---|---|
| 第二個模型的 dev greedy | 48.4% | 61.3% |
| 合併後的 dev 投票 | 77.4% | 77.4% |
| 相對 version 1 改變的 test 答案 | 29 題 | 60 題 |
| Public LB | 0.8300（沒有變化） | **0.8500** |

兩者在 dev 上的結果完全相同，public 分數卻不同：弱的 1.5B 改變的答案有對有錯、淨效果為零；9B 改變的答案淨效果為正。我也用已存的候選答案離線模擬了不同的投票權重（第二個模型每票權重 1、0.5，或只在 7B 平手時決勝），它們在 dev 上的結果都一樣，只差在改變多少 test 答案。這說明兩件事：第二個模型要夠強才值得加入投票；以及只有 31 題、而且題目敘述比 test 模糊的 dev，無法預測這類改動在 test 上的效果。

**(7) 用更大的評估集選第二個模型（version 21）**：因為 dev 太小，我把評估集擴大為 131 題：dev 31 題，加上 `train.jsonl` 中沒被當作 few-shot 範例的 100 題（這些題目有 assert，可以評分；系統只把 `train.jsonl` 的 3 題當範例，其他題目不會出現在 prompt 中）。每個候選模型用與最終系統相同的 prompt、取樣與投票流程產生答案，再用已存的候選答案離線模擬不同的組合：

| 組合（131 題） | Dev /31 | 其他 100 題 | 合計 /131 | Public LB |
|---|---:|---:|---:|---:|
| version 3：Coder-7B + Qwen3.5-9B | 24 | 74 | 98 | 0.8500 |
| Seed-Coder-8B 單獨 | 25 | 77 | 102 | – |
| **version 21：Seed-Coder-8B + Coder-7B** | **26** | **82** | **108** | **0.8950** |

（模擬的 dev 為 26/31，實際執行 notebook 時是 25/31，差 1 題來自取樣的隨機性。）131 題上的進步（+10 題）正確預測了 public LB 的進步（+0.045）。相反地，之前一個只在 dev 上「看起來不變」、但會改動 version 3 低共識答案的版本，public LB 反而降到 0.8300。這表示在評估集很小的時候，擴大評估集（即使只是用訓練資料中沒用到的題目）比只看 dev 可靠得多。

**(8) 7B 與 Seed-Coder 的比較**：Seed-Coder 的單一答案品質明顯較高（dev pass@1 69.9% vs 61.7%），也比較穩：test 上執行失敗的候選只有 6.2%，7B 為 8.9%。在 dev 上，7B 的 9 個候選能解出的 25 題 Seed-Coder 也都能解出，Seed-Coder 還多解出 2 題（MBPP/572、580）。在 test 上，兩個模型各自投票的答案有 505/600 題相同；version 21 與 version 3 的提交檔有 57/600 題不同。另外，7B 換成 transformers 5.17 後的投票結果與 version 1（transformers 4.47）的提交檔 600 題完全相同，顯示整個流程可以重現。

5. Generative AI Usage Statement

Answer:

本作業使用 Claude（Anthropic）協助以下工作：

- **主 notebook**：改用 Qwen2.5-Coder-7B-Instruct，以及「取樣 + 執行投票」的程式碼（已在程式碼註解中標註）。
- **最終版本（本 notebook，version 21）與其他版本**：version 1–21 的程式碼，包含 few-shot 範例、temperature 設定、兩模型流程（version 3 的 Qwen3.5-9B、version 21 的 Seed-Coder-8B）、prompt tuning 小模型（version 2）、規則檢查與時間保護（已在各 notebook 的程式碼註解中標註），以及在本機執行並產生提交檔、離線分析不同的投票方式與 131 題的模型比較。
- **報告實驗**：`report_experiments/` 中 7 個 notebook 的實驗設計與程式碼，包含訓練迴圈、prefix tuning 初始化、評估與 decoding 實驗（已在各 notebook 開頭的程式碼註解中標註）。
- **執行與整理**：協助在本機兩張 GPU 上排程執行實驗、整理結果，並協助撰寫本報告的初稿。

報告中的所有數字均來自實際執行的結果（`report_experiments/runs/`）。