#!/bin/bash
# Scores queue56 (E127-E129) against V21 on the original and rwD descriptions once both lanes end.
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; O=$ROOT/outputs-47
log() { echo "$(date -Is) $*" >> $O/status.log; }
until [ $(grep -c "Q56 GPU. END" $O/status.log) -ge 2 ]; do sleep 60; done
V=(); for f in repeat2 repeat3 re2 docstring; do V+=("c7:c7-$f-{set}-s{k}" "sc:sc-$f-{set}-s{k}" "both:sc-$f-{set}-s{k},c7-$f-{set}-s{k}"); done
log "START E127 score"
(cd $ROOT/outputs-45 && $ROOT/.venv5/bin/python $O/e125score47.py "${V[@]}" 2>&1 | grep AVG > $O/score-e127.log) \
  && log "DONE E127 score: $(tr '\n' ';' < $O/score-e127.log | cut -c1-1500)" || log "FAIL E127 score"
