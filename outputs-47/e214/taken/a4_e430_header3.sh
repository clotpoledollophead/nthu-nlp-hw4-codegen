#!/bin/bash
# E430: the same prompts, Qwen3-8B; 24 programs per task (before any output: 24 instead of 40). Written with Claude.
$VP ../e430/worker430.py $Q3 8192 24 ../e426/in_header.jsonl ../e430/raw_header3.jsonl
