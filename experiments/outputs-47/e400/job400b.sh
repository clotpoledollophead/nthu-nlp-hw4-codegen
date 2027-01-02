# E400, second stage: only if rule 1 is passed (eval400.py ends with exit code 0): the same readings for all other comparisons (practice set, labelled tasks in both wordings, test). Written with Claude.
export OPENBLAS_NUM_THREADS=1 DROP="143 159 452 857 838"
if $PY -W ignore ../e400/eval400.py ../e400/early_lab.jsonl > ../e400/rule1.txt 2>&1; then echo "rule 1 passed"; $VP ../e400/early400.py ../e400/early_lab.jsonl ../e400/ask400b.json "short2 orig style test"; else echo "rule 1 not passed or no answers: stop"; tail -n 3 ../e400/rule1.txt | cut -c1-300; fi
