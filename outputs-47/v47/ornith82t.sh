#!/bin/bash
# E206: Ornith-1.5-9B on dev + test with the prompts Qwen3.5-9B got, then V82 = the V80 notebook with Ornith's answers instead of Qwen3.5-9B's.
# Backup for the second final submission (validation 115/128, same as V77). Written with Claude.
cd "$(dirname "$0")" || exit 1; D=$(cd ../v82; pwd); R=$(cd ../..; pwd)
say() { echo "$(date '+%m-%d %H:%M') $*" | tee -a $D/ornith_test.log ../status.log; }
say "ornith82t: Ornith-1.5-9B on $(wc -l < $D/ornt_in.jsonl) dev + test tasks started"
for i in 0 1; do CUDA_VISIBLE_DEVICES=$i $R/.venv-vllm/bin/python q82.py $D/ornt_in.jsonl $D/ornt.$i.jsonl --model ornith --part $i/2 > $D/ornt.$i.log 2>&1 & done; wait
N=$(cat $D/ornt.?.jsonl | wc -l); say "ornith82t: $N answers of $(wc -l < $D/ornt_in.jsonl) prompts"; [ "$N" = "$(wc -l < $D/ornt_in.jsonl)" ] || exit 1
mkdir -p $D/reuse $D/run_nb; for f in ../v80nb/reuse/*.jsonl; do [ "$(basename $f)" = qwen35_out.jsonl ] || cp -L "$f" $D/reuse/; done; cat $D/ornt.0.jsonl $D/ornt.1.jsonl > $D/reuse/qwen35_out.jsonl
cd ../v80nb && PYTHONWARNINGS=ignore HW4_SKIP_INSTALL=1 HW4_DATA_DIR=$R/data HW4_OUTPUT_DIR=$D/run_nb HW4_REUSE_DIR=$D/reuse CUDA_VISIBLE_DEVICES= $R/.venv5/bin/python -m nbconvert --to notebook --execute nb80.ipynb --output nb82_executed.ipynb --output-dir $D --ExecutePreprocessor.timeout=-1 --ExecutePreprocessor.kernel_name=python3 > $D/nb82.log 2>&1
say "ornith82t: notebook exit $?"
