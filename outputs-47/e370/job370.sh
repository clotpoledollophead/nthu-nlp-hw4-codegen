#!/bin/bash
# E370: Coder-7B fills in the body between the header and the calls (middle), and continues a page with the solution first in C++ and then in Python (cpp); short descriptions (labelled tasks, test, practice set), 40 programs each
M="Qwen/Qwen2.5-Coder-7B-Instruct c03e6d358207e414f1eca0bb1891e29f1db0e242"
$VP ../e240/gen240.py P1 ../e370/in_middle.jsonl ../e370/raw_middle.jsonl $M none 40 0.8; $PY -W ignore ../e370/make370.py finish middle
$VP ../e370/gen370.py ../e370/in_cpp.jsonl ../e370/raw_cpp.jsonl $M 40 0.8 900 '\n## Exercise|\n## Solution in Java|\n## Explanation'; $PY -W ignore ../e370/make370.py finish cpp
