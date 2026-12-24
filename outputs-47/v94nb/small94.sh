#!/bin/bash
# End-to-end test of the final notebook with the real models on 24 tasks (small94.py), on the GPU given by CUDA_VISIBLE_DEVICES. Written with Claude.
cd "$(dirname "$0")" || exit 1; R=$(cd ../..; pwd); $R/.venv5/bin/python small94.py prep $1 || exit 1
export PYTHONWARNINGS=ignore HF_HUB_OFFLINE=1 HW4_SKIP_INSTALL=1 HW4_DATA_DIR=$R/data HW4_OUTPUT_DIR=$PWD/run_small HW4_REUSE_DIR=$PWD/small_reuse HW4_VLLM_PYTHON=$R/.venv-vllm/bin/python
$R/.venv5/bin/python -m nbconvert --to notebook --execute nb94_small.ipynb --output nb94_small_executed.ipynb --ExecutePreprocessor.timeout=-1 --ExecutePreprocessor.kernel_name=python3; e=$?
echo "notebook exit $e"; [ $e = 0 ] && $R/.venv5/bin/python small94.py check; exit $e
