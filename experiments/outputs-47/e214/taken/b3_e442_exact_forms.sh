#!/bin/bash
# E442: exact descriptions, Coder-7B continues files with eight solved tasks that have an exact description (header, page, middle) and the form without a sentence (names). Written with Claude.
$VP ../e430/worker430.py Qwen/Qwen2.5-Coder-7B-Instruct c03e6d358207e414f1eca0bb1891e29f1db0e242 8192 40 ../e442/in_header.jsonl ../e442/raw_header.jsonl 40 ../e442/in_page.jsonl ../e442/raw_page.jsonl 40 ../e442/in_middle.jsonl ../e442/raw_middle.jsonl 40 ../e442/in_names.jsonl ../e442/raw_names.jsonl
