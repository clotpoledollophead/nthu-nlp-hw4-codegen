#!/bin/bash
# E424: the same prompts, Qwen3-8B. Written with Claude.
$VP ../v89nb/store/qwen_worker.py ../e424/in424.jsonl ../e424/out_q3.jsonl 0 1 $((6144 + 1024 + 6144)) $Q3
