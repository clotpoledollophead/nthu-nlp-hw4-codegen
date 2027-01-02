#!/bin/bash
# E424: programs with thinking after twelve solved tasks, Qwen3.5-9B. Written with Claude.
$VP ../v89nb/store/qwen_worker.py ../e424/in424.jsonl ../e424/out_q35.jsonl 0 1 $((6144 + 1024 + 6144)) $Q35
