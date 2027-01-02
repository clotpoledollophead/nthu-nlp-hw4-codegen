#!/bin/bash
# E159 rerun of DeepSeek-Coder-6.7B-base predictions after the tokenizer fix, both formats in parallel, then score.
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; O=$ROOT/outputs-47; cd $ROOT
export PATH=$ROOT/.venv5/bin:$PATH HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false
log() { echo "$(date -Iseconds) $*" >> $O/status.log; }
log "START E159 dsb rerun (tokenizer fix)"
CUDA_VISIBLE_DEVICES=0 python $O/base152.py dsb pred --test > $O/pred159_dsb.log 2>&1 && log "DONE pred dsb (fixed)" || log "FAIL pred dsb (fixed)" &
CUDA_VISIBLE_DEVICES=1 python $O/base152.py dsb pred --test --harness > $O/pred159_dsbharness.log 2>&1 && log "DONE pred dsb harness (fixed)" || log "FAIL pred dsb harness (fixed)" &
wait
F=pred153_c7b.json,pred159_c7b_harness.json; for f in pred153_dsb.json pred159_dsb_harness.json; do grep -q . $O/$f 2>/dev/null && F=$F,$f; done
python $O/e157score47.py $F 42 520 666 168 9487 5566 1314 888 9527 1337 > $O/score-e159b.log 2>&1 && log "DONE E159b score" || log "FAIL E159b score"
