#!/bin/bash
# E376, step 1 with another seed: part $1 (0 or 1) of the 7B's programs, about 50 minutes on one GPU. Written with Claude.
cd "$(dirname "$0")" || exit 1; R=$(cd ../..; pwd); mkdir -p run
export PYTHONWARNINGS=ignore HF_HUB_OFFLINE=1 HW4_SKIP_INSTALL=1 HW4_DATA_DIR=$R/data HW4_OUTPUT_DIR=$PWD/run HW4_SEED=3026 HW4_VLLM_PYTHON=$R/.venv-vllm/bin/python
$R/.venv5/bin/python coder376.py nb376.ipynb $1
