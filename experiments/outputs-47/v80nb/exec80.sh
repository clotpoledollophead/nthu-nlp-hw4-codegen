#!/bin/bash
# Execute the V80 notebook with the saved model answers (no GPU used): nb80.ipynb -> nb80_executed.ipynb
cd "$(dirname "$0")"; R=$(cd ../..; pwd)
export PYTHONWARNINGS=ignore HW4_SKIP_INSTALL=1 HW4_DATA_DIR=$R/data HW4_OUTPUT_DIR=$PWD/run_nb HW4_REUSE_DIR=$PWD/reuse CUDA_VISIBLE_DEVICES=
$R/.venv5/bin/python -m nbconvert --to notebook --execute nb80.ipynb --output nb80_executed.ipynb --ExecutePreprocessor.timeout=-1 --ExecutePreprocessor.kernel_name=python3 > exec.log 2>&1
echo "exit $?" >> exec.log
