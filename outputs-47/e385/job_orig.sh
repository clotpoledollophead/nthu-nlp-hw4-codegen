#!/bin/bash
# E385: the author question of E333 (same prompts) answered by Qwen3-8B and Coder-7B, labelled short descriptions first
W=../v89nb/tmp89_test_t333/compare_worker.py; $VP $W ../v89nb/todo_au2/author_room.jsonl ../e385/out_orig_q3.jsonl "long verdicts" $Q3 && $VP $W ../v89nb/todo_au2/author_room.jsonl ../e385/out_orig_7b.jsonl "long verdicts" Qwen/Qwen2.5-Coder-7B-Instruct c03e6d358207e414f1eca0bb1891e29f1db0e242
