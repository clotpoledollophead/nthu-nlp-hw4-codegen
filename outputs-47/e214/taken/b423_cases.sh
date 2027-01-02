#!/bin/bash
# E423: one letter after about 100 solved comparisons, results (R) and programs (C), three models. Written with Claude.
$VP ../e423/worker423.py $Q35 32768 ../e423/in_R.jsonl ../e423/out_R_Q35.jsonl ../e423/in_C.jsonl ../e423/out_C_Q35.jsonl
$VP ../e423/worker423.py $Q3 32768 ../e423/in_R.jsonl ../e423/out_R_Q3.jsonl ../e423/in_C.jsonl ../e423/out_C_Q3.jsonl
$VP ../e423/worker423.py Qwen/Qwen2.5-Coder-7B-Instruct c03e6d358207e414f1eca0bb1891e29f1db0e242 32768 ../e423/in_R.jsonl ../e423/out_R_7B.jsonl ../e423/in_C.jsonl ../e423/out_C_7B.jsonl
