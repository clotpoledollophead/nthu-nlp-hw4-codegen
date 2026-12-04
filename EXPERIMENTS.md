# 實驗紀錄（NLP HW4 Code Generation）

本檔案記錄這個 repo 裡**每一個**實驗，包括已完成、執行中、放棄的實驗，以及之後的新實驗。

- dev 只有 31 題（1 題 ≈ 3.2 個百分點），1–2 題的差距視為雜訊。
- 「本機」指兩張 RTX 3090（bf16）；Kaggle 上是兩張 T4（fp16／fp32）。
- 所有生成的程式碼都在 wasi-python 沙箱中執行。

## 總覽

| ID | 日期 | 實驗 | 模型 | Dev（greedy → 投票） | Public LB | 狀態 |
|---|---|---|---|---|---|---|
| E00 | – | 主 notebook 原始設定（zero-shot、T=0.7） | Coder-7B | 未評估 | 未提交 | 未執行 |
| E01 | 2026-12-01 | Exp2 zero-shot | Coder-1.5B | 51.6% | – | 完成 |
| E02 | 2026-12-01 | Exp2 few-shot（0/隨機 3/檢索 1、3、5） | Coder-1.5B | 最佳：隨機 3 = 61.3% | – | 完成 |
| E03 | 2026-12-01 | Exp2 LoRA | Coder-1.5B | 最佳 epoch = 0（未訓練）51.6% | – | 完成 |
| E04 | 2026-12-01 | Exp2 prompt tuning | Coder-1.5B | 最佳 epoch 1 = 51.6% | – | 完成 |
| E05 | 2026-12-01 | Exp2 prefix tuning | Coder-1.5B | 最佳 epoch 1 = 48.4% | – | 完成 |
| E06 | 2026-12-01 | Exp3 beam search | Coder-1.5B | 最佳：beam 8 = 64.5% | – | 完成 |
| E07 | 2026-12-01 | Exp3 temperature | Coder-1.5B | 最佳：T=1.0 投票 = 71.0% | – | 完成 |
| E08 | 2026-12-01 | 兩模型：Coder-7B + Qwen3.5-9B | – | – | – | 放棄（未執行） |
| E09 | 2026-12-01 | **Version 1**：few-shot + T=1.0 | Coder-7B | 67.7% → **74.2%** | **0.8300** | 完成 |
| E10 | 2026-12-01 | Version 2：V1 + prompt-tuned Coder-1.5B | Coder-7B + 1.5B | 67.7% → **77.4%**（合併） | 0.8300（與 V1 相同） | 完成 |
| E11 | 2026-12-01 | Version 3：V1 + Qwen3.5-9B（取代 1.5B） | Coder-7B + Qwen3.5-9B | 67.7% → **77.4%**（合併） | **0.8500**（並列最佳） | 完成 |
| E12 | 2026-12-01 | Version 4：V3，但 9B 改用 T=1.0、關閉 top-p／top-k | Coder-7B + Qwen3.5-9B | 67.7% → 74.2%（合併） | **0.8500**（並列最佳） | 完成 |
| E13 | 2026-12-01 | Version 5：V3，但 prompt 加入呼叫參數 | Coder-7B + Qwen3.5-9B | 74.2% → **77.4%**（合併） | 0.8450 | 完成 |
| E14 | 2026-12-01 | Version 6：用 V5 補救 V3 的低共識題目 | Coder-7B + Qwen3.5-9B | V3 投票 77.4% → V6 **77.4%** | 待填 | 本機重現完成 |
| E15 | 2026-12-02 | Version 7：encoder–decoder 修補候選程式 | Coder-7B + Qwen3.5-9B + CodeT5+ 220M | V3 投票 77.4% → V7 **77.4%** | 待填 | 本機完成 |
| E16 | 2026-12-02 | Version 8：用 DeepSeek-Coder 替換 9B | Coder-7B + DeepSeek-Coder 6.7B | 67.7% → 74.2%（合併） | 0.8000 | 完成 |
| E17 | 2026-12-02 | Version 9：用 Granite Code 替換 9B | Coder-7B + Granite 8B Code | 67.7% → 77.4%（合併） | 0.8100 | 完成 |
| E18 | 2026-12-02 | Version 10：Granite 生成，CodeT5+ 檢查與重排 | Granite 8B Code + CodeT5+ 220M | Granite 投票 61.3% → 67.7%（重排） | 待填 | 本機完成 |
| E19 | 2026-12-02 | Version 11：對 V3 低共識題目加算並重排 | Coder-7B + Qwen3.5-9B + DeepSeek-Coder 6.7B | V3 投票 77.4% → V11 77.4% | 0.8300 | 完成 |
| E20 | 2026-12-02 | Version 12：原始 prompt 與回傳規格 prompt 的 A/B 比較 | Coder-7B | 投票 23/31 → 21/31 | — | 本機評估完成 |
| E21 | 2026-12-02 | Version 13：在 V3 上加 GLM-4-9B | Coder-7B + Qwen3.5-9B + GLM-4-9B | V3 投票 24/31 → 24/31 | — | 本機評估完成 |
| E22 | 2026-12-02 | Version 14：SmolLM2 用 LoRA 學習重排 V3 候選 | Coder-7B + Qwen3.5-9B + SmolLM2-1.7B | V3 投票 24/31 → 19/31 | — | 本機評估完成 |
| E23 | 2026-12-02 | Version 15：用生成的測試重排固定候選 | Coder-7B + Qwen3.5-9B + DeepSeek-Coder 6.7B | 普通投票 24/31 → 24/31 | — | 本機評估完成 |
| E24 | 2026-12-02 | Version 16：小型程式模型 LoRA | Maincoder-1B + Qwen2.5-Coder-1.5B | 最佳單模型 22/31（凍結 Maincoder），兩個 LoRA 合併 20/31 | — | 本機評估完成 |
| E25 | 2026-12-02 | Version 17：凍結 Maincoder 修補 V3 候選 | Coder-7B + Qwen3.5-9B + Maincoder-1B | V3 投票 24/31 → 24/31 | — | 本機評估完成 |
| E26 | 2026-12-02 | Version 18：三個 Coder-7B 替代模型 | 固定 Qwen3.5-9B，分別搭配 TwIL、Nimbus 和 Stable-DiffCoder | 最佳替代組 dev 22/31，V3 24/31 | — | 本機評估完成 |
| E27 | 2026-12-02 | Version 19：檢索 3 或 6 個 in-context 範例 | V3 兩個 Qwen，另測 V15 加 DeepSeek | 6 個範例 dev 24/31，保留題 14/20 | — | 本機評估完成 |
| E28 | 2026-12-02 | Version 20：合併 V3／V4／V5 候選投票（離線） | Coder-7B + Qwen3.5-9B | V3 投票 24/31 → 23/31 | 未提交 | 離線評估完成 |
| E29 | 2026-12-03 | 2B 以下程式模型 benchmark（131 題 MBPP） | 6 個凍結小模型 | 最佳：Yi-Coder-1.5B 投票 81/131 | — | 完成 |
| E30 | 2026-12-03 | RLVR：GRPO + LoRA（以 assert 為獎勵） | Qwen2.5-Coder-1.5B（另跑 Yi-Coder、OpenCoder） | Qwen dev pass@1 31.9% → 62.7%；Yi 52.0% → 63.1%（保留題 46.1% → 50.6%）；投票持平 | — | 完成 |
| E31 | 2026-12-03 | RLVR 改用 pass@k／unlikeliness 獎勵 | Qwen2.5-Coder-1.5B | unlikeliness 保留題覆蓋 12 → 15（E30 為 10），pass@1 較低 | — | 完成 |
| E32 | 2026-12-03 | 最佳小模型純推論（無微調） | Yi-Coder-1.5B-Chat | Dev greedy 20/31 → 投票 22/31 | 待填 | 完成 |
| E33 | 2026-12-03 | LoRA SFT：參考解 vs 自產正確解（RFT） | Yi-Coder-1.5B-Chat | 參考解：pass@1 下降；RFT epoch 2 投票 dev 22 → 23、保留題 11 → 13 | — | 完成 |
| E34 | 2026-12-03 | 公開 ≤10B 程式微調模型：Seed-Coder-8B、AceCoder-7B | Seed-Coder 單獨；離線與 V3 模型組合 | Seed-Coder 投票 102/131（dev 25/31）；Seed + Coder-7B 108/131 vs V3 98/131；AceCoder 93/131 | — | 完成 |
| E35 | 2026-12-03 | 公開 1.5B 程式微調模型 | VerlTool AceCoder-GRPO-1.5B、dmaheshwar22 SFT | VerlTool 投票 92/131（≤2B 最佳）；SFT 74/131 | — | 完成 |
| E36 | 2026-12-03 | **Version 21**：Coder-7B + Seed-Coder-8B | Seed-Coder-8B + Coder-7B | Dev 24/31 → **25/31**；Test 與 V3 不同 57/600 | **0.8950**（最佳） | 完成 |
| E37 | 2026-12-03 | Seed-Coder 的其他搭檔與取樣變化 | Yi-Coder-9B、OpenCoder-8B、Qwen3-8B、NextCoder-7B；Seed T/seed/prompt 變化 | 都沒有超過 V21 的 108/131；Seed T=0.7 + 7B 為 107 | — | 完成 |
| E38 | 2026-12-03 | Version 22：V21 的 Seed-Coder 改 T=0.7、top-p 0.95 | Seed-Coder-8B + Coder-7B | Dev 25/31（同 V21）；Test 與 V21 不同 27/600；離線預估 107/131 | 0.8700 | 不採用（V21 0.8950） |
| E39 | 2026-12-03 | GLM-4-9B 當 Seed-Coder 的搭檔 | GLM-4-9B-0414（T=1.0／T=0.7） | GLM 單獨 93/131；Seed + GLM 102/131（V21 108） | — | 完成 |
| E40 | 2026-12-04 | Seed-Coder 的 hard prompt 搜尋 | 6 種 system prompt、5 種 few-shot 設定 | 沒有變體在 + Coder-7B 時超過原 prompt（訓練題 77/92） | — | 完成 |
| E41 | 2026-12-04 | 其他主模型／搭檔候選；無 Seed 的備案 | DPO／MBPP Coder-7B、CodeQwen1.5、Granite 4.1、Gemma-4-E4B、Ministral-3、Seed-Coder-Reasoning；Yi-Coder-9B + Coder-7B | 最佳搭檔 seed+MBPP-7B 106、最佳替代主模型 Yi-9B+7B 103，皆低於 V21 108；Reasoning 太慢 | — | 不採用 |
| E42 | 2026-12-04 | V21 候選的重新排序：log-prob 與輸出預測 | Seed-Coder-8B + Coder-7B（不加模型） | log-prob 全部 ≤108；兩模型輸出預測 μ=2 為 111/131（train 85、dev 26），μ 1–5 皆 ≥109 | — | → V23 |
| E43 | 2026-12-04 | V21 加第三個投票模型（全權重、0.5、0.25、只決勝） | Seed + 7B + 11 個候選之一 | 全權重 100–106；最佳 109（Granite 4.1 或 Yi-9B，0.25 權重） | — | 不採用 |
| E44 | 2026-12-04 | 推論時協作：兩模型互相審查（交叉檢查） | Seed-Coder-8B + Coder-7B 當裁判 | 二選一正確率 64–75%；最佳 109/131（+1） | — | 不採用 |
| E45 | 2026-12-04 | Version 23：V21 + 輸出預測投票（E42） | Seed-Coder-8B + Coder-7B（只推論） | Dev 25 → **26/31**；Test 與 V21 不同 32/600；本機 1.00 h | 待填 | 完成 |

**目前的正式繳交檔**：`NLP_HW4_NTHU_115065538.ipynb` = version 3 的程式碼 + 報告（2026-12-01 整理）。原本的主 notebook 改名為 `NLP_HW4_NTHU_115065538-0.ipynb`。如果之後的版本分數更高，要記得更新這個檔案和報告。

---

## E00：主 notebook 原始設定

- **檔案**：`NLP_HW4_NTHU_115065538-0.ipynb`（原本的主 notebook，2026-12-01 改名）
- **設定**：Qwen2.5-Coder-7B-Instruct、zero-shot、1 greedy + 8 取樣（T=0.7、top-p 0.95）、執行投票。
- **狀態**：從未執行。因此沒有 7B 的對照組，無法直接證明 E09 的調整在 7B 上有幫助。
- **之後可做**：在本機跑一次（模型已下載，約 35 分鐘），上傳後與 E09 比較。

