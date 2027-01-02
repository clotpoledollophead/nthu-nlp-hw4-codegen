#!/bin/bash
# Stops each judge of E453 right after its current batch is saved and lets the queue go on with the known tasks only. Written with Claude.
cd "$(dirname "$0")/.." || exit 1; Q=$PWD/e214/q; lines() { [ -f "$1" ] && wc -l < "$1" || echo 0; }
one() { # $1 speaker, $2 job, $3 lines to wait for
  until [ "$(lines e453/out_judge_$1.jsonl)" -ge "$3" ]; do sleep 2; done
  cp e455/jobs/$2 $Q/.$2.new && chmod +x $Q/.$2.new && mv $Q/.$2.new $Q/$2
  m=$(pgrep -f "compare_worker.py ../e453/in_judge_$1.jsonl ../e453/out_judge_$1.jsonl" | head -1); [ -z "$m" ] && { echo "$1: worker not found"; return; }
  e=$(pgrep -P "$m"); kill $m $e; for i in $(seq 20); do kill -0 $e 2>/dev/null || break; sleep 1; done; kill -0 $e 2>/dev/null && echo "$1: engine still there ($e)"
  echo "$(date '+%m-%d %H:%M') e453: judge after $1 stopped at $(lines e453/out_judge_$1.jsonl) answers, known tasks go on" | tee -a status.log
}
one q3 a9_e453_judge35.sh 1024 & one q35 a9_e453_judge3.sh 512 & wait
