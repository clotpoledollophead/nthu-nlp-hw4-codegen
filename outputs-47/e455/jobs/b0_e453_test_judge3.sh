#!/bin/bash
# E453: the same comparisons for the test tasks, Qwen3-8B judges (only after a rule has passed on the known tasks). Written with Claude.
$VP ../e424/compare_worker.py ../e453/in_judge_q35_test.jsonl ../e453/out_judge_q35.jsonl verdicts $Q3
