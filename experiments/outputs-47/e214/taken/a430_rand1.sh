#!/bin/bash
# E430: continuations after eight random solved tasks (five fixed sets, eight programs each), forms header and page. Coder-7B. Written with Claude.
$VP ../e430/worker430.py Qwen/Qwen2.5-Coder-7B-Instruct c03e6d358207e414f1eca0bb1891e29f1db0e242 8192 8 ../e430/in_rand_header.jsonl ../e430/raw_rand_header.jsonl 8 ../e430/in_rand_page.jsonl ../e430/raw_rand_page.jsonl
