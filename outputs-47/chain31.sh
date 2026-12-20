#!/bin/bash
# 12-20: after the V30 grid -> V31 (REPRODUCE.md with V30's best step-1 values) -> V32 grid (q/v 0-shot)
#        -> V32 (REPRODUCE.md with V32's best) -> CHAIN31 END (then v29resume.sh starts Q91)
O=/home/S115065538/nthu-nlp-hw4-codegen/outputs-47; cd $O
log() { echo "$(date -Is) $*" >> $O/status.log; }
until [ $(grep -c "V30 GPU. slot . END" status.log) -ge 8 ]; do sleep 120; done
bash v31.sh v31 v30
bash queue-v32.sh 0 1 & bash queue-v32.sh 1 1 & wait
bash v31.sh v32 v32
log "CHAIN31 END"
