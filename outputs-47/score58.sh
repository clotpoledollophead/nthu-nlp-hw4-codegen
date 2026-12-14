#!/bin/bash
# Scores queue58 (E132 min-p / top-n-sigma grid) against V21, original and rwD descriptions, once both lanes end.
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; O=$ROOT/outputs-47
log() { echo "$(date -Is) $*" >> $O/status.log; }
until grep -q "Q58 c7 END" $O/status.log && grep -q "Q58 sc END" $O/status.log; do sleep 60; done
V=(); for c in minp10 minp15 mp10t20 mp20t20 mp20t30 mp05t15 mp20t15 ns10t10 ns10t15; do V+=("c7:c7-$c-{set}-s{k}"); done
for c in minp10 minp15 mp05t10 mp20t10 mp20t15 ns10t10; do V+=("sc:sc-$c-{set}-s{k}"); done
for c in minp15 mp10t20 mp20t20 mp20t30 ns10t15; do V+=("both:sc-minp10-{set}-s{k},c7-$c-{set}-s{k}"); done
V+=("both:sc-ns10t10-{set}-s{k},c7-ns10t15-{set}-s{k}" "both:sc-mp20t10-{set}-s{k},c7-mp20t20-{set}-s{k}")
log "START E132 score"
(cd $ROOT/outputs-45 && $ROOT/.venv5/bin/python $O/e125score47.py "${V[@]}" 2>&1 | grep AVG > $O/score-e132.log) \
  && log "DONE E132 score: $(tr '\n' ';' < $O/score-e132.log | cut -c1-1500)" || log "FAIL E132 score"
