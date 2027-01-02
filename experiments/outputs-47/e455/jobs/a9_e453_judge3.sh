#!/bin/bash
# E453: Qwen3-8B judges after Qwen3.5-9B spoke, known tasks only, one round of explanations. Written with Claude.
$VP ../e424/compare_worker.py ../e453/in_judge_q35_known.jsonl ../e453/out_judge_q35.jsonl verdicts $Q3
