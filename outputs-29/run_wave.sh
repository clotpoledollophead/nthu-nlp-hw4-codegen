#!/bin/bash
# E61/E62 driver: after E60, train every schedule stage by stage (two GPU queues), bench the final stage, score.
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; O21=$ROOT/outputs-21; O29=$ROOT/outputs-29; S=/workspace/hf_cache/models/wave29
export HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 HF_HUB_DISABLE_IMPLICIT_TOKEN=1 TOKENIZERS_PARALLELISM=false PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
PY=$ROOT/.venv5/bin/python; cd $ROOT
log() { echo "$(date -Is) $*" >> $O21/status.log; }
until grep -q -E "E60 END" $O21/status.log; do sleep 30; done
log "START E61/E62 waves + line-level"
run() {  # <run> <n stages> <gpu>
  export CUDA_VISIBLE_DEVICES=$3
  for k in $(seq 1 $2); do
    [ -s $S/$1-s$k-q15-1.5b/model.safetensors ] || $PY $O29/wave29.py train --run $1 --stage $k >> $O29/wave_train_$3.log 2>&1 \
      || { log "FAIL E61 train $1 stage $k"; return 0; }
  done
  t=wave29-$1-q15
  $PY $O21/bench21.py $t $S/$1-s$2-q15-1.5b > $O21/$t.log 2>&1 && log "DONE $t: $(tail -1 $O21/$t.log)" || log "FAIL E61 bench $1"
}
( run aux1-gen3 2 0; run line3 1 0 ) &
( run waves 4 1; run mix3 1 1 ) &
wait
$PY $O29/wave29.py score > $O29/wave29.out 2>&1 || log "FAIL E61 score"
log "E61 END"
