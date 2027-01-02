#!/bin/bash
# E444: the same prompts, Qwen3-8B. Written with Claude.
$VP ../e430/worker430.py $Q3 8192 5 ../e430/in_rand_header.jsonl ../e444/raw_rand3.jsonl 24 ../e426/in_page.jsonl ../e444/raw_page3.jsonl 24 ../e430/in_names.jsonl ../e444/raw_names3.jsonl
