#!/bin/bash
# E440: results worked out by hand for the exact descriptions on which all programs agree (test and labelled tasks; the prompt of step 8b, four samples), Qwen3.5-9B. Written with Claude.
cd ../v89nb && $VP store/qwen_worker.py todo_h40/hand_qwen35_think.jsonl "store/hand_qwen35_think@_h40.jsonl" 0 1 9216 $Q35