## E01–E07：報告實驗（report_experiments/）

- **共同設定**：Qwen2.5-Coder-1.5B-Instruct、相同 system prompt／擷取／沙箱／評分程式、seed 2026、本機 bf16。
- **Notebook**：`report_experiments/NLP_HW4_NTHU_115065538_report-<exp>.ipynb`（commit `0b7f3ce`）
- **結果**：`report_experiments/runs/<exp>/`（commit `c532090`），包含帶輸出的 notebook、`results_*.json`、每題 dev 紀錄、`submission.csv`。
- **執行**：tmux `hw4`，GPU 0、1 各一個佇列，11:37–12:03。

### E01 zero-shot

- greedy：**51.6%**（16/31）。這是 E02–E07 的基準。
- 失敗的 15 題中，12 題答案錯誤、3 題執行時當機（例如漏了 `from functools import reduce`）。

### E02 few-shot

| 設定 | 平均 prompt 長度 | Dev |
|---|---|---|
| 0-shot | 82 tokens | 51.6% |
| 隨機 3 例 | 381 | **61.3%** |
| 檢索 1 例 | 168 | 58.1% |
| 檢索 3 例 | 334 | 54.8% |
| 檢索 5 例 | 513 | 48.4% |

- 檢索方式：以字詞的 Jaccard 相似度挑選，不使用其他模型。範例越多，表現越差。
- **結論**：隨機 3 例最好，E09 採用了這個設定。

### E03 LoRA

- 設定：q/v proj、r=8、α=16、dropout 0.05、lr 2e-4、3 epochs、有效 batch 8，可訓練參數 1.09M。
- Dev：epoch 0 51.6% → epoch 1 48.4% → epoch 2 45.2% → epoch 3 48.4%；train loss 0.62 → 0.48。
- **結論**：訓練沒有幫助。最佳 epoch 是未訓練的 epoch 0，所以它的提交檔與 E01 完全相同。

### E04 prompt tuning

- 設定：20 個 virtual tokens，以 system prompt 的文字初始化；lr 3e-3、3 epochs，可訓練參數 30.7K。
- Dev：epoch 0 48.4% → epoch 1 **51.6%** → epoch 2 45.2% → epoch 3 38.7%；epoch 1 的 train loss 為 0.5907。
- **結論**：在所有微調方法中最好（epoch 1），但只與基準持平，之後就過擬合。E10 採用 epoch 1 的設定。

### E05 prefix tuning

- 設定：20 tokens、lr 3e-3、3 epochs，可訓練參數 287K。
- PEFT 預設的隨機初始化：**0%**，輸出完全是亂碼。
- 改用 system prompt 前 20 個 token 的 KV activation 初始化（參考 Li & Liang 2021）後：epoch 0 48.4% → epoch 1 48.4% → epoch 2 45.2% → epoch 3 45.2%。
- **結論**：初始化非常關鍵；訓練仍然沒有帶來提升。

### E06 beam search

| 設定 | Top-1 | pass@8 | 投票 | 時間（31 題） |
|---|---|---|---|---|
| greedy | 51.6% | – | – | 3.8 s |
| beam 2 | 61.3% | – | – | 8.0 s |
| beam 4 | 61.3% | – | – | 12.9 s |
| beam 8 | **64.5%** | – | – | 21.3 s |
| beam 8 回傳 8 個並投票 | 64.5% | 80.6% | 64.5% | 24.4 s |

- **結論**：beam search 能提升 top-1，但 beam 之間缺乏多樣性，所以投票沒有幫助。最終系統沒有採用。

### E07 temperature

8 個取樣，關閉 top-p 與 top-k：

| T | pass@1 | pass@8 | 8 個取樣投票 | greedy + 8 投票 |
|---|---|---|---|---|
| 0（greedy） | 51.6% | – | – | – |
| 0.2 | 53.2% | 67.7% | 58.1% | 54.8% |
| 0.4 | 54.0% | 71.0% | 61.3% | 54.8% |
| 0.6 | 53.2% | 80.6% | 61.3% | 61.3% |
| 0.8 | 45.6% | 74.2% | 51.6% | 58.1% |
| 1.0 | 49.6% | 77.4% | **71.0%** | **71.0%** |
| 1.2 | 35.1% | 77.4% | 64.5% | 58.1% |
| 0.7、top-p 0.95 | 52.8% | 80.6% | 64.5% | 61.3% |

- **結論**：T=1.0 投票後最好，E09 採用了這個設定。所有實驗（E01–E07）的候選合起來，31 題中有 27 題至少被答對一次（上限約 87%）。

## E08：Coder-7B + Qwen3.5-9B（放棄）

- **構想**：兩個模型都只做推論，依序載入後跨模型投票。Qwen3.5-9B 共 9.65B 參數（含 vision encoder），只載入文字部分；需要 transformers 5.17。
- **測試**：只用小模型（Coder-1.5B + Qwen3.5-0.8B）做過 smoke test，通過。
- **放棄原因**：改為只用 Coder-7B（使用者決定）。另外，Qwen3.5 的 linear attention 在 T4 上沒有加速 kernel，速度太慢，有超過 Kaggle 時間限制的風險。

## E09：Version 1（few-shot + T=1.0）

- **檔案**：`NLP_HW4_NTHU_115065538-1.ipynb`；結果在 `outputs-1/`（commit `8482b96`）
- **設定**：Coder-7B-Instruct 只做推論；3 個隨機 few-shot 範例（seed 2026：MBPP/623、728、757）；1 greedy + 8 取樣（T=1.0，關閉 top-p 與 top-k）；執行投票，平手時 greedy 優先；超過 10.5 小時只產生 greedy，超過 11.3 小時停止生成。
- **執行**：本機，tmux `hw4-v1`，2026-12-01 12:54–13:28（0.57 小時，不含模型下載）。
- **結果**：
  - Dev：greedy **67.7%**（21/31）→ 投票後 **74.2%**（23/31）
  - Test：所有候選都失敗的題數 5/600；投票改變 greedy 答案 62/600
  - **Public LB 0.8300**；Private LB 待填

## E10：Version 2（V1 + prompt-tuned Coder-1.5B）

- **檔案**：`NLP_HW4_NTHU_115065538-2.ipynb`；結果在 `outputs-2/`
- **設定**：
  - 7B 與 E09 相同（9 個候選）。
  - 加上 Coder-1.5B-Instruct，在 notebook 內做 prompt tuning，設定與 E04 epoch 1 相同：20 tokens、文字初始化、lr 3e-3、以 3 epochs 規劃 schedule、只訓練 1 epoch。smoke test 的 train loss 0.5907，與 E04 相同。
  - 小模型使用 zero-shot prompt，1 greedy + 4 取樣（T=1.0），共 5 個候選。
  - 候選順序：7B greedy、小模型 greedy、7B 取樣、小模型取樣。
- **規則**：微調的是 1.5B（< 2B）；7B 只做推論（< 10B）；共 2 個模型。
- **執行**：本機，tmux `hw4-v2`，2026-12-01 13:55–14:31（共 0.61 小時：7B 30.2 分鐘，小模型訓練加生成 5.3 分鐘）。
- **結果**：

  | Dev 設定 | 準確率 |
  |---|---|
  | 7B greedy | 67.7%（21/31） |
  | 7B 投票（= version 1） | 74.2%（23/31） |
  | 小模型 greedy | 48.4%（15/31） |
  | 小模型投票（greedy + 4） | 61.3%（19/31） |
  | **合併投票（version 2）** | **77.4%（24/31）** |

  - Test：所有候選都失敗的題數 **1/600**（V1 為 5/600）；投票改變 7B greedy 答案 81/600；加入小模型後，相對於 V1 改變答案的題數 **29/600**。
  - 7B 部分的 dev 結果與 E09 完全相同，顯示結果可重現。
  - 小模型 greedy 為 48.4%，比 E04 epoch 1 的 51.6% 少 1 題。train loss 相同（0.5907），差異可能來自生成時的 batch／padding 不同。
  - **Public LB 0.8300**，與 V1 完全相同；Private LB 待填。
- **結論**：加入 prompt-tuned 小模型**沒有提升** public 分數。dev 上多答對的 1 題屬於雜訊，test 上改變的 29 題答案在 public 部分淨效果為零（可能有改對也有改錯，或改變的題目落在 private 部分）。小模型本身只有 48.4%，作為投票者太弱。
- **錯誤分析**（V2 的 dev 錯題）：7 題中只有 1 題（MBPP/560）是有候選答對、但投票選錯；6 題是 14 個候選全部答錯，多為題意模糊或 MBPP 慣例（574 的 π≈3.1415、590 的 cmath、572 的「只保留出現一次」）。因此瓶頸在「生成」而非「選擇」。另外，test 中有 108 題的勝出答案只拿到 ≤ 5/14 票。
- **離線投票模擬**（用已存的候選，不重新生成）：

  | 投票方式 | Dev（/31） | 相對 V1 改變的 test 答案 |
  |---|---|---|
  | 只用 7B（= V1） | 23 | – |
  | 小模型每票權重 1（= V2） | 24 | 30 |
  | 小模型每票權重 0.5 | 24 | 20 |
  | 小模型只在 7B 平手時決勝 | 24 | 12 |

  dev 上 V1 → V2 只有 1 題改變（MBPP/597，錯 → 對）。三種加權方式的 dev 結果都一樣，但權重越低，test 上改變的答案越少，風險也越小。
- **檢討**：
  1. 「訓練過的最佳設定」不等於「最好的投票者」。E04 的 prompt tuning 最多只與未訓練持平；同一個 1.5B 不訓練、只用 few-shot（E02 隨機 3 例）有 61.3%，遠高於 V2 中 prompt-tuned 小模型的 48.4%。
  2. 弱模型和 7B 有相同的投票權重，改變了 30 題答案，但在 public 部分淨效果為零。
  3. 7B 的候選在 V1 已經有存檔，應該只生成小模型的候選（約 5 分鐘），再離線模擬各種組合，而不是整個重跑（約 35 分鐘）。
  4. dev 只有 31 題，偵測不到 ±1 題的效果。
- **後續方向**：把 test inputs 放進 prompt；只對沒把握的題目加強取樣；換成更強的投票模型（→ E11）；用 train + dev（約 130 題）評估以降低雜訊；新的組合先用已存的候選離線模擬。

## E11：Version 3（V1 + Qwen3.5-9B）

- **檔案**：`NLP_HW4_NTHU_115065538-3.ipynb`；結果在 `outputs-3/`
- **動機**：E10 的 1.5B 小模型太弱（dev greedy 48.4%），LB 沒有提升；而錯誤分析顯示瓶頸在生成。因此改用更強的第二個模型。
- **設定**：
  - Coder-7B 與 E09 相同：3 個 few-shot 範例，1 greedy + 8 取樣（T=1.0，關閉 top-p 與 top-k）。
  - Qwen3.5-9B：同樣 3 個 few-shot 範例，non-thinking 模式，1 greedy + 8 取樣（Qwen 建議值：T=0.7、top-p 0.8、top-k 20）。只載入文字部分。
  - 每題 18 個候選一起投票；dev 上 greedy 準確率較高的模型放在前面（平手時 7B 優先）。
  - 需要 transformers 5.17（Qwen3.5 架構），本機環境為 `.venv5/`。
- **規則**：兩個模型都只做推論（< 10B，notebook 內有檢查），共 2 個模型，沒有訓練。
- **執行**：本機，tmux `hw4-v3`，2026-12-01 14:59–16:28（共 1.49 小時：7B 30.2 分鐘，9B 57.9 分鐘）。smoke test（Coder-1.5B + Qwen3.5-0.8B 代替）已通過。
- **風險**：Qwen3.5 有 3/4 的層是 linear attention，沒有安裝加速 kernel 時會用 PyTorch 參考實作。本機上 9B 的速度約為 7B 的一半；在 Kaggle T4 上可能接近時間上限，屆時會依時間保護減少取樣數。
- **結果（notebook 輸出）**：

  | Dev 設定 | 準確率 |
  |---|---|
  | 7B greedy | 67.7%（21/31） |
  | 7B 投票（= V1） | 74.2%（23/31） |
  | 9B greedy | 61.3%（19/31） |
  | 9B 投票 | 67.7%（21/31） |
  | **合併投票（V3，7B 優先）** | **77.4%（24/31）** |

  - 9B 實際載入 8.95B 參數（只有文字部分）。
  - Test：所有候選都失敗的題數 2/600；投票改變第一個 greedy 答案 99/600；**相對 V1 改變答案 60/600**。
  - 7B 在 transformers 5.17 下的投票結果與 V1 的提交檔 600/600 完全相同（可重現）。
