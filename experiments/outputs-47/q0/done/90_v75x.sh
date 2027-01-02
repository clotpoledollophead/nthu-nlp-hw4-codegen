[ -e ../v75/stop ] || { q73 ../v75/solve.jsonl ../v75/ans.p0.jsonl --ids ../v75/ids0.txt --model qwen3 --mode think --n 1 --ctx 9216 --chunk 201 --until 05:20 > ../v75/ans.p0b.log 2>&1 \
  && log "V75x part 0 finished: $(wc -l < ../v75/ans.p0.jsonl) answers" || log "V75x part 0 (resumed) FAILED"; }
