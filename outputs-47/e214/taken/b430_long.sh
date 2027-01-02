#!/bin/bash
# E430: continuations after 100 random solved tasks (one long file) and after eight solved tasks whose author's program differs from the sentence. Coder-7B. Written with Claude.
$VP ../e430/worker430.py Qwen/Qwen2.5-Coder-7B-Instruct c03e6d358207e414f1eca0bb1891e29f1db0e242 24576 40 ../e430/in_hundred.jsonl ../e430/raw_hundred.jsonl 8 ../e430/in_quirk.jsonl ../e430/raw_quirk.jsonl
