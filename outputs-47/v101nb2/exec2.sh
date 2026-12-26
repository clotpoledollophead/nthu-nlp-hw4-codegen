#!/bin/bash
# Execute the notebook with step 13 with the saved model answers (no GPU used): nb2.ipynb -> nb2_executed.ipynb. The answers of steps 1-6 are V87's, the others come from reuse2/ (../v89nb/collect89.py test strict with REUSE). Written with Claude.
cd "$(dirname "$0")" || exit 1; R=$(cd ../..; pwd); mkdir -p reuse_final run_nb; cp ../v87nb/reuse_final/*.jsonl reuse_final/; cp ../v88nb/reuse88/plain_out.jsonl reuse_final/; [ -e reuse2/wording_out.json ] || cp ../v92nb/reuse92/wording_out.json reuse2/; cp reuse2/*_out.json* reuse_final/; rm -f run_nb/*
export PYTHONWARNINGS=ignore HF_HUB_OFFLINE=1 HW4_SKIP_INSTALL=1 HW4_DATA_DIR=$R/data HW4_OUTPUT_DIR=$PWD/run_nb HW4_REUSE_DIR=$PWD/reuse_final CUDA_VISIBLE_DEVICES=
$R/.venv5/bin/python -m nbconvert --to notebook --execute nb2.ipynb --output nb2_executed.ipynb --ExecutePreprocessor.timeout=-1 --ExecutePreprocessor.kernel_name=python3 > exec.log 2>&1
echo "exit $?" >> exec.log; tail -2 exec.log; md5sum run_nb/submission*.csv; date
