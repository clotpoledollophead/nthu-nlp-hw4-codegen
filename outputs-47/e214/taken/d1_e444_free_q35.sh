#!/bin/bash
# E444: Qwen3.5-9B without its chat format: header form after eight random solved tasks (five fixed sets, five programs each), page form after the eight most similar ones (24 programs), the form without a sentence (24 programs). Written with Claude.
$VP ../e430/worker430.py $Q35 8192 5 ../e430/in_rand_header.jsonl ../e444/raw_rand35.jsonl 24 ../e426/in_page.jsonl ../e444/raw_page35.jsonl 24 ../e430/in_names.jsonl ../e444/raw_names35.jsonl
