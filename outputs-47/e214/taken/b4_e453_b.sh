#!/bin/bash
# E453: Qwen3.5-9B speaks for both results, Qwen3-8B judges. Written with Claude.
$VP ../e424/compare_worker.py ../e453/in_speak.jsonl ../e453/out_speak_q35.jsonl answers $Q35 && python3 ../e453/make453.py judge q35 && $VP ../e424/compare_worker.py ../e453/in_judge_q35.jsonl ../e453/out_judge_q35.jsonl verdicts $Q3
