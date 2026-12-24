# V77 = V76 + rule group i (camel case): 4 checks for 411, then the CSV
D=../v77v
CUDA_VISIBLE_DEVICES=$G $VP q47.py $D/q7_redo.jsonl $D/q7_redo_out.jsonl --long > $D/q7.log 2>&1
if [ "$(wc -l < $D/q7_redo_out.jsonl)" = "$(wc -l < $D/q7_redo.jsonl)" ]; then
  cat $D/q7_redo_out.jsonl >> $D/q7_out.jsonl
  HW4_CLARIFY=74 HW4_SLOW=1 $PY vote47.py final --dir $D --rules77 --csv ../submission-v77.csv > $D/final.log 2>&1 \
    && log "V77 (camel-case rule) done: $(grep -h 'dev 31\|replaced' $D/final.log | tr '\n' ' ' | cut -c1-200)" || log "V77 FAILED: final"
else log "V77 FAILED: step 7 incomplete"; fi
