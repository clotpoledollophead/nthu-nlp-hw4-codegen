#!/bin/bash
# E453: Qwen3.5-9B judges after Qwen3-8B spoke, known tasks only, one round of explanations (answers that exist are skipped). Written with Claude.
$VP ../e424/compare_worker.py ../e453/in_judge_q3_known.jsonl ../e453/out_judge_q3.jsonl verdicts $Q35
