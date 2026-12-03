#!/bin/bash
# E34: download (plain HTTP; the Xet transfer stalled), then benchmark Seed-Coder-8B, AceCoder-7B (GPU 1)
# and DeepCoder-1.5B (GPU 0, smoke test first).
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; OUT=$ROOT/outputs-21
export PATH=$ROOT/.venv5/bin:$PATH HF_HOME=/workspace/hf_cache TOKENIZERS_PARALLELISM=false HF_HUB_DISABLE_XET=1
echo "$(date -Is) DOWNLOAD start" >> $OUT/status.log
python - <<'PY' >> $OUT/download.log 2>&1 || { echo "$(date -Is) DOWNLOAD FAIL" >> $OUT/status.log; exit 1; }
from huggingface_hub import snapshot_download
for m in ["agentica-org/DeepCoder-1.5B-Preview", "TIGER-Lab/AceCoder-Qwen2.5-Coder-7B-Ins-Rule",
          "ByteDance-Seed/Seed-Coder-8B-Instruct"]:
    print("downloading", m, flush=True)
    print(snapshot_download(m, allow_patterns=["*.json", "*.safetensors", "*.model", "*.txt", "*.py", "*.jinja"]), flush=True)
PY
echo "$(date -Is) DOWNLOAD done" >> $OUT/status.log
bench() {  # gpu tag hub args...
  local gpu=$1 tag=$2; shift 2
  echo "$(date -Is) START $tag" >> $OUT/status.log
  if CUDA_VISIBLE_DEVICES=$gpu python $OUT/bench21.py $tag "$@" > $OUT/$tag.log 2>&1; then
    echo "$(date -Is) DONE $tag: $(tail -1 $OUT/$tag.log)" >> $OUT/status.log; return 0
  else
    echo "$(date -Is) FAIL $tag (see $tag.log)" >> $OUT/status.log; return 1
  fi
}
DC="--no-system --strip-think --max-new 4096 --temperature 0.6 --top-p 0.95 --batch 4"
( bench 1 seed-coder-8b ByteDance-Seed/Seed-Coder-8B-Instruct --inference-only --batch 2
  bench 1 acecoder-7b TIGER-Lab/AceCoder-Qwen2.5-Coder-7B-Ins-Rule --inference-only --batch 2 ) &
( bench 0 dc-smoke agentica-org/DeepCoder-1.5B-Preview $DC --limit 4 && \
  bench 0 deepcoder-1.5b agentica-org/DeepCoder-1.5B-Preview $DC ) &
wait
