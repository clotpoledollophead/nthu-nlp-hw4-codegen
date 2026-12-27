#!/bin/bash
# E456: Qwen3-8B thinks after Qwen3.5-9B spoke for both results. Written with Claude.
$VP ../e452/worker452.py ../e456/in_slow_q35.jsonl ../e456/out_slow_q35.jsonl 6144 1024 10240 $Q3
