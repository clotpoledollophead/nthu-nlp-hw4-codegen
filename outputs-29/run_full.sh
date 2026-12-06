#!/bin/bash
# E63 driver: after E61, full fine-tuning at two learning rates (one per GPU), bench, then rescore the PEFT table.
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; O21=$ROOT/outputs-21; O29=$ROOT/outputs-29
export HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 HF_HUB_DISABLE_IMPLICIT_TOKEN=1 TOKENIZERS_PARALLELISM=false PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
PY=$ROOT/.venv5/bin/python; cd $ROOT
log() { echo "$(date -Is) $*" >> $O21/status.log; }
until grep -q "E61 END" $O21/status.log; do sleep 30; done
log "START E63 full fine-tuning"
one() {  # <method> <gpu>
  export CUDA_VISIBLE_DEVICES=$2; d=/workspace/hf_cache/models/peft29/$1-q15-1.5b; t=peft29-$1-q15
  [ -s $d/model.safetensors ] || $PY $O29/peft29.py train --method $1 >> $O29/full_train_$2.log 2>&1 || { log "FAIL E63 train $1"; return 0; }
  $PY $O21/bench21.py $t $d > $O21/$t.log 2>&1 && log "DONE $t: $(tail -1 $O21/$t.log)" || log "FAIL E63 bench $1"
}
( one full 0; one adalora 0 ) & one full-lo 1 & wait
$PY $O29/peft29.py score > $O29/peft29.out 2>&1 || log "FAIL E63 score"
log "E63 END"
