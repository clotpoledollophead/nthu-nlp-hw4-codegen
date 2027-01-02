#!/bin/bash
# E424, second part: the same prompts without thinking, 40 programs per task and model (kind "programs" of the notebook's worker). Written with Claude.
$VP ../e424/compare_worker.py ../e424/in424.jsonl ../e424/quick_7b.jsonl programs Qwen/Qwen2.5-Coder-7B-Instruct c03e6d358207e414f1eca0bb1891e29f1db0e242
$VP ../e424/compare_worker.py ../e424/in424.jsonl ../e424/quick_q35.jsonl programs $Q35
$VP ../e424/compare_worker.py ../e424/in424.jsonl ../e424/quick_q3.jsonl programs $Q3
