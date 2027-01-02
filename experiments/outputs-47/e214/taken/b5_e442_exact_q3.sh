#!/bin/bash
# E442: the same prompts, Qwen3-8B; 24 programs per task. Written with Claude.
$VP ../e430/worker430.py $Q3 8192 24 ../e442/in_header.jsonl ../e442/raw_header3.jsonl
