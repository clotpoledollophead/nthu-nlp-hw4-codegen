#!/bin/bash
# E465 on one GPU: task 603 with a general instruction and up to 12,288 tokens of thinking. Written with Claude.
$VP ../e452/worker452.py ../e465/in_fix.jsonl ../e465/fix_q35.jsonl 12288 3072 16384 $Q35
