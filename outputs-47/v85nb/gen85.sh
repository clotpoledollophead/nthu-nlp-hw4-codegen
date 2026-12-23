#!/bin/bash
# V85: run the pipeline notebook once with the saved answers; only prompts without a saved answer are generated (GPU $1). Everything goes to run_gen/. Written with Claude.
cd "$(dirname "$0")" || exit 1; R=$(cd ../..; pwd); G=${1:-0}
say() { echo "$(date '+%m-%d %H:%M') $*" | tee -a gen85.log ../status.log; }
say "gen85: started on GPU $G"
env PYTHONWARNINGS=ignore HF_HUB_OFFLINE=1 HW4_SKIP_INSTALL=1 HW4_VLLM_PYTHON=$R/.venv-vllm/bin/python HW4_DATA_DIR=$R/data HW4_OUTPUT_DIR=$PWD/run_gen HW4_REUSE_DIR=$PWD/reuse CUDA_VISIBLE_DEVICES=$G \
  $R/.venv5/bin/python -m nbconvert --to notebook --execute gen.ipynb --output gen_executed.ipynb --ExecutePreprocessor.timeout=-1 --ExecutePreprocessor.kernel_name=python3 > gen_exec.log 2>&1
say "gen85: notebook exit $?"
