#!/bin/bash
# E419: kept or rewritten, 40 examples. One-token readings of $Q35. Written with Claude.
F=""; for r in 0 1 2; do F="$F ../e419/in_n40_$r.jsonl ../e419/out_n40_${r}_Q35.jsonl"; done
$VP ../e419/worker419.py $Q35 12288 $F
