#!/bin/bash
# E382 (first part): Seed-Coder-8B-Instruct writes the same programs as Coder-7B (chat prompt of step 1 and the solved-examples form of step 8, 40 each) for the practice set
S=/workspace/hf_cache/models/Seed-Coder-8B-Instruct
$VP ../e240/gen240.py P1 ../e382/in_plain_prac.jsonl ../e382/seed_plain_prac.jsonl $S main none 40 0.8 && $VP ../e235/gen235.py ../e382/in_chat_prac.jsonl ../e382/seed_chat_prac.jsonl $S - none 40 0.8
