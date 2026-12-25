#!/bin/bash
# The notebook with a free seed must give version 94's file from the saved answers (CPU only, about 10 minutes). Usage: saved376.sh NOTEBOOK. Written with Claude.
cd "$(dirname "$0")" || exit 1; R=$(cd ../..; pwd); mkdir -p run_saved
export PYTHONWARNINGS=ignore HF_HUB_OFFLINE=1 HW4_SKIP_INSTALL=1 HW4_DATA_DIR=$R/data HW4_OUTPUT_DIR=$PWD/run_saved HW4_REUSE_DIR=$R/outputs-47/v94nb/reuse_final CUDA_VISIBLE_DEVICES=
$R/.venv5/bin/python -m nbconvert --to notebook --execute "$1" --output saved376_executed.ipynb --ExecutePreprocessor.timeout=-1 --ExecutePreprocessor.kernel_name=python3 > saved376.log 2>&1; echo "exit $?"
cmp run_saved/submission.csv ../submission-v94.csv && echo "same file as version 94"; grep -o "[a-z0-9_]*: [1-9][0-9]* of [0-9]* prompts to [a-z]*" saved376_executed.ipynb | head
