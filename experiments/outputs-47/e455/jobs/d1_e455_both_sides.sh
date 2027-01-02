#!/bin/bash
# E453 and E456 for the new results of the second round: both advocates, both quick judges, both slower judges (answers that exist are skipped). Written with Claude.
export CUDA_BEFORE=$CUDA_VISIBLE_DEVICES; C="env CUDA_VISIBLE_DEVICES= OPENBLAS_NUM_THREADS=1 ../../.venv5/bin/python -W ignore"; W="$VP ../e424/compare_worker.py"; S=../e453
$W $S/in_speak.jsonl $S/out_speak_q3.jsonl answers $Q3 && $W $S/in_speak.jsonl $S/out_speak_q35.jsonl answers $Q35 && python3 $S/make453.py judge q3 && python3 $S/make453.py judge q35 && $W $S/in_judge_q3.jsonl $S/out_judge_q3.jsonl verdicts $Q35 && $W $S/in_judge_q35.jsonl $S/out_judge_q35.jsonl verdicts $Q3 || exit 1
$C $S/eval453.py > /dev/null && $C ../e456/make456.py q3 && $C ../e456/make456.py q35 && $VP ../e452/worker452.py ../e456/in_slow_q35.jsonl ../e456/out_slow_q35.jsonl 6144 1024 10240 $Q3 && $VP ../e452/worker452.py ../e456/in_slow_q3.jsonl ../e456/out_slow_q3.jsonl 6144 1024 10240 $Q35