- **7B vs 9B 比較**（離線分析）：

  | 指標 | Coder-7B | Qwen3.5-9B |
  |---|---|---|
  | Dev greedy | 21/31 | 19/31 |
  | Dev 投票 | 23/31 | 21/31 |
  | Dev pass@1（單一候選） | 61.6% | 62.7% |
  | Dev 9 個候選中至少 1 個對 | **25/31** | 22/31 |
  | 執行失敗的候選（test） | 8.9% | **4.4%** |
  | Test 中所有候選都失敗 | 5 | 8 |
  | 平均答案長度（字元） | 154 | 182 |
  | 生成時間 | 30.2 分 | 57.9 分 |

  - 互補程度（dev）：兩者都能解 22 題；只有 7B 能解 3 題（MBPP/560、581、596）；**只有 9B 能解 0 題**；兩者都不能解 6 題。
  - Test：7B 與 9B 各自投票的答案在 477/600 題相同（79.5%）。
  - 投票權重模擬（相對 7B 單獨的 test 改變題數）：9B 權重 1 為 61、權重 0.5 為 40、只在平手時決勝為 12。四種方式在 dev 上結果相同。這個模擬用「輸出相同即視為同樣對錯」來判斷，比 notebook 多算 1 題，只適合用來比較相對差異。
- **Public LB 0.8500**，比 V1／V2 的 0.8300 高 0.02；Private LB 待填。
- **結論**：加入 9B **有效**，V3 與 V4 並列目前最高 public 分數。9B 單一答案的品質與 7B 相近，而且執行失敗率只有一半；它的取樣多樣性較低（T=0.7、top-k 20），9 個候選的覆蓋率比 7B 低，在 dev 上也沒有解出 7B 解不出的題目。但在 test 上，它改變的 60 題答案淨效果為正。這說明 dev（31 題、題目敘述較模糊）無法反映 9B 在 test 上的貢獻，和 E10 的 1.5B 小模型（淨效果為零）形成對比：第二個模型要夠強才有幫助。
- **後續方向**：讓 9B 也用 T=1.0、關閉 top-k 以提高多樣性；如果 LB 沒有提升，改用權重 0.5 或只在平手時決勝。這兩者都可以用已存的候選離線完成（調整取樣參數則需要重新生成 9B 的部分）。

## E12：Version 4（V3，9B 改用 T=1.0）

