#!/bin/bash
# E368: Coder-7B continues a tutorial-style page for every short description (labelled tasks, test, practice set), three forms, 40 programs each
for k in header page recite; do $VP ../e240/gen240.py P1 ../e368/in_$k.jsonl ../e368/raw_$k.jsonl Qwen/Qwen2.5-Coder-7B-Instruct c03e6d358207e414f1eca0bb1891e29f1db0e242 none 40 0.8; $PY -W ignore ../e368/make368.py finish $k; done
