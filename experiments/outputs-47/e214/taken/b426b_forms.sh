#!/bin/bash
# E426 (second start, the first one had too many stop texts): three program forms with eight solved tasks in front, 40 programs per task. Coder-7B. Written with Claude.
$VP ../e426/worker426.py Qwen/Qwen2.5-Coder-7B-Instruct c03e6d358207e414f1eca0bb1891e29f1db0e242 40 ../e426/in_header.jsonl ../e426/raw_header.jsonl ../e426/in_page.jsonl ../e426/raw_page.jsonl ../e426/in_middle.jsonl ../e426/raw_middle.jsonl
