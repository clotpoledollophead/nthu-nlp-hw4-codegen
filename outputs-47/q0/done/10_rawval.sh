for m in 7b qwen3 qwen3.5; do
  free
  q73 ../v78/raw_in.jsonl ../v78/raw_val_$m.jsonl --pre ../v78/pre.json --ids ../v78/ids_val.txt --model $m --mode raw --n 20 --max 512 --ctx 4096 --chunk 134 > ../v78/raw_val_$m.log 2>&1 \
    && log "V78x plain-text samples $m validation done: $(wc -l < ../v78/raw_val_$m.jsonl) tasks" || log "V78x plain-text $m validation FAILED"
done
