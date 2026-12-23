#!/bin/bash
# After clause82's generation: finish its cut-off answers (one GPU, a few minutes), run them, then Ornith (ornith82.sh). Written with Claude.
cd "$(dirname "$0")" || exit 1; D=../v82
until grep -q "clause82 generation done" ../status.log; do sleep 2; done; sleep 3
CUDA_VISIBLE_DEVICES=0 ../../.venv-vllm/bin/python finish82.py $D/in.jsonl $D/out.0.jsonl,$D/out.1.jsonl $D/full.jsonl > $D/finish.log 2>&1; echo "$(date '+%m-%d %H:%M') finish82: exit $? | $(tail -1 $D/finish.log | cut -c1-80)" >> ../status.log
CUDA_VISIBLE_DEVICES="" ../../.venv5/bin/python clause82.py eval $D/full.jsonl $D/full.json > $D/full_eval.log 2>&1 &
bash ornith82.sh; wait
