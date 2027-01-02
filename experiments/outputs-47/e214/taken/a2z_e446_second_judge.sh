#!/bin/bash
# E446: the quick comparisons of version 101 for exact descriptions (test, labelled tasks in exact wording, pairs with a known result), the same prompts, answered by Qwen3-8B. Written with Claude.
$VP ../e424/compare_worker.py ../e446/in446.jsonl ../e446/out446_q3.jsonl verdicts $Q3
