#!/bin/bash
# E382 (second part): the same for the test: 40 plain programs for the 256 short descriptions, 40 chat programs for all 600 tasks (short ones first)
S=/workspace/hf_cache/models/Seed-Coder-8B-Instruct
$VP ../e240/gen240.py P1 ../e382/in_plain_test.jsonl ../e382/seed_plain_test.jsonl $S main none 40 0.8 && $VP ../e235/gen235.py ../e382/in_chat_test.jsonl ../e382/seed_chat_test.jsonl $S - none 40 0.8
