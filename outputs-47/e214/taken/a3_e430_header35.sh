#!/bin/bash
# E430: the header form with the eight most similar solved tasks (E426), continued by Qwen3.5-9B without its chat format; 24 programs per task (12-26 evening, before any output: 24 instead of 40). Written with Claude.
$VP ../e430/worker430.py $Q35 8192 24 ../e426/in_header.jsonl ../e430/raw_header35.jsonl
