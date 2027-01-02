#!/bin/bash
# E459, known tasks: Qwen3-8B as the judge. Waits (at most 30 minutes) for the descriptions of the other job. Written with Claude.
for i in $(seq 360); do [ -s ../e459/in_judge.jsonl ] && break; sleep 5; done
$VP ../e424/compare_worker.py ../e459/in_judge.jsonl ../e459/out_judge_by_q3.jsonl verdicts $Q3
