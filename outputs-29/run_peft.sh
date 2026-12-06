#!/bin/bash
# E60 driver: after E59, train + bench every PEFT method (two GPU queues); a failing method is logged and skipped.
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; O21=$ROOT/outputs-21; O29=$ROOT/outputs-29
export HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 HF_HUB_DISABLE_IMPLICIT_TOKEN=1 TOKENIZERS_PARALLELISM=false PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
PY=$ROOT/.venv5/bin/python; cd $ROOT
log() { echo "$(date -Is) $*" >> $O21/status.log; }
until grep -q -E "E59 END|FAIL E59" $O21/status.log; do sleep 30; done
log "START E60 PEFT methods"
dir() { echo /workspace/hf_cache/models/peft29/$(echo $1 | sed 's/>/-then-/; s/+/-plus-/')-q15-1.5b; }
tagof() { echo peft29-$(echo $1 | sed 's/>/-then-/; s/+/-plus-/')-q15; }
one() {  # <method> <gpu>
  export CUDA_VISIBLE_DEVICES=$2; d=$(dir "$1"); t=$(tagof "$1")
  if [ ! -s $d/model.safetensors ]; then
    $PY $O29/peft29.py train --method "$1" >> $O29/peft_train_$2.log 2>&1 || { log "FAIL E60 train $1"; return 0; }
  fi
  $PY $O21/bench21.py $t $d > $O21/$t.log 2>&1 && log "DONE $t: $(tail -1 $O21/$t.log)" || log "FAIL E60 bench $1"
}
( for m in lora dora loraplus loha adalora vera bitfit "lora>ia3"; do one "$m" 0; done ) &
( for m in ia3 rslora pissa "lora+bitfit" lokr oft "ia3>lora"; do one "$m" 1; done ) &
wait
$PY $O29/peft29.py score > $O29/peft29.out 2>&1 || log "FAIL E60 score"
log "E60 END"
