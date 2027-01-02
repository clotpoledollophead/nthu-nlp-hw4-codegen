#!/bin/bash
# E449: slower looks (step 11, Qwen3.5-9B with thinking) for the comparisons of short descriptions that only the likelihood evidence of E432 makes close. Waits for the last programs of E432 (at most 90 minutes). Written with Claude.
for i in $(seq 1080); do [ "$(wc -l < ../e432/out432.jsonl)" -ge 14524 ] && break; sleep 5; done; [ "$(wc -l < ../e432/out432.jsonl)" -ge 14524 ] || { echo "E432 is not complete"; exit 1; }
CUDA_VISIBLE_DEVICES= $PY -W ignore ../e449/ask449.py || exit 1
export ASK449=$PWD/../e449/ask449.json
../v89nb/other89.sh _l449 ../e449/src449.py "test orig short2" "think last_line"
