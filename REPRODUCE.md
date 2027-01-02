# HW4：如何重現提交的結果

提交的系統（版本 101）用三個只做推論的模型寫程式，在沙箱中執行並投票，再比較結果不同的題目。程式碼、prompt 與報告都在 `NLP_HW4_NTHU_115065538.ipynb`；`NLP_HW4_NTHU_115065538.zip` 裡只有這一個檔案。

| Notebook 寫出的檔案 | 提交的檔案 | Public | md5 |
|---|---|---:|---|
| `submission.csv` | `submissions/final/submission.csv`（主要的檔案） | 0.9650 | `2a562d63018206dd7ab6283a3417700f` |
| `submission_second.csv` | `submissions/final/submission_second.csv`（第二個檔案） | 0.9650 | `31c7fc414123343c2dedb6100afb8ef0` |
| `submission_v87.csv` | `submissions/versions/v087.csv`（步驟 1–6 的答案，只用來比較） | 0.9300 | `41d33ce877859610e8ca13ca87f7a26a` |

需要的東西只有 notebook 和競賽的資料：`train.jsonl`、`dev.jsonl`、`test.jsonl`、`sample_submission.csv`。資料請從 Kaggle 的競賽頁面下載，不在這個 repo 裡。

## 方法一：直接執行（預設，不需要 GPU，約 13 分鐘）

Notebook 的第二個程式格 `SAVED_ANSWERS` 內含三個模型對每個 prompt 的回答，所以不會啟動任何模型。其他部分（產生 prompt、在沙箱中執行程式、投票、計算證據）都照常執行，寫出的檔案和提交的檔案逐位元組相同。

```bash
pip install torch nbconvert ipykernel        # 其他套件由 notebook 的第一個程式格安裝
export HW4_DATA_DIR=競賽資料的資料夾 HW4_OUTPUT_DIR=$PWD/out
jupyter nbconvert --to notebook --execute NLP_HW4_NTHU_115065538.ipynb --output executed.ipynb
md5sum out/submission.csv out/submission_second.csv
```

也可以在 Jupyter 或 VS Code 中打開，設定同樣的環境變數之後全部執行。

如果使用的平台不接受這麼大的 notebook（3.4 MB），可以刪掉 `SAVED_ANSWERS` 那一格，解開 `experiments/outputs-47/v101nb2/saved_answers.tar.xz`，再把 `HW4_REUSE_DIR` 設成解開的資料夾。讀到的是同樣的回答。

## 方法二：從頭產生（兩張 24 GB 的 GPU，約 13 小時）

1. 把第一個程式格的 `USE_SAVED_ANSWERS = True` 改成 `False`。放回答的那一格可以刪掉。
2. 選一個新的輸出資料夾。資料夾裡如果還有方法一的回答，notebook 會停下來提醒，因為那些 prompt 會被當成已經有答案。
3. 執行：

```bash
export HW4_DATA_DIR=競賽資料的資料夾 HW4_OUTPUT_DIR=$PWD/out_scratch HW4_VLLM_PYTHON=$PWD/vllm_env/bin/python
jupyter nbconvert --to notebook --execute NLP_HW4_NTHU_115065538.ipynb --output executed.ipynb
```

- 第一個程式格會另外建立一個裝 vLLM 0.35.0 的環境（在 `HW4_VLLM_PYTHON` 的資料夾），再從 Hugging Face 下載三個模型（約 50 GB）。
- GPU 要支援 bf16。推理模型會用到 `CUDA_VISIBLE_DEVICES` 裡所有的 GPU，其他步驟用一張。
- 中斷之後用同一個輸出資料夾再執行一次，只會補上還沒有回答的 prompt。
- 取樣有隨機性，所以會有少數答案不同。分數應該接近，但不會完全相同。

## 模型

| 模型 | Revision | 參數量 | 權重 |
|---|---|---:|---|
| Qwen/Qwen2.5-Coder-7B-Instruct | `c03e6d358207e414f1eca0bb1891e29f1db0e242` | 7,615,616,512 | bf16 |
| Qwen/Qwen3-8B | `b968826d9c46dd6066d109eabc6255188de91218` | 8,190,735,360 | FP8 |
| Qwen/Qwen3.5-9B | `c202236235762e1c871ad0ccb60c8ee5ba337b9a` | 9,653,104,368（含沒有用到的影像編碼器） | FP8 |

三個模型都只做推論，沒有訓練，也沒有使用外部 API 或外部資料。挑選相似的範例只比對字詞，沒有 embedding 模型。

## 步驟

