until [ "$(wc -l < ../v75/ans.p0.jsonl)" -ge 402 ]; do sleep 3; done
log "V75x part 0 paused after the validation tasks (short plain-text runs go first)"
for p in 778675 778753; do ps -o args= -p $p | grep -qE "q73.py ../v75/solve.jsonl ../v75/ans.p0|EngineCore" && kill $p; sleep 4; done
