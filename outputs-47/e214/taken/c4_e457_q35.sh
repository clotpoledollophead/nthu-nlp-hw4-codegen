#!/bin/bash
# E457: Qwen3.5-9B writes other readings of the precise descriptions. Written with Claude.
$VP ../e452/worker452.py ../e457/in457.jsonl ../e457/out457_q35.jsonl 2048 2560 8192 $Q35
