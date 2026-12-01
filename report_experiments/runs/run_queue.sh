#!/bin/bash
# Usage: run_queue.sh <gpu id> <experiment> [<experiment> ...]
# Runs each report notebook in order on one GPU; executed notebooks and outputs go to runs/<experiment>/.
GPU=$1; shift
ROOT=/home/S115065538/nthu-nlp-hw4-codegen
RUNS=$ROOT/report_experiments/runs
export PATH=$ROOT/.venv/bin:$PATH CUDA_VISIBLE_DEVICES=$GPU HF_HOME=/workspace/hf_cache \
       HW4_DATA_DIR=$ROOT/data TOKENIZERS_PARALLELISM=false
unset HW4_SMOKE
for EXP in "$@"; do
  NAME=NLP_HW4_NTHU_115065538_report-$EXP
  export HW4_OUTPUT_DIR=$RUNS/$EXP
  mkdir -p "$HW4_OUTPUT_DIR"
  echo "$(date '+%F %T') START $EXP on GPU $GPU" | tee -a $RUNS/status.log
  if jupyter nbconvert --to notebook --execute --ExecutePreprocessor.timeout=-1 \
       --output-dir "$HW4_OUTPUT_DIR" --output "$NAME" "$ROOT/report_experiments/$NAME.ipynb" \
       > "$HW4_OUTPUT_DIR/nbconvert.log" 2>&1; then
    echo "$(date '+%F %T') DONE  $EXP" | tee -a $RUNS/status.log
  else
    echo "$(date '+%F %T') FAIL  $EXP (see runs/$EXP/nbconvert.log)" | tee -a $RUNS/status.log
  fi
done
echo "$(date '+%F %T') QUEUE ON GPU $GPU FINISHED" | tee -a $RUNS/status.log
