#!/bin/bash
# E389: other settings for the plain completions of Coder-7B (temperature 0.4 / 0.6 / 1.0 / 1.2 with eight examples; 4 / 16 / 32 examples with temperature 0.8), disputed labelled and practice tasks, 40 programs each
$VP ../e389/gen389.py Qwen/Qwen2.5-Coder-7B-Instruct c03e6d358207e414f1eca0bb1891e29f1db0e242 t10=in_k8.jsonl:1.0 t06=in_k8.jsonl:0.6 k16=in_k16.jsonl:0.8 k4=in_k4.jsonl:0.8 t12=in_k8.jsonl:1.2 t04=in_k8.jsonl:0.4 k32=in_k32.jsonl:0.8
