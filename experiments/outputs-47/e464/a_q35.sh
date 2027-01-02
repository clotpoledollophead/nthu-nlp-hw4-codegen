#!/bin/bash
# E464 on one GPU: Qwen3.5-9B, what it knows about the term of task 603, then the slip question for every task. Written with Claude.
$VP ../e452/worker452.py ../e464/in_know.jsonl ../e464/know_q35.jsonl 4096 2560 12288 $Q35
$VP ../e424/compare_worker.py ../e464/in_slip.jsonl ../e464/slip_q35.jsonl answers $Q35
