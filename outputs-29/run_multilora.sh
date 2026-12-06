#!/bin/bash
# E59 driver: waits for E58 (fusion) to free the GPUs, trains the three type experts (2 GPUs in parallel),
# benchmarks each, averages them into a merged model, benchmarks it, then scores everything.
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; O21=$ROOT/outputs-21; O28=$ROOT/outputs-28; O29=$ROOT/outputs-29
S=/workspace/hf_cache/models/reweight28even
export HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 HF_HUB_DISABLE_IMPLICIT_TOKEN=1 TOKENIZERS_PARALLELISM=false PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
PY=$ROOT/.venv5/bin/python; cd $ROOT
log() { echo "$(date -Is) $*" >> $O21/status.log; }
until grep -q -E "E58 END|FAIL E58" $O21/status.log; do sleep 30; done
log "START E59 multi-LoRA"
expert() {  # <mode> <gpu>
  export CUDA_VISIBLE_DEVICES=$2
  [ -s $S/$1-q15-1.5b/model.safetensors ] || $PY $O28/reweight28.py train --mode $1 >> $O29/multilora_train.log 2>&1 || { log "FAIL E59 train $1"; return 1; }
  t=reweight28even-$1-q15
  $PY $O21/bench21.py $t $S/$1-q15-1.5b > $O21/$t.log 2>&1 || { log "FAIL E59 bench $t"; return 1; }
  log "DONE $t: $(tail -1 $O21/$t.log)"
}
( expert x-string 0 && expert x-math 0 ) & A=$!
expert x-collection 1 & B=$!
wait $A || exit 1; wait $B || exit 1
$PY $O29/avg_ckpt.py $S/x-merged-q15-1.5b $S/x-string-q15-1.5b $S/x-collection-q15-1.5b $S/x-math-q15-1.5b >> $O29/multilora_train.log 2>&1 || { log "FAIL E59 merge"; exit 1; }
CUDA_VISIBLE_DEVICES=0 $PY $O21/bench21.py reweight28even-x-merged-q15 $S/x-merged-q15-1.5b > $O21/reweight28even-x-merged-q15.log 2>&1 || { log "FAIL E59 bench merged"; exit 1; }
log "DONE reweight28even-x-merged-q15: $(tail -1 $O21/reweight28even-x-merged-q15.log)"
$PY $O29/multilora29.py > $O29/multilora29.out 2>&1 || { log "FAIL E59 score"; exit 1; }
log "E59 END"
