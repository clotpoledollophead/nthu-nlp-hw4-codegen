#!/bin/bash
# E451: Qwen3.5-9B, same prompts. Written with Claude.
$VP ../e430/worker430.py $Q35 8192 24 ../e451/in_file.jsonl ../e451/raw_file35.jsonl 24 ../e451/in_calls.jsonl ../e451/raw_calls35.jsonl
