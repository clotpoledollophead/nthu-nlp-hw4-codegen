#!/bin/bash
# Waits until step 1 of E213 and all four E214 runs have ended (or their tmux sessions are gone), then prints every score. Written with Claude.
cd "$(dirname "$0")" || exit 1; PY=../../.venv5/bin/python
until { grep -q "in1.jsonl done" ../e213/run213.log && [ "$(grep -c "e214: v with q3.* exit" run214.log 2> /dev/null)" -ge 2 ]; } || ! tmux ls 2> /dev/null | grep -qE "^(e213|e214a|e214b):"; do sleep 5; done
date +%T; cat ../e213/run213.log run214.log
for m in q35 q3; do echo "== E213, $m, guide in the prompt"; (cd ../e213; ../$PY eval1.py o1_$m.jsonl 2>&1 | grep -v "^Loaded\|^Reworded\|fixes match" | cut -c1-170); done
for s in k v; do kind=$([ $s = k ] && echo known || echo val); for m in "q35" "q3" "q35 q3"; do echo "== E214, $kind, $m"; $PY eval214.py $kind $s.jsonl $(for x in $m; do echo ${s}_$x.jsonl; done) 2>&1 | cut -c1-230; done; done
