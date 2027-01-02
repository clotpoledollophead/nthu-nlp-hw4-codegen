#!/bin/bash
# E430: form middle after eight random solved tasks; names only; the 24 most similar solved tasks. Coder-7B. Written with Claude.
$VP ../e430/worker430.py Qwen/Qwen2.5-Coder-7B-Instruct c03e6d358207e414f1eca0bb1891e29f1db0e242 8192 8 ../e430/in_rand_middle.jsonl ../e430/raw_rand_middle.jsonl 40 ../e430/in_names.jsonl ../e430/raw_names.jsonl 40 ../e430/in_near24.jsonl ../e430/raw_near24.jsonl
