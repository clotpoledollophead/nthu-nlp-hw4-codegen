#!/bin/bash
# E407, rule 1: Coder-7B answers the quick comparisons of the labelled short descriptions (the prompts of Qwen3.5-9B, unchanged). Written with Claude.
$VP ../v89nb/store/compare_worker.py ../e407/in407_orig.jsonl ../e407/out407_orig.jsonl verdicts Qwen/Qwen2.5-Coder-7B-Instruct c03e6d358207e414f1eca0bb1891e29f1db0e242
