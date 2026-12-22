q73 ../v77/bf_in.jsonl ../v77/bf_q35.jsonl --ids ../v77/ids_search.txt --model qwen3.5 --mode think --n 2 --ctx 9216 --chunk 42 --until 05:45 > ../v77/bf_q35.log 2>&1 \
  && log "V77 brute force (Qwen3.5-9B, search tasks) done: $(wc -l < ../v77/bf_q35.jsonl) tasks" || log "V77 brute force (Qwen3.5-9B) FAILED"