| 步驟 | 模型 | 做什麼 | 份數 |
|---|---|---|---|
| 1 | Coder-7B，對話 | 3 題相似的已解題目加上呼叫的引數，寫程式 | seed 2026、2027 各 20 |
| 2 | Qwen3-8B，推理 | 先推理，再寫程式 | 4 |
| 3 | Qwen3-8B，推理 | 看自己的程式實際回傳什麼，必要時修正；不確定的題目再做一輪 | 每份程式每輪 1 |
| 4 | Qwen3.5-9B，推理 | 和步驟 2 相同的 prompt | 4 |
| 5 | – | 執行投票；8 份推理程式中至少 7 份相同時，採用它們的答案 | – |
| 6 | Qwen3-8B，推理 | 檢查勝出的程式；至少 3 次改成相同的新結果才換掉 | 4 |
| 7 | Coder-7B | 用機率分辨敘述的寫法：簡短的，或主辦單位改寫得更精確的 | 每句 2 × 6 個機率 |
| 8 | Coder-7B；簡短的敘述另加兩個推理模型 | 接續一份 Python 檔案；簡短的敘述再接續五種沒有範例的開頭 | 每種開頭 40 |
| 8b | Qwen3-8B、Qwen3.5-9B，推理 | 精確的敘述：手算幾個呼叫，再寫出真的能執行出這個結果的程式 | 各 4，修正最多 3 輪 |
| 8c | Qwen3.5-9B，再由 Coder-7B | 精確的敘述：換成中性的函式名稱，再寫一批程式 | 2 份標頭、40 份程式 |
| 9 | Qwen3.5-9B，不推理 | 從 37 條讀題規則中選出最多 2 條，再比較目前的答案和每一個對手 | 兩種順序各 2 |
| 9b | Qwen3.5-9B，推理 | 說的是一步接一步的題目：寫出每一步都試一遍的程式 | 8 |
| 10 | Qwen3.5-9B | 精確的敘述：看過程式之後，原來的敘述有多可能出現 | 每種結果最多 3 份程式 |
| 11 | Qwen3.5-9B，推理 | 接近的比較再推理一次 | 兩種順序各 2 |
| 12 | – | 把證據換成勝算相加，至少 3：1 時才換掉答案，寫出 `submission.csv` | – |
| 13 | Qwen3-8B、Qwen3.5-9B | 兩條較寬鬆的一般規則，寫出 `submission_second.csv` | 兩種順序各 1–2 |

每個步驟的理由在報告第 1 題 (6)，prompt 原文在 (12)，37 條規則在 (13)。

## 生成的設定

| 用途 | T | top-p | top-k | 長度上限（token） |
|---|---:|---:|---:|---|
| 步驟 1，transformers，`do_sample` | 0.8 | 0.95 | – | 512 |
| 推理模式（步驟 2–4、6、8b、11、13） | 0.6 | 0.95 | 20 | 推理 6,144，回答 1,024 |
| 推理模式，步驟 8b 的修正 | 0.6 | 0.95 | 20 | 推理 10,240，回答 1,536 |
| 推理模式，步驟 9b | 0.6 | 0.95 | 20 | 推理 6,144，回答 1,536 |
| 接續檔案（步驟 8） | 0.8 | 0.95 | – | 512；含 C++ 的開頭 900 |
| 步驟 8c 的程式 | 0.8 | 0.95 | – | 1,000 |
| 不推理的短回答（步驟 8c 的標頭、步驟 9 選規則、步驟 13 縮短敘述） | 0.6 | 0.95 | – | 400 |
| 比較（步驟 9） | 0.7 | 0.8 | 20 | 900；步驟證明 2,000 |

- vLLM 一律用 `dtype="bfloat16"`、`seed=2026`，Qwen3-8B 與 Qwen3.5-9B 加上 `quantization="fp8"`。
- 推理模式分兩段：先寫推理，遇到 `</think>` 或達到上限就停；再寫回答。達到上限時補上一句話收尾，所以一定會有回答。
- 步驟 7、10 與比較的結論不看文字，只讀取機率。

## 執行與投票

- **沙箱**：每份程式在 WebAssembly 沙箱（wasi-python）中依序執行該題的所有呼叫，合計限制 2 秒、fuel 1e8、記憶體 256 MB、輸出 512 KB。沒有輸出的程式再用 20 秒、fuel 5e9、512 MB 執行一次。
- **回傳值**：tuple 變成 list；set 變成依元素的 JSON 文字排序的 list；最後整份結果用 JSON 編碼。任何一個呼叫失敗，整份程式就不計票。
- **投票（步驟 5）**：所有呼叫的輸出完全相同才算同一組。Coder-7B 每份 1 票，兩個推理模型每份 10 票。Qwen3.5-9B 只有在領先的答案由數字或 True／False 組成，而且它的輸出結構相同時才計票。平手時，較早出現的一組勝出。
- **證據（步驟 12）**：每一種證據是 −1（目前的答案對）到 1（對手對）之間的數字。

