#!/bin/bash
# E376: the whole notebook with another seed on both GPUs. The 7B's programs of step 1 are taken from run/ if job376_coder.sh has written them; an interrupted run goes on where it stopped. Written with Claude.
cd "$(dirname "$0")" || exit 1; R=$(cd ../..; pwd); mkdir -p run
export PYTHONWARNINGS=ignore HF_HUB_OFFLINE=1 HW4_SKIP_INSTALL=1 HW4_DATA_DIR=$R/data HW4_OUTPUT_DIR=$PWD/run HW4_SEED=3026 HW4_VLLM_PYTHON=$R/.venv-vllm/bin/python CUDA_VISIBLE_DEVICES=0,1
unset HW4_REUSE_DIR
$R/.venv5/bin/python -m nbconvert --to notebook --execute nb376.ipynb --output nb376_executed.ipynb --ExecutePreprocessor.timeout=-1 --ExecutePreprocessor.kernel_name=python3; e=$?
echo "notebook exit $e"; [ $e = 0 ] && cp run/submission.csv ../submission-e376-seed3026.csv; exit $e
