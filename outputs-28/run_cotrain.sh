#!/bin/bash
# E53 driver. Usage: run_cotrain.sh <mode co|self> <gpu> <rounds>
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; O21=$ROOT/outputs-21; O28=$ROOT/outputs-28; S=/workspace/hf_cache/models/cotrain28
export HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false CUDA_VISIBLE_DEVICES=$2 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
PY=$ROOT/.venv5/bin/python; mode=$1; cd $ROOT
log() { echo "$(date -Is) $*" >> $O21/status.log; }
for R in $(seq 1 $3); do
  [ -s $O28/data_r${R}_${mode}_grpo.jsonl ] || $PY $O28/cotrain28.py data --round $R --mode $mode >> $O28/cotrain_$mode.log 2>&1
  for m in grpo yi oc; do
    if [ ! -s $S/$mode-r$R-$m-1.5b/model.safetensors ]; then
      $PY $O28/cotrain28.py train --round $R --mode $mode --model $m >> $O28/cotrain_$mode.log 2>&1 || { log "FAIL E53 train $mode r$R $m"; exit 1; }
    fi
    t=cotrain28-$mode-r$R-$m; extra=""; [ $m = oc ] && extra=--trust
    $PY $O21/bench21.py $t $S/$mode-r$R-$m-1.5b $extra > $O21/$t.log 2>&1 || { log "FAIL E53 bench $t"; exit 1; }
    log "DONE $t: $(tail -1 $O21/$t.log)"
  done
  $PY $O28/cotrain28.py score --round $R --mode $mode > $O28/score_${mode}_r$R.out 2>&1
  log "E53 $mode round $R scored"
done
log "E53 $mode END"
