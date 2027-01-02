# E401, second stage: only if rule 1 is passed (eval401.py ends with exit code 0): all other comparisons of the short descriptions (practice set, labelled tasks, test). Written with Claude.
export OPENBLAS_NUM_THREADS=1 DROP="143 159 452 857 838"
if $PY -W ignore ../e401/eval401.py ../e401/out401.jsonl > ../e401/rule1.txt 2>&1; then echo "rule 1 passed"; $VP ../e401/judge401.py ../e401/pool401.json ../e401/ask401.json ../e401/out401.jsonl 2; else echo "rule 1 not passed or no answers: stop"; tail -n 3 ../e401/rule1.txt | cut -c1-300; fi
