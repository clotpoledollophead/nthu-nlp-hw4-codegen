#!/bin/bash
# The first way of the report (question 4): somebody who has nothing but the notebook and the competition data runs it as it is. No GPU; the model folder is empty and downloads are blocked, so
# a run that needed a model would stop. The packages come from .venv5, so the install lines are skipped. Usage: saved.sh EMPTY_FOLDER [NOTEBOOK] (default: the one in the zip). Written with Claude.
H=$(cd "$(dirname "$0")"; pwd); R=$(cd "$H/../../../.."; pwd); N=${2:+$(realpath "$2")}; mkdir -p "${1:?folder}/hf"; cd "$1" || exit 1; [ ! -e out ] || { echo "$1/out exists"; exit 1; }
if [ -n "$N" ]; then cp "$N" NLP_HW4_NTHU_115065538.ipynb; else unzip -q "$R/NLP_HW4_NTHU_115065538.zip"; fi; ls
unset HW4_REUSE_DIR HW4_SMOKE; export PATH=$R/.venv5/bin:$PATH PYTHONWARNINGS=ignore HF_HOME=$PWD/hf HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES= HW4_SKIP_INSTALL=1
export HW4_DATA_DIR=$R/data HW4_OUTPUT_DIR=$PWD/out
jupyter nbconvert --to notebook --execute NLP_HW4_NTHU_115065538.ipynb --output executed.ipynb > saved.log 2>&1
echo "exit $?"; tail -1 saved.log | cut -c1-300; for f in submission.csv:final/submission.csv submission_second.csv:final/submission_second.csv submission_v87.csv:versions/v087.csv; do
  cmp "out/${f%%:*}" "$R/submissions/${f##*:}" && echo "${f%%:*} is byte-identical to ${f##*:}"; done; echo "files in the model folder: $(find hf -type f | wc -l)"; date
