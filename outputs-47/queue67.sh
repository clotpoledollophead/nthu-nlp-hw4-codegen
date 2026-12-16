#!/bin/bash
# Queue 67 (2026-12-16): E151 base-model log-prob re-ranking (10 seeds) + E152 base model as voter (3 seeds).
# Usage: queue67.sh GPU MODEL(scb|c7b) DOWNLOAD_NAME
GPU=$1; M=$2; DL=$3
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; O=$ROOT/outputs-47
export PATH=$ROOT/.venv5/bin:$PATH HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false CUDA_VISIBLE_DEVICES=$GPU
cd $ROOT
until grep -qE "(DONE|FAIL) download $DL" $O/status.log; do sleep 30; done
grep -q "FAIL download $DL" $O/status.log && { echo "$(date -Iseconds) Q67 $M ABORT (download failed)" >> $O/status.log; exit 1; }
log() { echo "$(date -Iseconds) $*" >> $O/status.log; }
log "START lp151 $M (GPU $GPU)"
python $O/base152.py $M lp 42 520 666 168 9487 5566 1314 888 9527 1337 > $O/lp151_$M.log 2>&1 && log "DONE lp151 $M" || log "FAIL lp151 $M"
python $O/e151score47.py $M 42 520 666 168 9487 5566 1314 888 9527 1337 > $O/score-e151-$M.log 2>&1 && log "DONE E151 score $M: $(grep AVG $O/score-e151-$M.log | sort -k6 -n -r | head -3 | tr '\n' ';')" || log "FAIL E151 score $M"
log "START gen152 $M (GPU $GPU)"
python $O/base152.py $M gen 42 520 666 > $O/gen152_$M.log 2>&1 && log "DONE gen152 $M" || log "FAIL gen152 $M"
python $O/e152score47.py $M 42 520 666 > $O/score-e152-$M.log 2>&1 && log "DONE E152 score $M: $(grep AVG $O/score-e152-$M.log | tr '\n' ';')" || log "FAIL E152 score $M"
log "Q67 $M END"
