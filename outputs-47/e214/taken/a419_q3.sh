#!/bin/bash
# E419: kept or rewritten, many examples. One-token readings of $Q3. Written with Claude.
F=""; for n in 40 120; do for r in 0 1 2; do F="$F ../e419/in_n${n}_$r.jsonl ../e419/out_n${n}_${r}_Q3.jsonl"; done; done
$VP ../e419/worker419.py $Q3 24576 $F
