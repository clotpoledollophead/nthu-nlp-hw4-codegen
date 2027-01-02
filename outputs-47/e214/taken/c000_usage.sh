#!/bin/bash
# E434: how the collection uses a word (var94.py, step with_usage): Qwen3.5-9B, the notebook's own comparison worker, for the comparisons in which the 7B's completions prefer the other result. Written with Claude.
cd ../v89nb; export OPENBLAS_NUM_THREADS=1 TAG=_u1 SRC=../e434/src434.py; f=../e434/in434.jsonl
$PY - <<'P'
import json, random
D = {}
for m in ("orig", "short2", "style", "test"):
    for l in open(f"todo_u1/{m}_with_usage.jsonl"): D[json.loads(l)["id"]] = l
L = [D[i] for i in sorted(D)]; random.Random(434).shuffle(L); open("../e434/in434.jsonl", "w").write("".join(L)); print(len(L), "prompts")
P
$VP ../e424/compare_worker.py $f store/with_usage@_u1.jsonl verdicts $Q35 || exit 1
p=(); for m in test orig style short2; do CUDA_VISIBLE_DEVICES= $PY -W ignore collect89.py $m > cache/log_u1_$m.log 2>&1 & p+=($!); done; for x in ${p[@]}; do wait $x; done; grep -H 'missing:' cache/log_u1_*.log
$PY -W ignore ../e434/eval434.py > ../e434/eval434.txt; cat ../e434/eval434.txt
