#!/usr/bin/env bash
# V80 = V77 and V81 = V76, each with the search step (search80.py) with Qwen3-8B, 8 programs per matching task. Needs one GPU; about 5 minutes. Run after after79.sh:
#   bash outputs-47/v47/search80.sh
set -euo pipefail
cd "$(dirname "$0")"; D=../v80; mkdir -p "$D"
../../.venv5/bin/python search80.py prep "$D/in.jsonl"
CUDA_VISIBLE_DEVICES=${GPU:-0} ../../.venv-vllm/bin/python q47.py "$D/in.jsonl" "$D/q3.jsonl"
CUDA_VISIBLE_DEVICES="" ../../.venv5/bin/python search80.py eval "$D/q3.jsonl" "$D/q3_outputs.jsonl"
../../.venv5/bin/python apply80.py "$D/q3_outputs.jsonl" ../submission-v80.csv 8
../../.venv5/bin/python apply80.py "$D/q3_outputs.jsonl" ../submission-v81.csv 8 ../submission-v76.csv
cd .. && /usr/bin/python3 v47/diff78.py submission-v77.csv submission-v80.csv
