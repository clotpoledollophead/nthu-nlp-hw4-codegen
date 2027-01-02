#!/bin/bash
# Execute the V85 notebook with the saved model answers (no GPU used): nb85.ipynb -> nb85_executed.ipynb. Written with Claude.
cd "$(dirname "$0")" || exit 1; R=$(cd ../..; pwd)
export PYTHONWARNINGS=ignore HF_HUB_OFFLINE=1 HW4_SKIP_INSTALL=1 HW4_DATA_DIR=$R/data HW4_OUTPUT_DIR=$PWD/run_nb HW4_REUSE_DIR=$PWD/reuse_final CUDA_VISIBLE_DEVICES=
$R/.venv5/bin/python -m nbconvert --to notebook --execute nb85.ipynb --output nb85_executed.ipynb --ExecutePreprocessor.timeout=-1 --ExecutePreprocessor.kernel_name=python3 > exec.log 2>&1
echo "exit $?" >> exec.log
