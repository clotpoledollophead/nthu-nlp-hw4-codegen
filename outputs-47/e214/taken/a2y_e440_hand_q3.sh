#!/bin/bash
# E440: the same prompts, Qwen3-8B. Written with Claude.
cd ../v89nb && $VP store/qwen_worker.py todo_h40/hand_qwen3_think.jsonl "store/hand_qwen3_think@_h40.jsonl" 0 1 9216 $Q3
