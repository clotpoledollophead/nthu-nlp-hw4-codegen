#!/bin/bash
# E456: Qwen3.5-9B thinks after Qwen3-8B spoke for both results. Written with Claude.
$VP ../e452/worker452.py ../e456/in_slow_q3.jsonl ../e456/out_slow_q3.jsonl 6144 1024 10240 $Q35
