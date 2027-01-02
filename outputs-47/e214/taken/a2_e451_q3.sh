#!/bin/bash
# E451: Qwen3-8B, same prompts. Written with Claude.
$VP ../e430/worker430.py $Q3 8192 24 ../e451/in_file.jsonl ../e451/raw_file3.jsonl 24 ../e451/in_calls.jsonl ../e451/raw_calls3.jsonl