```text
p = (1 + 證據)／2，限制在 0.02 到 0.98 之間；L = log(p／(1 − p))
精確的敘述：總和 = [L(接續程式) + 0.54 × (L(比較) + L(反推) + L(推理))] × 4／(1 + 3 × 0.54)
簡短的敘述：總和 = [L(接續程式) + 0.54 × (L(比較) + L(推理))] × 3／(1 + 2 × 0.54)，而且每一種證據都要大於 0
總和最高的對手：總和 ≥ log 3 時，換掉步驟 6 的答案
```

- 步驟 9b 的 8 份程式中至少 7 份相同時，採用它們的結果。最後，每個呼叫都是同一個 True 或 False 的答案，換成支持最多、而且兩種都有的對手。

## 驗收

- 兩個 CSV 的表頭都是 `task_id,outputs`，共 600 列，順序和 `sample_submission.csv` 相同；`outputs` 是 JSON list，每個呼叫一個值。沒有空的答案。
- 方法一印出的數字應該和下表完全相同。方法二會有小差異。

| 項目 | 數字 |
|---|---|
| dev（31 題） | Coder-7B 25、Qwen3-8B 24、三個模型 24，至少一份正確 26 |
| 不確定的題目（步驟 3 的第二輪） | dev 15／31，test 246／600 |
| 自我修正改變的程式 | 67／2,524，第二輪 35／1,044 |
| Qwen3.5-9B 參加投票的題目 | 461／631 |
| 一致規則改變的答案，步驟 6 換掉的答案 | 1、0 |
| 敘述的寫法 | 簡短 256，精確 344 |
| 比較的個數 | 689，加上步驟 8b 是 698，加上步驟 8c 是 752 |
| 接近的比較（步驟 11） | 144 |
| 步驟 12 換掉的答案 | 19 |
| 步驟 13 改變的答案 | 2（MBPP/534、MBPP/490） |

## 環境變數

| 變數 | 用途 | 沒有設定時 |
|---|---|---|
| `HW4_DATA_DIR` | 競賽資料的資料夾 | Kaggle 的 input 資料夾 |
| `HW4_OUTPUT_DIR` | 所有輸出的資料夾 | `/kaggle/working` |
| `HW4_SKIP_INSTALL=1` | 套件已經裝好，不要重新安裝 | 安裝 |
| `HW4_VLLM_PYTHON` | vLLM 環境的 Python（方法二） | `/kaggle/working/vllm_env/bin/python` |
| `HW4_REUSE_DIR` | 改從這個資料夾讀取存下的回答 | 用 notebook 內含的回答 |
| `HW4_CODER_MODEL`、`HW4_DEVICE` | 步驟 1 的模型（可以是本機路徑）與裝置 | Hugging Face 上的模型、`cuda` |

## 檔案

| 檔案 | 內容 |
|---|---|
| `experiments/outputs-47/v101nb2/saved_answers.tar.xz` | 三個模型的完整回答（44 個檔案，解開後約 65 MB）。解開之後可以用 `HW4_REUSE_DIR` 讀取，結果和方法一相同 |
| `experiments/outputs-47/v101nb2/pack_answers.py` | 由完整的回答產生 notebook 內含的版本：每份回答只留下 notebook 會讀的部分（程式、機率、最後的選擇），並逐一檢查讀出來的內容相同 |
| `experiments/outputs-47/v101nb2/nb3_src.py` | notebook 的程式碼，不含回答 |
| `experiments/outputs-47/v101nb2/repro/saved.sh` | 測試方法一：空的資料夾，只有 notebook 和競賽的資料，沒有 GPU，也不能下載模型 |
| `experiments/outputs-47/v101nb2/repro/trial.sh` | 測試方法二的程式：刪掉內含的回答，每次用 vLLM 執行模型時，由替身程式重播存下的回答 |

## 測試過的，和沒有測試過的

- 測試的環境：Linux、Python 3.12.15、torch 2.5.1、transformers 5.17.0、accelerate 1.15.0、wasi-python 0.1.6、wasmtime 51.0.0；vLLM 的環境是 vllm 0.35.0、torch 2.14.0、transformers 5.25.1。CPU 是 i9-12900K，GPU 是兩張 RTX 3090。
- 兩個測試的 `submission.csv`、`submission_second.csv` 與 `submission_v87.csv` 都和提交的檔案逐位元組相同。
- 沒有測試過：在全新的環境安裝套件、在 Kaggle 或 Colab 上執行，以及用真的模型把整份 notebook 從頭跑一次（開發時是一個步驟、一個版本分開執行的）。
- 沙箱的時限是實際的時間。在慢很多的電腦上，少數接近時限的程式可能會逾時。

程式碼、報告與這份文件都在 Claude（Anthropic）的協助下完成。
