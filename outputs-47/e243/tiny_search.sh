#!/bin/bash
# Code test of the search with tiny random models on the CPU. Written with Claude.
cd "$(dirname "$0")"; export HF_HUB_OFFLINE=1 TINY=1 SETTINGS=3 OMP_NUM_THREADS=4 CUDA_VISIBLE_DEVICES="" PYTHONPATH=pkgs
timeout 200 ../../.venv-vllm/bin/python search243.py 0 1 1 2>&1 | grep -v "Warn\|warn" | tail -9 | cut -c1-330; timeout 200 ../../.venv-vllm/bin/python search243.py 0 1 2 2>&1 | grep -v "Warn\|warn" | tail -4 | cut -c1-200
