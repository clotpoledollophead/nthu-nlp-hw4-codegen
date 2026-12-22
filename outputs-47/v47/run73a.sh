#!/bin/bash
# Night of 12-23, part A (many-shot prompts, ms73.py + q73.py): all solved train/dev tasks in one prompt for the three
# pipeline models. Validation set first (real answers), then the test tasks for the cheap no-thinking runs. Waits for V72.
cd /home/S115065538/nthu-nlp-hw4-codegen/outputs-47/v47
VP=../../.venv-vllm/bin/python; M=../v73/ms; export HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1
log() { echo "$(date '+%m-%d %H:%M') $*" >> ../status.log; }
until grep -qE '^[0-9]{2}-[0-9]{2} [0-9:]{5} (V72 done|V72 FAILED)' ../status.log; do sleep 5; done
log "N73a start (many-shot: 134 solved train/dev tasks in the prompt; validation, then test without thinking)"
run() { # GPU NAME SET MODEL MODE N CTX
  CUDA_VISIBLE_DEVICES=$1 $VP q73.py $M/in_$3.jsonl $M/$2_$3.jsonl --pre $M/pre_$3.json --model $4 --mode $5 --n $6 --ctx $7 --until 06:15 > $M/$2_$3.log 2>&1 \
    && log "N73a $2 $3 done: $(wc -l < $M/$2_$3.jsonl) prompts, $(tail -n 1 $M/$2_$3.log)" || log "N73a $2 $3 FAILED"
}
( run 0 q3t val qwen3 think 4 24576 ) &
( until grep -qE '^[0-9]{2}-[0-9]{2} [0-9:]{5} N73L done' ../status.log; do sleep 5; done
  run 1 q3n val qwen3 nothink 20 18432
  run 1 c7 val 7b nothink 20 18432
  run 1 q35n val qwen3.5 nothink 20 18432
  run 1 c7 test 7b nothink 20 18432
  run 1 q3n test qwen3 nothink 20 18432
  run 1 q35n test qwen3.5 nothink 20 18432 ) &
wait
log "N73a done"
