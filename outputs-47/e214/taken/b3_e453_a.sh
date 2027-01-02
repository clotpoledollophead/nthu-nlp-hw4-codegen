#!/bin/bash
# E453: Qwen3-8B speaks for both results, Qwen3.5-9B judges. Written with Claude.
$VP ../e424/compare_worker.py ../e453/in_speak.jsonl ../e453/out_speak_q3.jsonl answers $Q3 && python3 ../e453/make453.py judge q3 && $VP ../e424/compare_worker.py ../e453/in_judge_q3.jsonl ../e453/out_judge_q3.jsonl verdicts $Q35
