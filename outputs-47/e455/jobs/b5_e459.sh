#!/bin/bash
# E459: Qwen3.5-9B describes both programs without seeing the task's description, then Qwen3.5-9B and Qwen3-8B compare the results as in step 9. Written with Claude.
W="$VP ../e424/compare_worker.py"; S=../e459
$W $S/in_write.jsonl $S/out_write.jsonl answers $Q35 && python3 $S/make459.py judge && $W $S/in_judge.jsonl $S/out_judge_by_q35.jsonl verdicts $Q35 && $W $S/in_judge.jsonl $S/out_judge_by_q3.jsonl verdicts $Q3
