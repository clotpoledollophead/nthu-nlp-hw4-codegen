#!/bin/bash
# think89.sh PART (0 or 1): waits until fill89.sh has written todo/think.jsonl and answers its half with the notebook's own thinking worker. Written with Claude.
cd "$(dirname "$0")"; until [ -e think_ready ]; do sleep 2; done; s=a; [ $1 = 1 ] && s=b; ../../.venv-vllm/bin/python store/qwen_worker.py todo/think.jsonl store/think_$s.jsonl $1 2 8192 Qwen/Qwen3.5-9B c202236235762e1c871ad0ccb60c8ee5ba337b9a
