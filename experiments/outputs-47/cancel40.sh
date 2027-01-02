#!/bin/bash
# 12-21: user cancelled V40's test run (3-shot Qwen3 tied V31 offline; ~7 h). Stops chain44 when it reaches V40.
O=/home/S115065538/nthu-nlp-hw4-codegen/outputs-47; cd $O
log() { echo "$(date -Is) $*" >> $O/status.log; }
until grep -qE "^[0-9T:+-]+ (v40 START|CHAIN44 DONE)" status.log; do sleep 30; done
grep -qE "^[0-9T:+-]+ CHAIN44 DONE" status.log && exit 0
pkill -f "bash chain44.sh"; sleep 2; pkill -f "gen31.py step4 .*s4k3_test"
log "v40 cancelled by user (3-shot Qwen3 tied offline); chain44 stopped before its test run"
log "CHAIN44 DONE (V40 cancelled)"
