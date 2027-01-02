#!/bin/bash
# E441: the programs of E432 scored by Qwen3.5-9B (log-probability after solved tasks; the notebook's worker, kind "reverse"). Written with Claude.
$VP ../e424/compare_worker.py ../e441/in441.jsonl ../e441/out_q35.jsonl reverse $Q35
