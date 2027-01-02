#!/bin/bash
# E444: the page form after the eight most similar solved tasks (24 programs) and after random ones (five fixed sets, five programs each), Qwen3.5-9B without its chat format. Written with Claude.
$VP ../e430/worker430.py $Q35 8192 24 ../e426/in_page.jsonl ../e444/raw_page35.jsonl 5 ../e430/in_rand_page.jsonl ../e444/raw_randpage35.jsonl
