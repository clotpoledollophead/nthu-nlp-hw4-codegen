#!/bin/bash
# E452: Qwen3.5-9B writes other versions that a short description allows. Written with Claude.
$VP ../e452/worker452.py ../e452/in452.jsonl ../e452/out452_q35.jsonl 4096 2560 10240 $Q35
