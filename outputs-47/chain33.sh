#!/bin/bash
# 12-20 17:55: replaces chain31.sh's remaining steps (v31 keeps running): after v31 -> V33 (REPRODUCE.md, step 1 exactly
# as V30 tuned it) -> V32 grid (q/v 0-shot) -> V32 -> the chain end marker (then v29resume.sh starts Q91)
O=/home/S115065538/nthu-nlp-hw4-codegen/outputs-47; cd $O
log() { echo "$(date -Is) $*" >> $O/status.log; }
until grep -qE "^[0-9T:+-]+ v31 (END|FAIL) " status.log; do sleep 120; done
bash v33.sh v33 v30
bash queue-v32.sh 0 1 & bash queue-v32.sh 1 1 & wait
bash v31.sh v32 v32
log "CHAIN31 END"
