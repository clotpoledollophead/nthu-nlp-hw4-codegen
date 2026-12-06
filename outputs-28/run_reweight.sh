#!/bin/bash
# E57 driver: train + bench each weighting on one GPU. Usage: run_reweight.sh <gpu>
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; O21=$ROOT/outputs-21; O28=$ROOT/outputs-28; S=/workspace/hf_cache/models/reweight28even
export HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 HF_HUB_DISABLE_IMPLICIT_TOKEN=1 TOKENIZERS_PARALLELISM=false CUDA_VISIBLE_DEVICES=$1 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
PY=$ROOT/.venv5/bin/python; cd $ROOT
log() { echo "$(date -Is) $*" >> $O21/status.log; }
log "START E57 reweight, balanced holdout (GPU $1)"
for w in uniform uniform2 type hard; do
  if [ ! -s $S/$w-q15-1.5b/model.safetensors ]; then
    $PY $O28/reweight28.py train --mode $w >> $O28/reweight_even_train.log 2>&1 || { log "FAIL E57 train $w"; exit 1; }
  fi
  t=reweight28even-$w-q15
  $PY $O21/bench21.py $t $S/$w-q15-1.5b > $O21/$t.log 2>&1 || { log "FAIL E57 bench $t"; exit 1; }
  log "DONE $t: $(tail -1 $O21/$t.log)"
done
$PY $O28/reweight28.py score > $O28/reweight28_even.out 2>&1
log "E57 END"
