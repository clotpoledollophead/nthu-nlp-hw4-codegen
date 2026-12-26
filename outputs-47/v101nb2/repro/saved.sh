#!/bin/bash
# The first way to reproduce the submission, with the commands of the report (question 4): saved answers out of the archive, no GPU. The model folder is empty and downloads are blocked, so a run that
# needed a model would stop. Usage: saved.sh EMPTY_FOLDER (packages come from .venv5). Written with Claude.
H=$(cd "$(dirname "$0")"; pwd); R=$(cd "$H/../../.."; pwd); W=${1:?folder}; mkdir -p "$W/hf"; cd "$W" || exit 1; [ ! -e out ] || { echo "$W/out exists"; exit 1; }
cp "$R/NLP_HW4_NTHU_115065538.ipynb" "$H/../saved_answers.tar.xz" .
export PATH=$R/.venv5/bin:$PATH HF_HOME=$W/hf HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=
tar -xf saved_answers.tar.xz
export HW4_SKIP_INSTALL=1 HW4_REUSE_DIR=$PWD/saved_answers
export HW4_DATA_DIR=$R/data HW4_OUTPUT_DIR=$PWD/out
jupyter nbconvert --to notebook --execute NLP_HW4_NTHU_115065538.ipynb --output executed.ipynb > saved.log 2>&1
echo "exit $?"; tail -2 saved.log | cut -c1-300; md5sum out/submission*.csv; md5sum "$R/outputs-47/submission-v101.csv" "$R/outputs-47/e420/second101_order.csv"; find hf -type f | wc -l; date