- **檔案**：`NLP_HW4_NTHU_115065538-4.ipynb`；結果在 `outputs-4/`
- **動機**：E11 中 9B 的候選多樣性較低（9 個候選中至少 1 個對：22 vs 7B 的 25 題）。報告實驗 3 顯示提高溫度可以增加多樣性，投票則能把多樣性轉成準確率。
- **設定**：與 V3 只差一處：Qwen3.5-9B 改用 T=1.0、top-p 1.0、top-k 0（與 7B 相同）。
- **規則**：與 V3 相同（兩個模型都只做推論、共 2 個）。
- 本機透過 tmux `hw4-v45` 於 2026-12-01 16:42–17:54 執行。用 `HW4_REUSE_RAW` 沿用 `outputs-3/` 的 7B 候選，9B 重新生成耗時 71.4 分鐘。
- **Dev** 的 7B greedy → 投票為 21/31 → 23/31，9B 為 19/31 → 22/31。合併為 **23/31（74.2%）**，比 V3 少答對 MBPP/581。
- **Test** 有 2/600 題輸出為空，27/600 題的輸出與 V3 不同。9B 的候選執行失敗率從 239/5,400（4.4%）升到 399/5,400（7.4%），生成時間從 57.9 增至 71.4 分鐘。
- **Public LB 0.8500**，與 V3 同分。Private LB 待填。[Kaggle 提交紀錄](https://www.kaggle.com/competitions/nthu-nlp-2026-assignment-4-code-generation/submissions)
- 較高溫的取樣讓 9B 單獨投票在 dev 多答對一題，但合併投票的 dev 少一題，public 分數持平。V3 同分且 9B 生成較快，仍採用 V3。

## E13：Version 5（V3，prompt 加入呼叫參數）

- **檔案**：`NLP_HW4_NTHU_115065538-5.ipynb`；結果在 `outputs-5/`
- **動機**：錯誤分析顯示瓶頸在「生成不出正確答案」，常見原因是誤解參數型別或題意。
- **設定**：與 V3 只差一處：每個 prompt（包括 3 個 few-shot 範例）在題目後面加上「The function will be called like this:」以及最多 5 個呼叫範例，例如 `extract_singly([(3, 4, 5), (4, 5, 7), (1, 4)])`。test 題用提供的 test inputs，dev 和範例用 assert 中的呼叫參數；**不顯示期望值**。每個呼叫最多 300 字元。平均每題 prompt 多約 160 字元。9B 維持 V3 的取樣設定（T=0.7、top-p 0.8、top-k 20）。
- **規則**：test inputs 是競賽提供的資料，不算外部資料；兩個模型都只做推論、共 2 個。
- 本機透過 tmux `hw4-v45` 於 2026-12-01 17:54–19:45 執行。7B 生成耗時 42.9 分鐘，9B 耗時 66.4 分鐘。
- **Dev** 的 7B greedy → 投票為 23/31 → 24/31，9B 為 20/31 → 22/31。合併為 **24/31（77.4%）**。相對 V3，答對 MBPP/560、580，答錯 MBPP/578、581。
- **Test** 的 600 題都有輸出，53/600 題的輸出與 V3 不同。兩個模型合計的候選執行失敗率從 V3 的 720/10,800（6.7%）降至 426/10,800（3.9%）。
- **Public LB 0.8450**，比 V3／V4 低 0.0050。Private LB 待填。[Kaggle 提交紀錄](https://www.kaggle.com/competitions/nthu-nlp-2026-assignment-4-code-generation/submissions)
- 呼叫範例提升了候選的執行成功率，7B 單獨投票在 dev 也多答對一題。合併的 dev 總分持平，public 分數略降。執行成功衡量的是候選能否產生輸出，答案正確性由評分結果衡量。

## E14：Version 6（V3 加上 V5 補救）

- Notebook 為 [NLP_HW4_NTHU_115065538-6.ipynb](NLP_HW4_NTHU_115065538-6.ipynb)，結果在 [outputs-6/](outputs-6/)。
- V3 產生有效輸出且兩個模型各自投票都支持時，採用 V3。其餘題目考慮 V5 的有效輸出，替換條件為 V3 輸出為空，或兩個 V5 模型各自投票都支持 V5 的合併結果。
- 本機用 V3／V5 的完整候選檔重跑兩次，產生位元組完全相同的 600 列 CSV。從模型權重生成並只重跑標記題目的流程已用小模型做兩題 smoke test。完整 test 結果來自候選檔重跑。
- **Dev 24/31（77.4%）**，逐題對錯與 V3 相同。Test 有 121/600 題標記為可重新投票，最後只改動 V5 相對 V3 改動的 53 題中的 11 題，包含補齊 V3 的兩個空輸出。
- **Public LB／Private LB 待填**。V5 的 public 總分只反映其 53 個改動的整體結果，V6 採用的 11 個改動仍需單獨評估。

### V3–V6 結果比較

| 版本 | Dev 合併投票 | Test 與 V3 不同 | 空輸出 | Public LB |
|---|---:|---:|---:|---:|
| V3 | 24/31 | 0 | 2 | **0.8500** |
| V4 | 23/31 | 27 | 2 | **0.8500** |
| V5 | 24/31 | 53 | 0 | 0.8450 |
| V6 | 24/31 | 11 | 0 | 待填 |

V4 和 V5 同時改動了 18 題，其中 11 題給出相同的新輸出。Public 同分或接近只反映總分，無法用來判定這些題目各自答對或答錯。V3 仍是正式繳交版本，V6 則提供可重現的局部改動供後續比較。

## E15：Version 7（CodeT5+ 修補器）

- 使用 [V7 notebook](NLP_HW4_NTHU_115065538-7.ipynb)，評估結果在 [results-7.json](outputs-7/results-7.json)，提交檔在 [submission-7.csv](outputs-7/submission-7.csv)。
- 兩個 Qwen 延用 V3 並只做推論。第三個模型是 222,882,048 參數的 encoder–decoder CodeT5+。排除 3 個固定 few-shot 範例後，將 100 題依題目分成 80 題訓練和 20 題保留。只用訓練題產生修補樣本，共取 50 題的 142 筆失敗候選，微調 5 epochs。訓練 loss 從 0.788 降至 0.081。
- 在 V3 輸出為空或兩個模型的獨立投票未共同支持 V3 輸出時，將兩個模型的候選送去修補。兩份不同候選的修補結果一致時才替換有效的 V3 輸出。若 V3 輸出為空，則採用第一份可執行的修補結果。
- **保留題 15/20 → 15/20，dev 24/31 → 24/31。** 兩組逐題對錯都相同，也都沒有原候選全錯、修補後首次出現正解的題目。
- **Test** 有 123/600 題嘗試修補，246 次修補中有 157 次產生完整輸出。最終有 6/600 題輸出與 V3 不同，空輸出維持 2/600。Public LB／Private LB 待填。
- 訓練 loss 下降，但保留題與 dev 都沒有觀察到修補收益。依目前結果維持 V3 作為正式繳交版本。

## E16–E17：Version 8 與 Version 9（替換第二個生成模型）

- 兩版都沿用 V3 的 7B 候選和三個 few-shot 範例。新模型使用各自的 chat template，取 1 個 greedy 和 8 個樣本。取樣設定為 T=0.7、top-p 0.8、top-k 20。兩個模型只做推論。
- V8 用 DeepSeek-Coder 6.7B Instruct，於 08:54:24–10:11:46 執行。DeepSeek 單獨 greedy → 投票為 19/31 → 21/31。找到 V3 候選皆未解出的 MBPP/580，但合併投票未採用該正解，並失去 MBPP/592。 [V8 notebook](NLP_HW4_NTHU_115065538-8.ipynb) · [V8 指標](outputs-8/results-8.json) · [V8 CSV](outputs-8/submission-8.csv)
- V9 用 Granite 8B Code Instruct 4K，於 09:00:15–09:52:47 執行。初次試跑發現模型會續寫下一輪問答，正式執行在 chat template 的下一個 `Question:` 標記處停止。Granite 單獨 greedy → 投票為 14/31 → 19/31。找到 V3 候選皆未解出的 MBPP/572，合併投票的逐題對錯與 V3 相同。 [V9 notebook](NLP_HW4_NTHU_115065538-9.ipynb) · [V9 指標](outputs-9/results-9.json) · [V9 CSV](outputs-9/submission-9.csv)

| 版本 | Dev 合併投票 | Dev 至少有一個候選通過 | Test 與 V3 不同 | 空輸出 | Public LB |
|---|---:|---:|---:|---:|---:|
| V3 | 24/31 | 25/31 | 0 | 2 | 0.8500 |
| V8 | 23/31 | 26/31 | 81 | 2 | 0.8000 |
| V9 | 24/31 | 26/31 | 73 | 3 | 0.8100 |

DeepSeek 和 Granite 分別帶來一份原本缺少的正解。兩份正解都只有一個候選支持，合併投票都選了其他輸出。

V8 的 public 分數比 V3 低 0.0500，V9 比 V3 低 0.0400。兩組替代模型均共用 V3 的 Coder-7B 候選，dev 各多一題有通過的候選，但最後的 public 分數都下降。結果支持保留 V3 的 9B 搭配。逐題 public 對錯與 private 分數仍待確認。若要衡量 CodeT5+ 重排的影響，可用同一批 Granite 候選比較單獨投票與 V10。 [Kaggle 提交紀錄](https://www.kaggle.com/competitions/nthu-nlp-2026-assignment-4-code-generation/submissions)

## E18：Version 10（Granite + CodeT5+ 檢查器）

- Granite 是唯一的生成模型。沿用 V9 的 Granite 候選，另外為 80 題訓練題和 20 題保留題生成候選。CodeT5+ 220M 用 78 題的 372 筆可執行候選訓練，包含 181 筆通過 asserts、191 筆未通過。5 epochs 的訓練 loss 從 0.793 降到 0.329。
- 檢查器讀題目、程式、呼叫參數和實際輸出，預測每份程式答對的機率。同一輸出下的不同程式取平均分。只在有多個有效輸出組時重排，同分用 Granite 原始票數決勝。
- **Dev 19/31 → 21/31**，改對 4 題（含 MBPP/572）、改錯 2 題。**保留題 10/20 → 8/20**，改錯 2 題。兩組的提升方向不一致。
- 09:53:04–10:03:24 執行。Test 有 323/600 題進入重排，其中 204 題換了輸出，最後有 6 題空輸出。Public LB／Private LB 待填。 [V10 notebook](NLP_HW4_NTHU_115065538-10.ipynb) · [V10 指標](outputs-10/results-10.json) · [V10 CSV](outputs-10/submission-10.csv)

## E19：Version 11（V3 低共識題目加算）

- 三個模型都只做推論。沿用 V3 的兩個候選池，僅對空輸出或兩個模型未共同支持 V3 答案的題目加算。每題新增 8 個 Coder-7B 樣本與 DeepSeek 的 1 個 greedy 和 8 個樣本。
- 沙箱執行後檢查題目明示的回傳型別和排序，並將各模型的候選票數按候選數正規化。替換符合要求的有效 V3 答案時，需至少兩個模型各自支持新答案，且加權分數更高。新答案需通過反轉呼叫順序並重跑一筆已提供輸入的一致性檢查。
- Dev 標記 6/31 題，保留題標記 4/20 題。原始投票、只改選擇規則、再加 7B、再加 DeepSeek 四組結果都相同，**dev 24/31，保留題 15/20**。新候選沒有讓任何原本缺少正解的題目首次通過。
- V3 在 dev 有 6 題的全部候選都未通過。路由只選到其中 2 題，另外 4 題是兩個模型同時支持錯誤輸出，包含 DeepSeek 曾在 V8 解出的 MBPP/580。
- Test 對 123/600 題加算。最終有 13 題的輸出值與 V3 不同，另有 2 題只改變布林與整數型別。空輸出由 2 題降到 1 題。11:00:40 完成並驗證 600 筆 CSV。
- **Public LB 0.8300**，比 V3 低 0.0200；Private LB 待填。V11 相對 V3 只改了 15 題，public 卻淨降 0.02，表示落在 public 部分的改動大多改錯。被改動的都是 V3 兩個模型沒有共同支持的題目，這次結果顯示在這些題目上用額外樣本、型別／排序規則和加權分數重選，表現不如 V3 原本的投票。其中 2 題只把布林改成整數或反過來；若評分會比較型別，這兩題可能也受影響。不採用。 [V11 notebook](NLP_HW4_NTHU_115065538-11.ipynb) · [V11 指標](outputs-11/results-11.json) · [V11 CSV](outputs-11/submission-11.csv)

## E20：Version 12（強調函式簽名與回傳規格）

- 用同一張 RTX 3090 重跑兩組 Coder-7B。模型權重、三個 few-shot 範例、題目內容、種子和取樣參數都相同。改動是讓 system prompt 強調函式簽名、回傳結構、輸出順序與邊界情況。原始 prompt 重現了 dev 和保留題所有舊候選。
- 2026-12-02 12:43:26–12:48:57 執行，在 20 題保留題及 31 題 dev 上比較。覆蓋率以至少一份候選通過該題全部 asserts 計算。 [V12 notebook](NLP_HW4_NTHU_115065538-12.ipynb) · [V12 指標](outputs-12/results-12.json)

| 資料集 | Greedy | 投票 | 候選覆蓋 |
|---|---:|---:|---:|
| 保留題 | 12/20 → 16/20 | 15/20 → 16/20 | 17/20 → 16/20 |
| Dev | 21/31 → 21/31 | 23/31 → 21/31 | 25/31 → 25/31 |

新 prompt 在保留題改對 MBPP/801、631，改錯 MBPP/735。Dev 的候選覆蓋逐題相同，投票卻失去 MBPP/592、596。兩個集合都沒有新增首次出現正解的題目，因此保留原始 prompt 作為多候選投票的預設。本次只評估有標準答案的題目。

## E21：Version 13（GLM 第三個生成模型）

- 保留 V3 的兩個 Qwen 候選池，對全部 20 題保留題與 31 題 dev 生成 GLM 候選。GLM 有 9,400,279,040 個參數，只做推論，使用同三個 few-shot 範例。每題取 1 個 greedy 和 8 個樣本（T=0.7、top-p 0.8、top-k 20）。
- GLM 單獨投票在 dev 為 **24/31**、保留題為 **11/20**。三模型投票的 dev 維持 **24/31**，保留題從 **15/20 降到 14/20**，失去 MBPP/802。
- 兩個集合的候選覆蓋都未改變，仍是 dev 25/31、保留題 17/20。GLM 未在兩個 Qwen 候選都未通過的題目上產生第一份正解。12:58:53–13:02:41 執行。 [V13 notebook](NLP_HW4_NTHU_115065538-13.ipynb) · [V13 指標](outputs-13/results-13.json)

## E22：Version 14（SmolLM2 檢查器）

- 固定 V3 候選池。SmolLM2-1.7B 讀題目、候選程式、提供的參數和實際輸出，預測候選是否正確，再依各輸出組的平均分重排。使用作業訓練題在 77 題取得 362 筆標籤（231 對、131 錯），以 rank-8 LoRA 訓練 3 epochs。全模型加 LoRA 為 1,712,949,248 參數，其中 1,572,864 可訓練。
- **Dev 24/31 → 19/31，保留題 15/20 → 8/20**。兩個集合各有 10 題改換輸出，沒有任何題目由錯變對。固定候選池的覆蓋維持 dev 25/31、保留題 17/20。12:58:26–13:00:06 執行。 [V14 notebook](NLP_HW4_NTHU_115065538-14.ipynb) · [V14 指標](outputs-14/results-14.json)

## E23：Version 15（生成測試來挑選候選）

- 使用固定的每題 27 份候選。兩個 Qwen 沿用 V3 dev 與 V7 的保留題原始輸出。DeepSeek 的 dev 候選沿用 V8，另為同 20 題保留題生成候選。
- 7B 只看題目來提議測試輸入及預期輸出。9B 只看題目與這些輸入，獨立預測輸出。至少兩個測試獲得一致預測，且候選有不同有效輸出時才執行測試。若原投票結果仍有程式通過所有測試，或所有程式都被排除，保留原投票。選擇完成後才用標準解核對生成測試並用 asserts 評分。
- 修正驗證器的解析，使原生 JSON 數字與布林值和引號包住的 Python literal 都可被讀取。重用原生成檔及相同門檻重跑評估。

| 資料集 | V3 投票 | 固定 27 份候選的普通投票 | 加入生成測試 | 實際執行測試的題數 |
|---|---:|---:|---:|---:|
| 保留題 | 15/20 | 16/20 | 16/20 | 3 |
| Dev | 24/31 | 24/31 | 24/31 | 12 |

- 179 筆可解析提案中有 69 筆預測一致。標準解核對後有 49 筆相符、9 筆輸出不同，另 11 筆輸入未能在標準解產生有效輸出。
- Dev 有 148 份通過提供的 asserts 的程式實際接受生成測試，其中 56 份遭排除。三題的已知正解全被排除，但整批候選也都未通過，系統因此回退。DeepSeek 為 MBPP/580 提供了第一份正解，兩個 Qwen 在這題沒有可採用的一致測試，投票仍未選中正解。
- 保留題的 +1 來自加入 DeepSeek 後的普通投票。生成測試只改動一題保留題的輸出，改動前後都不通過。13:31:58 完成，本次只評估有標準答案的題目。 [V15 notebook](NLP_HW4_NTHU_115065538-15.ipynb) · [V15 指標](outputs-15/results-15.json)

## E24：Version 16（小型程式模型 LoRA）

- 作業的 734 題都是 MBPP 短 Python 函式，常見主題是列表與 tuple、數值運算和字串。依同一份 MBPP+ 評估挑選 Maincoder-1B 和 Qwen2.5-Coder-1.5B-Instruct。該評估的三個小模型得分為 Maincoder 70.9%、Qwen 65.6%、DeepSeek-Coder 1.3B Instruct 62.2%。 [Maincode 評估表](https://maincode.com/models)
- 兩個模型各自在相同的 80 筆作業題目及參考解上以 rank-8 LoRA 訓練 2 epochs，學習率為 `1e-4`。每個模型加上 adapter 後都低於 2B 參數。使用原本的三個 few-shot 範例，與 20 題保留題和 31 題 dev 都不參與梯度更新。
- 凍結權重與 LoRA 組沿用同一套 prompt、取樣種子和執行投票規則。單模型每題 1 個 greedy 加 17 個樣本，雙模型各取前 9 個，維持每題 18 個候選。Maincoder 的停止清單加入原生 chat template 結束助手回覆所用的 token。候選覆蓋指同一題至少有一個候選通過全部 asserts。

| 設定 | Dev 投票 | 保留題投票 | Dev 候選覆蓋 | 保留題候選覆蓋 |
|---|---:|---:|---:|---:|
| Qwen，凍結 | 19/31 | 9/20 | 24/31 | 17/20 |
| Qwen，LoRA | 20/31 | 9/20 | 23/31 | 16/20 |
| Maincoder，凍結 | 22/31 | 11/20 | 24/31 | 14/20 |
| Maincoder，LoRA | 20/31 | 9/20 | 22/31 | 12/20 |
| 兩個凍結模型 | 22/31 | 10/20 | 24/31 | 17/20 |
| 兩個 LoRA 模型 | 20/31 | 10/20 | 23/31 | 16/20 |
| LoRA Qwen + 凍結 Maincoder | 22/31 | 10/20 | 24/31 | 18/20 |
| 凍結 Qwen + LoRA Maincoder | 20/31 | 11/20 | 24/31 | 16/20 |
| V3（歷史結果） | 24/31 | 15/20 | 25/31 | 17/20 |

- 凍結 Maincoder 的投票為 **33/51**，是本版最佳設定。兩個 LoRA 模型合併後由雙凍結組的 32/51 降至 30/51。LoRA Qwen 搭配凍結 Maincoder 時，保留題有 18 題出現正解，但只有 10 題選中正解。V3 的投票仍最高（39/51）。
- LoRA 後的參數量為 Maincoder 1,027,481,088（1,277,952 可訓練），Qwen 1,544,803,840（1,089,536 可訓練）。各張 RTX 3090 上的凍結模型跨 51 題生成耗時為 Maincoder 447 秒、Qwen 103 秒，含模型生成與解碼，未計入載入與評分。
- 本機兩張 RTX 3090 並行，13:41:59 開始，14:00:04 完成執行 notebook。此次評估只涵蓋 51 題有標準答案的題目。 [V16 notebook](NLP_HW4_NTHU_115065538-16.ipynb) · [執行後的 notebook](outputs-16/NLP_HW4_NTHU_115065538-16.ipynb) · [V16 指標](outputs-16/results-16.json)

## E25：Version 17（凍結 Maincoder 修補器）

- 保留 V3 的 dev 與 V7 的保留題候選。三個模型均只做推論。Maincoder-1B（1,026,203,136 參數）各自修補兩個生成模型的獨立票選結果，重複原始程式只修補一次。修補提示提供題目、候選程式、呼叫參數和已觀察輸出。WASI 執行產生的程式，期望值僅用於評分。
- 比較只在兩個模型意見不同或原答案執行失敗時考慮修補，以及所有題目都考慮修補。原答案有有效輸出時，兩次修補皆需執行成功且輸出一致，才可更換。兩種設定均維持 **dev 24/31、保留題 15/20**，沒有更換任何票選答案。
- 共 99 次修補，92 次成功執行。Dev 有 22/31 題、保留題有 15/20 題得到至少一個通過所有測試的修補，這 37 題的原票選答案均已答對。候選覆蓋仍為 dev 25/31、保留題 17/20。
- 本次在 CPU 上做修補，14:11:43–14:19:15 執行，共評估 51 題。 [V17 notebook](NLP_HW4_NTHU_115065538-17.ipynb) · [執行後的 notebook](outputs-17/NLP_HW4_NTHU_115065538-17.ipynb) · [V17 指標](outputs-17/results-17.json)

## E26：Version 18（替換 Coder-7B）

- 固定 Qwen3.5-9B 候選，分別以 TwIL-8B Verbose、Nimbus-9B v2.1 或 Stable-DiffCoder-8B-Instruct 取代 Coder-7B。每個生成模型使用相同三個固定範例，生成每題 9 個候選。TwIL 和 Nimbus 使用直接作答模式，Stable-DiffCoder 使用原生 block diffusion。
- 三個替代模型的完整 checkpoint 分別為 8.792B、9.410B、8.250B。每種組合分開評估。也測試使用凍結 Maincoder 在兩個生成模型不一致時修補，三種合計修補 72 次，票選分數與候選覆蓋均未變動。

| 與 Qwen3.5-9B 搭配的模型 | Dev 投票 | 保留題投票 | Dev 覆蓋 | 保留題覆蓋 |
|---|---:|---:|---:|---:|
| Coder-7B（V3） | 24/31 | 15/20 | 25/31 | 17/20 |
| TwIL-8B | 21/31 | 14/20 | 24/31 | 17/20 |
| Nimbus-9B | 21/31 | 15/20 | 25/31 | 15/20 |
| Stable-DiffCoder-8B | 22/31 | 14/20 | 23/31 | 16/20 |

- TwIL 和 Nimbus 各在一題 V3 全部候選都未通過的 dev 題產生第一份正解，分別為 MBPP/572、MBPP/574。兩組票選都維持錯誤。三種替代組合各自跨兩個集合的票選總分都低於 V3。14:59:42 完成，只評估有標準答案的題目。 [V18 notebook](NLP_HW4_NTHU_115065538-18.ipynb) · [V18 指標](outputs-18/results-18.json)

## E27：Version 19（檢索 in-context 範例數）

- 比較原始三個固定範例、BM25 檢索前三個和前六個範例。以題意及函式簽名檢索 80 題作業訓練資料，排除三個固定範例與 20 題保留題。兩個檢索設定共用最相近的三題，順序相同，且放在最靠近目標題的位置。
- 重用 V3 與 V15 普通投票的固定範例候選。每個新設定維持每模型每題 9 個候選。六個範例的試跑觸及 Qwen3.5-9B 和 DeepSeek 的 GPU 記憶體上限，兩個檢索設定都用每批 1 題重跑這兩個模型。Coder-7B 保持每批 4 題。全程只做推論。

| 組合 | 範例 | Dev 投票 | 保留題投票 | Dev 覆蓋 | 保留題覆蓋 |
|---|---|---:|---:|---:|---:|
| 兩個 Qwen | 固定 3 | 24/31 | 15/20 | 25/31 | 17/20 |
| 兩個 Qwen | 檢索 3 | 23/31 | 15/20 | 27/31 | 18/20 |
| 兩個 Qwen | 檢索 6 | 24/31 | 14/20 | 27/31 | 18/20 |
| 兩個 Qwen + DeepSeek | 固定 3 | 24/31 | 16/20 | 26/31 | 17/20 |
| 兩個 Qwen + DeepSeek | 檢索 3 | 23/31 | 15/20 | 27/31 | 18/20 |
| 兩個 Qwen + DeepSeek | 檢索 6 | 24/31 | 14/20 | 27/31 | 18/20 |

- 從三個檢索範例增至六個，兩個組合跨 51 題的票選皆為 38/51。兩者在 dev 改對 MBPP/560、596，改錯 MBPP/581；保留題改對 MBPP/735，改錯 MBPP/801、784。固定三個範例搭配三個模型的 40/51 仍是本次最高票選分數。
- 六個檢索範例的平均 prompt 長度約 676–729 tokens，三個約 385–415。18:40:14–19:03:58 本機執行，只評估有標準答案的題目。 [V19 notebook](NLP_HW4_NTHU_115065538-19.ipynb) · [V19 指標](outputs-19/results-19.json)

## E28：Version 20（合併 V3／V4／V5 候選投票）

- **動機**：V3、V4、V5 用同兩個模型，public 都在 0.845–0.85，在 600 題中有 536 題輸出相同。想知道把三版候選合併、加大候選池後，投票會不會更穩。V11（0.8300）之後，這是唯一不加新選擇規則的改法。
- **設定**：不重新生成，只用已存的原始輸出重新在沙箱執行並投票。五組設定：7B（V3 設定＝V4）、7B（V5 加呼叫參數）、9B（V3）、9B（V4，T=1.0）、9B（V5），每組 1 greedy + 8 取樣，共 45 個候選。順序為各組 greedy 在前、取樣在後，V3 的兩組排最前面，平手時偏向 V3。仍是 2 個模型、只做推論。
- **檢查**：同一流程只用 V3 兩組時，test 輸出與 `submission-3.csv` 600/600 相同。
- **結果**（dev 31 題；保留題沒有 V4／V5 設定的候選，未評估）：

  | 候選池 | 候選數 | Dev 投票 | Dev 覆蓋 | Test 與 V3 不同 | 空輸出 |
  |---|---:|---:|---:|---:|---:|
  | V3 | 18 | **24/31** | 25/31 | 0 | 2 |
  | V3 + 9B（V4） | 27 | 23/31 | 25/31 | 16 | 2 |
  | V3 + V5 | 36 | 23/31 | 26/31 | 27 | 0 |
  | 五組全部（V20） | 45 | 23/31 | 26/31 | 31 | 0 |

  - 三種合併都只失去 MBPP/581，沒有改對任何題目。V5 帶來的新覆蓋題沒有被投票選中。
  - Test 改動的 31 題中，新答案的票數從 3 到 30 票（共 45 票）不等，許多是低共識題目，正是 V11 改錯的那一類。
- **結論**：不採用，也不建議用提交次數測試。候選池變大沒有改善 dev，而 test 上的改動集中在低共識題目，V4（改 27 題）、V5（改 55 題）、V11（改 15 題）在這類題目上的 public 結果分別為持平、−0.005、−0.02。腳本與結果在 [outputs-20/](outputs-20/)（`pool20.py`、`pool20.json`、`submission-20.csv`）。

## E29：2B 以下程式模型 benchmark

- **目的**：替「微調小模型」挑選底模。廠商公布的 MBPP 分數用的 prompt 與評測工具不同，無法直接比較，因此在本機用同一流程重測。
- **設定**：V3 的 system prompt 與 3 個固定範例，每題 1 greedy + 8 取樣（T=1.0），執行投票，以 assert 評分。題目為 dev 31 題加 train 中非範例的 100 題，共 131 題；這一步沒有訓練，所以 train 題可以拿來評估。腳本 [outputs-21/bench21.py](outputs-21/bench21.py)，tmux `hw4-e29`／`hw4-e29b`。
- **參數量查證**：Qwen3-1.7B 實為 2.03B，本次以實際參數量判斷而排除。Qwen3.5-2B 只載入文字部分為 1.88B。
- **規則判讀更正（2026-12-03）**：模型大小限制以**模型名稱上標示的大小**為準，不是實際計算的參數量。名稱標示 ≤ 2B 的模型都可以微調：Qwen3-1.7B（之後補測）與 Qwen3.5-2B 都符合。不過 Qwen3.5-2B 在本表只有 55/131，是程式模型中最弱的，不建議作為底模。

  | 模型 | 參數 | Greedy | 投票 | 覆蓋 | pass@1 | Dev 投票 | 生成時間 |
  |---|---:|---:|---:|---:|---:|---:|---:|
  | **Yi-Coder-1.5B-Chat** | 1.48B | 74 | **81** | **102** | **46.7%** | 22/31 | 5.3 分 |
  | OpenCoder-1.5B-Instruct | 1.91B | 71 | 79 | 98 | 44.7% | 21/31 | 5.5 分 |
  | DeepSeek-Coder-1.3B-Instruct | 1.35B | 68 | 78 | 98 | 43.4% | 18/31 | 9.2 分 |
  | Qwen2.5-Coder-1.5B-Instruct | 1.54B | 72 | 74 | 96 | 38.6% | 19/31 | 3.0 分 |
  | Qwen3.5-2B（non-thinking） | 1.88B | 47 | 55 | 81 | 27.3% | 15/31 | 5.9 分 |
  | Qwen3.5-0.8B（non-thinking） | 0.75B | 36 | 37 | 54 | 15.8% | 11/31 | 8.8 分 |
| Qwen3-1.7B（non-thinking，補測） | 名稱 1.7B（實際 2.03B） | 56 | 61 | 72 | 41.9% | 16/31 | 2.9 分 |

  （分數皆為 /131。）
- **Maincoder-1B** 的自帶程式碼在 transformers 4.47 缺少模組，在 5.17 有 RoPE、權重綁定與 mask 介面多處不相容，未納入。V16（E24）在 dev＋保留題 51 題上的凍結投票為 33/51，同一表中 Qwen2.5-Coder-1.5B 為 28/51，可作參考。
- **結論**：通用模型 Qwen3.5 遠不如同尺寸的程式模型。Yi-Coder、OpenCoder、DeepSeek 三者接近，彼此差距 2–3 題，在雜訊範圍內；Qwen2.5-Coder-1.5B 投票較低。

## E30：RLVR（GRPO + LoRA，以 assert 為獎勵）

- **依據**：[Improving SLMs for Code Generation with RL from Verification Feedback](https://arxiv.org/pdf/2605.30478)（Qwen3-0.6B／Llama3.2-1B + LoRA 在 MBPP 上用 RLVR，pass@1 最多 +13 個百分點）；GRPO（Shao et al. 2024）。
- **設定**：腳本 [outputs-22/grpo22.py](outputs-22/grpo22.py)，自行實作（`.venv`：transformers 4.47、peft 0.14，沒有用 trl）。
  - 訓練題：train 中扣掉 3 個範例與 V7 起使用的 20 題保留題後的 80 題，每步 4 題、每題取 8 個樣本（T=1.0），最長 384 tokens。
  - 獎勵：在沙箱逐條執行該題的 assert，r = 0.5 × 通過比例 + 0.5 × 全部通過。組內標準化成 advantage，所有樣本獎勵相同的組不更新。
  - 每批只做一次梯度更新（on-policy，不需要 importance ratio），token 平均的 loss，不加 KL，梯度裁剪 1.0。
  - LoRA r=16、α=32，套在所有 attention 與 MLP 投影層，LoRA 權重為 fp32；AdamW lr 2e-5，8 epochs（160 步）。
  - 評估（不參與訓練）：dev 31 題與保留題 20 題，每題 1 greedy + 8 取樣後投票，每 2 epochs 一次並存 adapter。
- **規則**：訓練的模型含 LoRA 共 1,562,179,072 參數（< 2B），只用作業提供的 train 題與其 assert，沒有外部資料。

### Qwen2.5-Coder-1.5B（tmux `hw4-e30`，09:03–09:38，35.2 分鐘）

| Epoch | 訓練獎勵 | Dev greedy | Dev 投票 | Dev 覆蓋 | Dev pass@1 | 保留題 greedy | 保留題投票 | 保留題覆蓋 | 保留題 pass@1 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | – | 16 | 16 | 18 | 31.9% | 7 | 9 | 12 | 23.3% |
| 2 | 0.35 | 18 | **22** | 24 | 43.0% | 7 | **10** | **14** | 30.6% |
| 4 | 0.53 | 19 | **22** | **25** | 54.5% | 7 | **10** | 13 | 35.0% |
| 6 | 0.63 | 18 | 19 | 23 | 59.1% | 7 | **10** | 13 | 38.3% |
| 8 | 0.73 | **20** | 21 | 22 | **62.7%** | 7 | 9 | 10 | **41.1%** |

- **單一答案品質大幅提升**：沒有訓練過的 dev 與保留題，pass@1 分別從 31.9% → 62.7%、23.3% → 41.1%，而且一路上升。dev pass@1 62.7% 已與 Coder-7B（61.6%）相當。這是所有微調實驗（E03–E05、E10、E24）中第一次明顯進步；SFT 類方法都是持平或下降。
- **多樣性在 epoch 4 之後下降**：候選覆蓋在保留題從 14 降到 10、在 dev 從 25 降到 22，投票也隨之下降。這是 RLVR 常見的現象：pass@1 上升但 pass@k 下降，模型的答案越來越集中。
- **選擇**：要拿來投票時用 epoch 2–4 的 adapter；只看單一答案時用 epoch 8。epoch 0 的 dev 投票（16/31）比 E29 的同一模型（19/31）低，差異來自取樣雜訊，所以投票的 +6 題要保守看待，pass@1（9 個候選的平均）較穩定。
### Yi-Coder-1.5B 與 OpenCoder-1.5B（同一設定，10:04–10:54，各約 47 分鐘）

| 模型 | Epoch | Dev 投票 | Dev 覆蓋 | Dev pass@1 | 保留題投票 | 保留題覆蓋 | 保留題 pass@1 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Yi-Coder | 0 | 22 | 23 | 52.0% | 11 | 14 | 46.1% |
| Yi-Coder | 4 | 20 | 24 | 60.2% | **12** | 15 | 49.4% |
| Yi-Coder | 8 | 21 | 24 | **63.1%** | 11 | **16** | **50.6%** |
| OpenCoder | 0 | 20 | 24 | 54.1% | 11 | 12 | 44.4% |
| OpenCoder | 4 | 21 | 23 | 57.0% | 11 | 15 | **51.7%** |
| OpenCoder | 8 | 20 | 22 | 55.2% | 10 | 13 | 51.1% |

- 起點較強的兩個模型，RLVR 的增幅較小。Yi-Coder 的 pass@1 在 dev +11、保留題 +4.5 個百分點，而且覆蓋沒有下降（保留題 14 → 16）；OpenCoder 在 dev +1、保留題 +7 個百分點。
- 兩者的投票分數都持平（±1–2 題，雜訊範圍內）。訓練後的 Yi-Coder 與 Qwen 的 dev pass@1 相近（63.1% vs 62.7%），但 Yi-Coder 保留題 pass@1 高很多（50.6% vs 41.1%）、覆蓋也較好（16 vs 10）。
- **目前最好的小模型是 RLVR 後的 Yi-Coder-1.5B（epoch 8）**。

- **後續**：用 pass@k／unlikeliness 獎勵處理 Qwen 的多樣性下降（E31）。若要用於 V3 投票，應只作第三個投票者或決勝者，避免重蹈 V2 的覆轍。

## E31：RLVR 改用 pass@k／unlikeliness 獎勵

- **目的**：E30 中 Qwen 的候選多樣性在 epoch 4 之後下降（保留題覆蓋 14 → 10）。測試兩篇針對此問題的方法，其餘設定與 E30 完全相同（同底模、同種子，epoch 0 結果一致）。
  - **pass@k**（[Chen et al. 2025](https://arxiv.org/abs/2508.10751)）：以全部 assert 通過為答對，k=4，用論文的解析式計算 advantage；8 個樣本中答對 ≥ 5 個的題目沒有梯度。
  - **unlikeliness**（[He, Fried & Welleck, EMNLP 2025](https://arxiv.org/abs/2506.02355)）：同一題答對的樣本中，依目前模型的序列機率排序，最可能的獎勵 ×(1−0.25)，最不可能的 ×1，再做標準 GRPO。
- 腳本 [outputs-22/grpo22.py](outputs-22/grpo22.py) 的 `--objective`；tmux `hw4-e31`，10:57–11:59（pass@k 42.9 分、unlikeliness 60.2 分）。

| 方法 | Epoch | Dev 投票 | Dev 覆蓋 | Dev pass@1 | 保留題投票 | 保留題覆蓋 | 保留題 pass@1 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 起點 | 0 | 16 | 18 | 31.9% | 9 | 12 | 23.3% |
| E30 GRPO | 8 | 21 | 22 | **62.7%** | 9 | 10 | **41.1%** |
| pass@k | 8 | 21 | 24 | 48.4% | 9 | 12 | 31.1% |
| unlikeliness | 6 | **22** | **25** | 53.8% | **10** | 12 | 30.6% |
| unlikeliness | 8 | **22** | **25** | 52.7% | **10** | **15** | 37.2% |

- **unlikeliness 有效地保住多樣性**：epoch 8 的覆蓋在 dev 為 25（E30 為 22）、保留題為 15（E30 為 10，起點 12），是三種方法中唯一讓保留題覆蓋高於起點的。代價是 pass@1 較低（dev 52.7% vs 62.7%）。
- **pass@k 學得慢**：多數步驟只有 1–2 組有梯度，pass@1 增幅最小；覆蓋維持在起點，沒有下降。
- 投票分數三種方法都在雜訊範圍內（±1–2 題）。
- 與 E30 的 Yi-Coder 相比（epoch 8：保留題覆蓋 16、pass@1 50.6%），在 Qwen 上修改獎勵仍不如直接換成較強的底模。

## E32：最佳小模型純推論（Yi-Coder-1.5B-Chat）

- **依據**：E29 中 Yi-Coder-1.5B-Chat 在 131 題上投票最高（81/131）；補測的 Qwen3-1.7B 只有 61/131。依使用者要求，**不做任何微調、不套 adapter**。
- **設定**：V3 的 prompt 與 3 個範例，每題 1 greedy + 8 取樣（T=1.0），沙箱執行後投票。腳本 [outputs-23/infer23.py](outputs-23/infer23.py)，tmux `hw4-e32`，11:52–12:21（生成 27.8 分鐘）。
- **結果**：Dev greedy 20/31 → 投票 **22/31**（覆蓋 23/31）；Test 執行失敗 4/600，**與 V3 輸出相同 416/600**。提交檔 [submission-23_yi-coder-1.5b.csv](outputs-23/submission-23_yi-coder-1.5b.csv)。
- Public LB 待填。預期明顯低於 V3（0.85），作為「單一小模型純推論」的基準。

## E33：LoRA SFT（參考解 vs 自產正確解）

- **底模**：Yi-Coder-1.5B-Chat（E29 最佳）。腳本 [outputs-24/sft24.py](outputs-24/sft24.py)，tmux `hw4-e33-ref`／`hw4-e33-rft`，12:56–13:06（各約 8 分鐘）。
- **兩組資料**（都只用 80 題訓練題，排除 3 個範例與 20 題保留題）：
  - **ref**：80 份官方參考解，與作業投影片的範例做法相同。
  - **rft**（rejection-sampling 微調，STaR／[ReST-EM](https://arxiv.org/abs/2312.06585)）：80 份參考解，加上 E29 中 Yi-Coder 自己在這些題目上產生、通過 assert 的不重複答案（每題最多 4 份），共 176 份，合計 256 筆。
- **訓練**：LoRA r=16、α=32、dropout 0.05，套在所有 attention 與 MLP 投影層；lr 1e-4（10 步 warmup 後線性下降），batch 8，3 epochs；prompt 與 V3 相同，只對答案部分算 loss。含 LoRA 1,491,486,720 參數（名稱 1.5B）。
- **評估**：dev 31 題與保留題 20 題，每題 1 greedy + 8 取樣（T=1.0）後投票，每個 epoch 一次。

| 組 | Epoch | 訓練 loss | Dev 投票 | Dev 覆蓋 | Dev pass@1 | 保留題投票 | 保留題覆蓋 | 保留題 pass@1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 起點 | 0 | – | 22 | 23 | 52.0% | 11 | 14 | 46.1% |
| ref | 1 | 0.402 | 21 | 24 | 48.8% | 12 | 15 | 47.2% |
| ref | 2 | 0.313 | 21 | 24 | 38.0% | 11 | **17** | 40.0% |
| ref | 3 | 0.261 | 16 | 21 | 34.1% | 11 | 14 | 37.8% |
| rft | 1 | 0.220 | 20 | 24 | 49.8% | **13** | 16 | 46.7% |
| rft | 2 | 0.168 | **23** | **25** | 52.3% | **13** | **17** | 45.6% |
| rft | 3 | 0.142 | 20 | 22 | 51.6% | **13** | 16 | 47.2% |

- **只用參考解會傷害模型**：pass@1 一路下降（dev 52.0% → 34.1%、保留題 46.1% → 37.8%），與 E03、E24 在其他底模上的結果一致。可能原因是參考解的寫法與模型自己的風格不同，而且只有 80 筆。
- **自產正確解（RFT）沒有這個問題**：pass@1 大致維持，覆蓋與投票上升。epoch 2 跨兩組題目的投票為 **36/51**（起點 33/51），是所有小模型設定中最高的；RLVR 後的 Yi-Coder（E30 epoch 8）為 32/51。+3 題在 51 題上仍接近雜訊範圍。
- **RLVR 與 RFT 的取捨**：RLVR 提高單一答案的正確率（dev pass@1 63.1%），RFT 保留多樣性、提高投票與覆蓋。本系統以投票為主，RFT 較適合。
- 報告 Q2 可用：ICL（3 個範例，起點）vs SFT（參考解，下降）vs RFT（持平或略升）vs RLVR（pass@1 上升、投票持平）。

## E34：公開的 ≤10B 程式微調模型（Seed-Coder-8B、AceCoder-7B）

- **模型**（只做推論，名稱 ≤10B）：
  - [ByteDance-Seed/Seed-Coder-8B-Instruct](https://huggingface.co/ByteDance-Seed/Seed-Coder-8B-Instruct)：Llama 架構，8,250,462,208 參數。
  - [TIGER-Lab/AceCoder-Qwen2.5-Coder-7B-Ins-Rule](https://huggingface.co/TIGER-Lab/AceCoder-Qwen2.5-Coder-7B-Ins-Rule)：Qwen2.5-Coder-7B-Instruct 用 AceCode-87K 測資做 RL。
- **下載**：伺服器的單一連線約 10 MB 後就會卡住，`hf download`、Xet、鏡像站都一樣。改用自寫的平行分段下載器 [tools/pdl.py](tools/pdl.py)：每 2 MB 一段，每段開新連線，128 段同時下載，最後用 Hub 公布的 SHA-256 驗證。實際速度 6–20 MB/s，Seed-Coder 15.4 GB 約 25 分鐘。模型放在 `/workspace/hf_cache/models/`。
- **Benchmark**：與 E29 相同的 131 題（dev 31 + 100 題非範例訓練題），V3 prompt 與 3 個範例，1 greedy + 8 取樣（T=1.0），執行投票。腳本 [outputs-21/bench21.py](outputs-21/bench21.py)，`run_seed.sh`／`run_ace.sh`，GPU 1。
- **Seed-Coder-8B 結果**（14:17–14:28，生成 9.5 分鐘）：greedy 100/131、投票 **102/131**、覆蓋 115/131、pass@1 67.3%；dev 投票 **25/31**（V3 兩模型合併為 24/31）。是目前單一模型最高。
- **離線投票模擬**（[outputs-25/vote25.py](outputs-25/vote25.py)，只用已存的候選，131 題）：V3 的 Coder-7B／Qwen3.5-9B 候選取自 `outputs-3`（dev）與 `outputs-7`（fit 80 + holdout 20），prompt 與範例相同。

| 組合（greedy 先後順序） | Dev /31 | Train /100 | 全部 /131 | 覆蓋 | 相對 V3 |
|---|---:|---:|---:|---:|---|
| V3：Coder-7B + Qwen3.5-9B | 24 | 74 | 98 | 112 | – |
| Seed-Coder 單獨 | 25 | 77 | 102 | 115 | +11 −7 |
| Seed-Coder + Qwen3.5-9B（取代 7B） | 24 | **81** | **105** | 115 | +10 −3 |
| **Coder-7B + Seed-Coder（取代 9B）** | **25** | 80 | **105** | **117** | **+9 −2** |
| Coder-7B + Qwen3.5-9B + Seed-Coder | 24 | 79 | 103 | 117 | +7 −2 |
| Seed-Coder + Coder-7B + Qwen3.5-9B | 25 | 80 | 105 | 117 | +9 −2 |
| **Seed-Coder + Coder-7B（Seed greedy 先）** | **26** | **82** | **108** | 117 | **+12 −2** |
| AceCoder-7B 單獨 | 22 | 71 | 93 | 112 | +4 −9 |
| AceCoder + Qwen3.5-9B（取代 7B） | 23 | 75 | 98 | 113 | +4 −4 |
| Seed-Coder + AceCoder | 24 | 77 | 101 | 117 | +6 −3 |
| Seed + Coder-7B + VerlTool-1.5B（E35） | 25 | 78 | 103 | 119 | +10 −5 |
| Seed + Coder-7B + Yi-Coder-1.5B | 25 | 76 | 101 | 117 | +7 −4 |
| （對照）Coder-7B + Yi-Coder-1.5B | 23 | 71 | 94 | 112 | +4 −8 |

- **AceCoder-7B 結果**（14:41–14:48，生成 6.3 分鐘）：greedy 88/131、投票 93/131、覆蓋 112/131、pass@1 63.8%；dev 投票 22/31。比 Seed-Coder 差，任何組合都沒有超過 V3。
- **結論**：Seed-Coder-8B 取代 Qwen3.5-9B 最好；Seed-Coder 的答案放前面（V3 規則會這樣排，因為它的 dev greedy 較高）時 131 題 98 → **108**（dev 24 → 26）。再加第三個較弱的模型只會拉低。做成 Version 21（E36）。

## E35：公開的 1.5B 程式微調模型（VerlTool AceCoder-GRPO、dmaheshwar22 SFT）

- **模型**（都以 Qwen2.5-Coder-1.5B-Instruct 為底，只做推論）：
  - [VerlTool/acecoder-…-qwen2.5-coder-1.5b-instruct-grpo-69k-…-280-step](https://huggingface.co/VerlTool/acecoder-fsdp_agent-qwen_qwen2.5-coder-1.5b-instruct-grpo-69k-sys12-mtrl-d1fo-280-step)：用 AceCode-87K 測資做 GRPO（與 AceCoder-7B 同一套資料）。下載時排除 467 MB 的 `step_records.zip`。
  - [dmaheshwar22/qwen-1.5b-coder-sft-v1](https://huggingface.co/dmaheshwar22/qwen-1.5b-coder-sft-v1)：LoRA（r16、α32、只有 attention），用 MBPP-train 自產正確解做 rejection-sampling SFT。用 [tools/merge_lora.py](tools/merge_lora.py) 手動合併（W += α/r·BA），避開 peft 版本不合。
- **Benchmark**：與 E29 同一套 131 題（`run_small2*.sh`、`run_vgrpo.sh`，GPU 0／1 平行）。

| 模型 | Greedy | 投票 /131 | 覆蓋 | pass@1 | Dev 投票 |
|---|---:|---:|---:|---:|---:|
| 原始 Qwen2.5-Coder-1.5B（E29） | 72 | 74 | 96 | 38.6% | 19 |
| dmaheshwar22 SFT v1 | 69 | 74 | 96 | 37.9% | 18 |
| Yi-Coder-1.5B（E29 最佳） | 74 | 81 | 102 | 46.7% | 22 |
| **VerlTool AceCoder-GRPO-1.5B** | **79** | **92** | **106** | **59.8%** | **23** |

- **結論**：大規模 RL（AceCode-87K）的 1.5B 模型比原始模型多 18 題，是目前最好的 ≤2B 模型；與我們 E30 只用 80 題做的 RLVR 相比，差別在資料量。小規模 SFT 沒有效果。但加到 Seed-Coder + Coder-7B 當第三票仍會變差（108 → 103）。

## E36：Version 21（Coder-7B + Seed-Coder-8B）

- **檔案**：[NLP_HW4_NTHU_115065538-21.ipynb](NLP_HW4_NTHU_115065538-21.ipynb)，由 [outputs-v21/make_v21.py](outputs-v21/make_v21.py) 從 V3 notebook 產生；結果在 `outputs-v21/`。
- **設定**：與 V3 相同（system prompt、3 個範例、每個模型 1 greedy + 8 取樣、執行投票、依 dev greedy 決定平手順序），只把 Qwen3.5-9B 換成 Seed-Coder-8B-Instruct；Seed-Coder 取樣 T=1.0、關閉 top-p／top-k（與 7B 相同，也是 E34 比較用的設定）。
- **規則**：2 個模型，都只做推論；Seed-Coder 8,250,462,208 參數（名稱 8B）。
- **T4 fp16 檢查**（[outputs-v21/fp16_check.py](outputs-v21/fp16_check.py)）：Seed-Coder 用 fp16 跑 dev greedy 25/31，與 bf16 相同；25/31 題文字完全相同，沒有格式錯誤。
- **執行**：本機兩張 GPU，tmux `hw4-v21`，15:36–17:00（共 1.39 小時：7B 32.2 分鐘，Seed-Coder 49.7 分鐘）。本機用 `HF_HUB_OFFLINE=1`，Seed-Coder 權重從 E34 的下載資料夾以 symlink 放進 HF cache。
- **結果**：
  - Dev：7B greedy 21 → 投票 23；Seed-Coder greedy 25 → 投票 25；合併（順序 Seed-Coder、7B）**25/31**（V3 24/31）。離線模擬為 26/31，差 1 題是取樣隨機性。
  - Test：執行失敗 2/600（與 V3 相同）；投票改變第一個 greedy 答案 70/600；與 V1（只有 7B）不同 53/600；**與 V3 不同 57/600**。
  - 提交檔 [outputs-v21/submission-21.csv](outputs-v21/submission-21.csv)。**Public LB 0.8950**（V3 0.8500，+0.045，目前最佳）。
- **結論**：採用。131 題離線模擬（98 → 108）正確預測了 LB 的進步；V11 只改低共識題而降分，這次換掉整個第二模型則明顯上升。之後的實驗以 V21 為基準。

## E37：Seed-Coder 的其他搭檔與取樣變化

- **搭檔候選**（取代 Coder-7B，名稱 ≤10B）：Yi-Coder-9B-Chat、OpenCoder-8B-Instruct（需要 `--trust`，生成常跑到 512 token 上限，44.7 分鐘）、Qwen3-8B（non-thinking）、NextCoder-7B。下載 [tools/dl_queue2.sh](tools/dl_queue2.sh)，benchmark [outputs-21/run_e36.sh](outputs-21/run_e36.sh)、`run_oc8.sh`。
- **Seed-Coder 取樣變化**：T=0.7 + top-p 0.95；T=1.2；不用 system prompt；第二組取樣 seed（與第一組合併 = 每題 16 個樣本）。`bench21.py` 新增 `--sample-seed`（只改取樣 seed，範例不變）。
- **單一模型**（131 題）：

| 模型 | Greedy | 投票 /131 | 覆蓋 | pass@1 | Dev 投票 |
|---|---:|---:|---:|---:|---:|
| **Seed-Coder T=0.7、top-p 0.95** | 100 | **105** | 115 | **73.8%** | 24 |
| Seed-Coder 無 system prompt | 101 | 103 | 114 | 66.8% | 25 |
| Seed-Coder T=1.0（E34） | 100 | 102 | 115 | 67.3% | 25 |
| Yi-Coder-9B-Chat | – | 101 | 111 | – | 23 |
| Seed-Coder T=1.2 | 100 | 100 | 110 | 57.2% | 23 |
| OpenCoder-8B-Instruct | 83 | 90 | 108 | 54.0% | 22 |
| NextCoder-7B | 85 | 86 | 108 | 50.5% | 22 |
| Qwen3-8B（non-thinking） | 75 | 78 | 86 | 57.4% | 18 |

- **組合**（離線投票，[outputs-25/vote25-e37.log](outputs-25/vote25-e37.log)）：

| 組合（greedy 先後順序） | Dev /31 | 全部 /131 |
|---|---:|---:|
| **Seed + Coder-7B（V21）** | **26** | **108** |
| Seed T=0.7 + Coder-7B（V22） | 24 | 107 |
| Seed ×2（16 樣本）+ Coder-7B | 26 | 107 |
| Seed + Seed T=0.7 | 25 | 107 |
| Seed + NextCoder | 26 | 106 |
| Seed 無 system + Coder-7B | 25 | 106 |
| Seed + Coder-7B + OpenCoder-8B | 26 | 106 |
| Seed + Yi-Coder-9B | 24 | 105 |
| Seed + OpenCoder-8B | 25 | 99 |
| Seed + Qwen3-8B | 22 | 92 |

- **結論**：沒有任何組合超過 V21（108/131）。Coder-7B 仍是 Seed-Coder 最好的搭檔；更多樣本、改溫度、去掉 system prompt、加第三個模型都持平或下降。T=0.7 讓 Seed-Coder 單獨變好，但與 Coder-7B 合併後差不多（107）。另外，最終系統加上報告實驗的 Coder-1.5B 已經是 3 個模型，之後的改動只能替換、不能再加。

## E38：Version 22（V21 + Seed-Coder T=0.7）

- **檔案**：[NLP_HW4_NTHU_115065538-22.ipynb](NLP_HW4_NTHU_115065538-22.ipynb)，由 [outputs-v22/make_v22.py](outputs-v22/make_v22.py) 從 V21 產生；結果在 `outputs-v22/`。
- **設定**：與 V21 完全相同，只把 Seed-Coder 的取樣改成 T=0.7、top-p 0.95（E37 中 Seed-Coder 單獨最好的設定）。
- **執行**：本機 GPU 0（GPU 1 在跑 OpenCoder），tmux `hw4-v22`，22:05–23:21（共 1.26 小時：7B 31.6 分鐘，Seed-Coder 42.8 分鐘；T=0.7 的答案較短，比 V21 快 7 分鐘）。
- **結果**：Dev 7B greedy 21 → 投票 23；Seed-Coder greedy 25 → 投票 25；合併 **25/31**（與 V21 相同）。Test 執行失敗 3/600（V21 為 2）；**與 V21 不同 27/600**，與 V3 不同 60/600。提交檔 [outputs-v22/submission-22.csv](outputs-v22/submission-22.csv)。**Public LB 0.8700**（V21 0.8950，−0.025）。
- **預期**：131 題離線模擬為 107（V21 108），dev 也持平，預期 LB 與 V21 差不多；只有 27 題不同，差距最多約 ±0.03 的範圍。
- **結論**：LB 掉 0.025，符合離線模擬 V21 略好（108 vs 107）。Seed-Coder 單獨在 T=0.7 較好，但與 Coder-7B 合併時 T=1.0 的樣本較多樣、投票較有用。維持 V21。

## E39：GLM-4-9B 當 Seed-Coder 的搭檔

- **依據**：V13 中 GLM-4-9B-0414 的 dev pass@1 最高（74.9%），但從未在 131 題上評估。權重在 `~/.cache/huggingface/hub`（V13 固定的 revision 645b848），以 `/workspace/hf_cache/models/GLM-4-9B-0414` symlink 讓名稱帶有大小。9,400,279,040 參數（名稱 9B），只做推論。
- **執行**：[outputs-21/run_glm.sh](outputs-21/run_glm.sh)，兩種取樣平行：GPU 0 T=0.7、top-p 0.8（V13 設定），GPU 1 T=1.0；23:45–23:55。

| 設定 | 131 題 | Dev |
|---|---:|---:|
| GLM 單獨 T=1.0 | 93 | 24 |
| GLM 單獨 T=0.7 | 89 | 24 |
| Seed + GLM（T=1.0） | 102 | 25 |
| Seed + GLM（T=0.7） | 97 | 26 |
| Seed + Coder-7B + GLM | 104 | 25 |
| **Seed + Coder-7B（V21）** | **108** | **26** |

- **結論**：GLM 在 dev 上的高分沒有延續到 100 題訓練題（69/100 vs Seed 77、Coder-7B 組合 82）。不採用；Coder-7B 仍是最好的搭檔。再次說明只看 31 題 dev 會誤判。

## E40：Seed-Coder 的 hard prompt 搜尋

- **規則**：只做推論、不計算梯度，沒有用其他 LLM 產生 prompt（變體由我們手寫），因此合法。soft prompt tuning 需要對 8B 模型反向傳播，超過「有梯度 < 2B」的限制，不做。
- **變體**（`bench21.py` 新增 `--system`、`--n-shots`、`--shot-seed`）：system prompt 6 種（edge：強調邊界情況與回傳型別；style：照範例慣例；literal：模糊時取最字面的解讀；expert：加上「expert Python programmer」；minimal：一句話；full：edge + literal + expert）；few-shot 5 種（0、1、5 個範例；另兩組隨機 3 例，seed 1、2）。
- **公平性**：任何一組用過的範例都不計分，所有變體在相同的 123 題（dev 31 + 訓練題 92）上比較；以訓練題選擇、dev 確認。分析 [outputs-25/prompt40.py](outputs-25/prompt40.py)，結果 `outputs-25/prompt40.log`。執行 23:59–01:05，[outputs-21/run_e40.sh](outputs-21/run_e40.sh)。

| 變體 | Seed 單獨 訓練 /92 | Seed pass@1 | + Coder-7B 訓練 /92 | + Coder-7B dev | + Coder-7B 全部 /123 |
|---|---:|---:|---:|---:|---:|
| **原 prompt（V21）** | 73 | 68.5% | **77** | **26** | **103** |
| 1 個範例 | 75 | 72.1% | 77 | 24 | 101 |
| style | **76** | 69.5% | 76 | 25 | 101 |
| literal | 75 | 69.3% | 76 | 26 | 102 |
| full | 74 | 69.2% | 75 | 26 | 101 |
| expert | 71 | 66.8% | 75 | 25 | 100 |
| edge | 73 | 70.5% | 74 | 26 | 100 |
| 範例 seed 1 | 73 | 71.1% | 74 | 25 | 99 |
| minimal | 73 | 67.5% | 73 | 25 | 98 |
| 範例 seed 2 | 72 | 67.3% | 73 | 26 | 99 |
| 5 個範例 | 70 | 67.8% | 72 | 26 | 98 |
| 0 個範例 | 69 | 66.8% | 71 | 25 | 96 |

- **結論**：部分 prompt 讓 Seed-Coder 單獨稍好（style +3、literal 與 1 例 +2），但與 Coder-7B 合併後都沒有超過原 prompt；差距 1–4 題，在雜訊範圍內。0 個範例明顯最差、5 個範例也沒有比 3 個好。V21 的 prompt 維持不變。
- **備案（E41 一部分）**：不用 Seed-Coder 時，Yi-Coder-9B + Coder-7B 為 103/131（V21 108、V3 98）。

---

## E41：其他主模型／搭檔候選

- **檔案**：outputs-21/bench21.py（新增 `--vlm`、`--generic-tokenizer`）；結果在 outputs-21/results-21_<tag>.json、raw-21_<tag>.jsonl；模擬 outputs-25/vote25.py → outputs-25/vote25-e41b.log
- **設定**：與 V21 相同 prompt（3 個固定範例）、1 greedy + 8 samples（T=1.0），131 題 benchmark。候選：ranjanrajib DPO-Coder-7B、jahyungu Qwen2.5-Coder-7B_mbpp、CodeQwen1.5-7B-Chat、granite-4.1-8b、gemma-4-E4B-it、Ministral-3-8B-Instruct-2512、Seed-Coder-8B-Reasoning。每個都試「取代 Coder-7B（Seed 先）」與「取代 Seed-Coder」。
- **規則**：都只做推論，名稱 ≤10B；換掉現有模型之一，總數仍 ≤3。
- **執行**：本機 GPU 0/1，2026-12-03～12-04。
- **修正**：CodeQwen1.5 在 transformers 5 被對到 Qwen2Tokenizer、解碼成 `<0x0A>`／`▁` 亂碼（第一次 0/131）→ 改用 `PreTrainedTokenizerFast` 讀 tokenizer.json。Ministral-3、Gemma-4 是多模態 checkpoint → 用 `AutoModelForImageTextToText`。Seed-Coder-Reasoning 的 template 不支援 system role → `--no-system`；batch 2 OOM → batch 1。
- **結果（131 題，V21 = seed+c7 108、V3 98）**：

| 模型 | 單獨投票 | Seed + X（取代 7B） | X + Coder-7B（取代 Seed） | 覆蓋（Seed + X） |
|---|---|---|---|---|
| Granite 4.1 8B | 98 | 105 | 100 | 117 |
| DPO-Coder-7B | 94 | 104 | 94 | 119 |
| MBPP-Coder-7B | 89 | **106** | 95 | **120** |
| CodeQwen1.5-7B | 88 | 102 | 97 | 118 |
| Gemma-4-E4B | 88 | 105 | 92 | 116 |
| Ministral-3-8B | 85 | 102 | 96 / 98（7B 先） | 117 |
| Yi-Coder-9B（E37） | 101 | — | 103 | 114 |
| VerlTool AceCoder-GRPO-1.5B（E35） | 92 | 105（1.5B 先：104） | 98 | 118 |

- **Seed-Coder-Reasoning**：2 題 probe 花 3.8 分鐘（batch 1，最多 3072 tokens），greedy 0/2、pass@1 33%；推理中會把 few-shot 範例當成要解的題目。600 題在 Kaggle T4 12 小時內跑不完，不做完整 131 題。
- **結論**：沒有任何組合超過 V21（108）。MBPP 訓練過的 7B 覆蓋最高（120），但投票選對的少。不用 Seed-Coder 的最佳備案是 Yi-Coder-9B + Coder-7B（103）。V21 維持不變。

---

## E42：V21 候選的重新排序（log-prob、輸出預測）

- **檔案**：outputs-26/rerank26.py（prep／logp／predict／score）、score26b.py；結果 score26.log、score26b.log
- **動機**：131 題中 117 題至少有一個正確候選，V21 投票選對 108 題，最多可再多 9 題。只用 V21 的兩個模型，不加新模型、不算梯度。
- **設定**：候選與 V21 相同（Seed-Coder greedy、7B greedy、Seed 8 樣本、7B 8 樣本），依輸出分群投票。
  - **log-prob**：模型在 V21 prompt 下對每個答案的平均 token log-prob（fw），以及「由程式碼反推題目敘述」的 log-prob（rev，coder-reviewer）。規則：平手決勝、投票數 + λ·分數、機率加權投票。
  - **輸出預測**：只給題目敘述和呼叫（例如 `find_Odd_Pair([5, 4, 7, 2, 1], 5)`），讓模型直接回答回傳值（3 個 few-shot 範例各取 2 個 assert 當示範；不使用任何期望值）。每個呼叫 1 greedy + 4 樣本（T=0.7）。每群的分數 = 票數 + μ·Σ（每個輸入上與預測相同的比例）。
- **執行**：本機 GPU 0（log-prob：Seed 5.5 分、7B 4.7 分）、GPU 1（預測 423 個呼叫：Seed 10.9 分、7B 7.5 分）。
- **結果（131 題；V21 108 = train 82 + dev 26）**：
  - log-prob（fw、rev、兩模型平均、機率加權）：全部 ≤108，λ 越大越差。不採用。
  - 單一模型的 greedy 預測與正確輸出相同的比例：Seed 241/423、7B 244/423。
  - 輸出預測：

| 預測來源 | μ=0.5 | 1 | 1.5 | 2 | 2.5 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|---|---|
| 兩模型，各 5 個預測 | 108 | 109 | 110 | **111** | 110 | 110 | 109 | 109 |
| 兩模型，各 3 個預測 | 108 | 110 | 110 | 110 | 109 | 109 | 109 | 108 |
| 兩模型，只用 greedy | 107 | 109 | 109 | 109 | 109 | 106 | 108 | 108 |
| 只有 Seed | 108 | 107 | 107 | 109 | 108 | 107 | 108 | 107 |
| 只有 7B | 107 | 107 | 107 | 109 | 108 | 107 | 108 | 106 |

  - 兩模型 μ=2：+4（MBPP/622、631、753、756）−1（MBPP/801），全部在 train；dev 維持 26。
- **結論**：兩模型合併的預測在 μ=1–5 都不低於 109，是穩定的平台，單一模型的預測則不穩定。但改善只有 +3 題且全在 train，dev 沒有獨立確認，且是從約 70 條規則中挑出的。成本：88/131 題有超過一個輸出群，只有這些題需要預測。若做 V23，可重用 V21 的 test 候選，只需加跑兩模型的預測。

---

## E43：第三個投票模型

- **檔案**：outputs-26/three26.py；結果 three26.log
- **設定**：V21 的 18 個候選再加第三個模型的 9 個候選。第三個模型每票權重 1、0.5、0.25，或只在 V21 平手時決勝。
- **結果（131 題，V21 108）**：

| 第三個模型 | 權重 1 | 0.5 | 0.25 | 只決勝 |
|---|---|---|---|---|
| Granite 4.1 | 105 | 105 | 109 | 109 |
| Yi-Coder-9B | 106 | 108 | 109 | 108 |
| MBPP-7B | 105 | 107 | 106 | 106 |
| DPO-7B | 103 | 105 | 106 | 108 |
| AceCoder-7B | 100 | 103 | 105 | 107 |
| OpenCoder-8B | 106 | 106 | 106 | 107 |
| Gemma-4-E4B | 105 | 107 | 108 | 108 |
| VerlTool-1.5B | 103 | 106 | 107 | 108 |
| CodeQwen1.5 | 105 | 105 | 107 | 107 |
| Ministral-3 | 104 | 107 | 107 | 107 |
| GLM-4-9B | 104 | 104 | 107 | 108 |

- **結論**：全權重一定變差；最好只有 +1（雜訊範圍），還要佔用最後一個模型名額並增加 Kaggle 時間。不採用。

## E44：推論時協作（兩模型交叉檢查）

- **檔案**：outputs-26/judge26.py；結果 judge26_score.log、judge26_<模型>_<方式>.jsonl
- **設定**：88 題候選有分歧，取 V21 投票前 3 大輸出群，每對群各取一個程式，給模型看題目、兩個程式、以及兩者輸出不同的呼叫（不給期望值），問哪個符合題目。兩種順序（A/B 互換）、兩個模型都判斷，共 396 個判斷／模型。
  - **直接回答**：讀下一個 token 的 A／B 機率。兩種順序的 log-odds 平均以抵消位置偏好（直接回答幾乎總是選 B）。
  - **先推理**：greedy 最多 600 tokens，最後一行「Answer: A/B」。
  - 分數 = 票數 + μ·（兩兩比較的勝率總和）。
- **執行**：本機。直接回答 0.7–0.8 分；推理 Seed 11.1 分、7B 15.4 分。
- **結果**：恰好一方正確的比較中，選對比例：7B 直接 89/119、7B 推理 82/114、Seed 直接 79/119、Seed 推理 75/117。合併後最佳 109/131（μ=0.5 的多種組合，+1 −0）；μ ≥ 2 幾乎都變差（最差 98）。
- **結論**：裁判的正確率（64–75%）不足以推翻投票：投票已經選對的題目多，被裁判改錯的比改對的多。比 E42 的輸出預測（111）差，不採用。

---

## E45：Version 23（V21 + 輸出預測）

- **檔案**：NLP_HW4_NTHU_115065538-23.ipynb（由 outputs-v23/make_v23.py 從 V21 產生）；結果在 outputs-v23/（submission-23.csv、candidates-23.jsonl、predictions-23_<模型>.jsonl、執行後的 notebook）
- **設定**：候選與 V21 完全相同（模型、prompt、seed、取樣）。新增第 6 節：先執行所有候選，候選輸出有分歧的題目重新載入兩個模型，對每個呼叫預測回傳值（只看題目敘述，1 greedy + 4 樣本，T=0.7、top-p 0.95，最多 160 tokens，批次 8；few-shot 為 3 個範例題各 2 個 assert）。勝者 = 票數 + 2 ×（預測相符比例，對輸入與模型加總）最高的輸出群；平手取較前面的候選。PRED_STOP_HOURS = 11.0 之後不再預測，剩下的題目用原本投票。
- **規則**：仍是 2 個模型、只推論、無梯度；預測不看候選程式、不使用期望值。
- **執行**：本機 GPU 0+1，2026-12-04 11:45–12:45（1.00 h）。本機用 `HW4_REUSE_RAW` 重用 V21 的候選（Kaggle 上不設定，會重新生成）。有分歧的題目 396（dev + test），每個模型 1254 個呼叫；預測 7B 24.8 分、Seed 34.1 分。smoke（4 題）通過。
- **結果**：Dev V21 投票 25/31 → **V23 26/31**。Test 執行失敗 2/600；輸出預測改變 31/600 題答案，與 submission-21.csv 不同 32/600（另外 1 題是重新執行候選時的差異）。Public LB 待填。
- **Kaggle 時間**：V21 的生成時間再加兩次載入模型與約 1 小時（本機）的預測；T4 較慢，預期多 2–3 小時，在 12 小時內，超時則自動回到原本投票。

---

## 新增紀錄的格式

每個新實驗都在總覽表加一列，並新增一個章節：

```markdown
## E<編號>：<名稱>

- **檔案**：<notebook>；結果在 <資料夾>（commit <hash>）
- **設定**：<模型、prompt、decoding、訓練超參數、與上一版的差異>
- **規則**：<模型數、參數量、有無梯度>
- **執行**：<本機／Kaggle、tmux session、開始–結束時間>
- **結果**：Dev <greedy → 投票>；Test <失敗題數、投票改變題數>；Public LB <分數>；Private LB <分數>
- **結論**：<是否採用、原因>
```
