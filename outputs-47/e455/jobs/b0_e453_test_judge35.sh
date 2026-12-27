#!/bin/bash
# E453: the same comparisons for the test tasks, Qwen3.5-9B judges (only after a rule has passed on the known tasks). Written with Claude.
$VP ../e424/compare_worker.py ../e453/in_judge_q3_test.jsonl ../e453/out_judge_q3.jsonl verdicts $Q35
