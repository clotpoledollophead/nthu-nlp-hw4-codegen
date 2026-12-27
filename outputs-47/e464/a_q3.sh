#!/bin/bash
# E464 on the other GPU: Qwen3-8B, the same, then Coder-7B on task 603. Written with Claude.
$VP ../e452/worker452.py ../e464/in_know.jsonl ../e464/know_q3.jsonl 4096 2560 12288 $Q3
$VP ../e424/compare_worker.py ../e464/in_slip.jsonl ../e464/slip_q3.jsonl answers $Q3
$VP ../e424/compare_worker.py ../e464/in_know7b.jsonl ../e464/know_7b.jsonl programs Qwen/Qwen2.5-Coder-7B-Instruct c03e6d358207e414f1eca0bb1891e29f1db0e242
