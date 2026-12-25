#!/bin/bash
# E390: Qwen3.5-9B says which further precise descriptions tell of steps (231 with an undisputed result), then writes eight exhaustive-search programs for every description with steps
$VP ../e390/compare_worker.py ../e390/in_ask.jsonl ../e390/out_ask.jsonl answers $Q35 && $PY -W ignore ../e390/make390.py search $(readlink -f ../e390)/out_ask.jsonl && $VP ../e390/qwen_worker.py ../e390/in_search.jsonl ../e390/out_search.jsonl 0 1 9728 $Q35
