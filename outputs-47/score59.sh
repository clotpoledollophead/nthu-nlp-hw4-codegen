#!/bin/bash
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; O=$ROOT/outputs-47
log() { echo "$(date -Is) $*" >> $O/status.log; }
until grep -q "Q59 GPU0 END" $O/status.log && grep -q "Q59 GPU1 END" $O/status.log; do sleep 60; done
log "START E133 score"
(cd $ROOT/outputs-45 && $ROOT/.venv5/bin/python $O/e133score47.py 2>&1 | grep -v Loaded > $O/score-e133.log) \
  && log "DONE E133 score: $(grep AVG $O/score-e133.log | tr '\n' ';' | cut -c1-900)" || log "FAIL E133 score"
