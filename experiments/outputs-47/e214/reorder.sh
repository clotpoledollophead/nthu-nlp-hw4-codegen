#!/bin/bash
# Moves the longer half of E214 (v) behind the new prompt test (E216): as soon as the short half (k) of a model has ended, my tmux session $2 is closed; the shared queue then goes on. Written with Claude.
cd "$(dirname "$0")" || exit 1; m=$1; s=$2
until grep -q "e214: k with $m exit" run214.log; do sleep 1; done
tmux kill-session -t "=$s"; sleep 2; pkill -f "e213/worker.py v.jsonl v_$m.jsonl"; echo "$(date '+%m-%d %H:%M') $s closed after k; v with $m moved behind E216" | tee -a run214.log ../status.log
