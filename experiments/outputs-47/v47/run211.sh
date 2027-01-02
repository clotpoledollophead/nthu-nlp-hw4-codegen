#!/bin/bash
# E211: the official V80 notebook run completely from scratch (no HW4_REUSE_DIR): every model answer is generated again on both GPUs, about 7 hours. Writes only into
# outputs-47/v80full; the official notebook and its saved outputs stay as they are. Starts after E209 and E210 have left the GPUs. Resumable. Written with Claude.
cd "$(dirname "$0")" || exit 1; R=$(cd ../..; pwd); D=$R/outputs-47/v80full; mkdir -p $D/run_nb
say() { echo "$(date '+%m-%d %H:%M') $*" | tee -a $D/run211.log ../status.log; }
say "run211: waiting for E209 and E210"
while tmux has-session -t e209 2> /dev/null || tmux has-session -t e210 2> /dev/null; do sleep 5; done
for i in 0 1; do until [ "$(nvidia-smi -i $i --query-gpu=memory.used --format=csv,noheader,nounits)" -lt 1000 ]; do sleep 5; done; done
say "run211: full run of the V80 notebook started"
cd $R/outputs-47/v80nb && env -u HW4_REUSE_DIR PYTHONWARNINGS=ignore HF_HUB_OFFLINE=1 HW4_SKIP_INSTALL=1 HW4_VLLM_PYTHON=$R/.venv-vllm/bin/python HW4_DATA_DIR=$R/data HW4_OUTPUT_DIR=$D/run_nb CUDA_VISIBLE_DEVICES=0,1 \
  $R/.venv5/bin/python -m nbconvert --to notebook --execute nb80.ipynb --output full_executed.ipynb --output-dir $D --ExecutePreprocessor.timeout=-1 --ExecutePreprocessor.kernel_name=python3 > $D/exec.log 2>&1
say "run211: notebook exit $?, $(ls $D/run_nb/*_out.jsonl $D/run_nb/coder_*.jsonl 2> /dev/null | wc -l) answer files"
$R/.venv5/bin/python - $R/outputs-47/submission-v80.csv $D/run_nb/submission.csv <<'P' 2>&1 | tee -a $D/run211.log
import csv, json, sys
csv.field_size_limit(10**9); A, B = ({r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open(p))} for p in sys.argv[1:3])
D = [t for t in A if A[t] != B.get(t)]; print(f"full run against V80: {len(A) - len(D)} of {len(A)} tasks equal; different: {' '.join(t.split('/')[-1] for t in D)}")
P
say "run211: all done"
