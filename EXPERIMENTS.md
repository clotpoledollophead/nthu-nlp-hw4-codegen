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
| E10 | 2026-12-01 | Version 2：V1 + prompt-tuned Coder-1.5B | Coder-7B + 1.5B | 67.7% → **77.4%**（合併） | 待提交 | 完成 |

---

## E00：主 notebook 原始設定

- **檔案**：`NLP_HW4_NTHU_115065538.ipynb`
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
  - Public LB：待提交；Private LB：待填。
- **結論**：合併投票在 dev 上比 V1 多答對 1 題，屬於雜訊範圍，不足以證明有改善；test 的失敗題數從 5 題降到 1 題，是比較明確的正面訊號。最後要看 LB 分數決定是否採用。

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
