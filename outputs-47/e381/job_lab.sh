#!/bin/bash
# E381 (b): Qwen3.5-9B grades both results from 1 to 20 on three separate criteria (lab)
$VP ../e381/worker381.py ../e381/in381_lab.jsonl ../e381/out381_lab.jsonl $Q35
