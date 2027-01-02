#!/bin/bash
# The second way of the report (question 4): does the notebook run from scratch? In an empty folder the switch is set to USE_SAVED_ANSWERS = False and the cell with the saved answers is deleted. There
# is no GPU: a stand-in for vLLM (stub/) replays the recorded answers at every model call, everything else is real. Only the files of the two steps that load Coder-7B with transformers (steps 1 and 7)
# are put into the output folder beforehand. ../reuse_final is the unpacked saved_answers.tar.xz. Usage: trial.sh EMPTY_FOLDER [NOTEBOOK] (default: the one in the zip). Written with Claude.
H=$(cd "$(dirname "$0")"; pwd); R=$(cd "$H/../../../.."; pwd); N=${2:+$(realpath "$2")}; W=${1:?folder}; mkdir -p "$W/run"; [ -z "$(ls -A "$W/run")" ] || { echo "$W/run is not empty"; exit 1; }; cd "$W" || exit 1; W=$PWD
if [ -n "$N" ]; then cp "$N" NLP_HW4_NTHU_115065538.ipynb; else unzip -q "$R/NLP_HW4_NTHU_115065538.zip"; fi
python3 - <<'P' || exit 1
import json
p = "NLP_HW4_NTHU_115065538.ipynb"; nb = json.load(open(p, encoding="utf-8")); cells = nb["cells"]; n = len(cells)
nb["cells"] = cells = [c for c in cells if not any(l.startswith("SAVED_ANSWERS = ") for l in c["source"])]; assert len(cells) == n - 1
hits = [(c, k) for c in cells for k, l in enumerate(c["source"]) if l == "USE_SAVED_ANSWERS = True\n"]; assert len(hits) == 1
hits[0][0]["source"][hits[0][1]] = "USE_SAVED_ANSWERS = False\n"; json.dump(nb, open(p, "w", encoding="utf-8"), ensure_ascii=False); print("switch set to False, cell with the saved answers deleted")
P
cp "$H"/../reuse_final/{coder_2026.jsonl,coder_2027.jsonl,wording_out.json} run/
unset HW4_REUSE_DIR HW4_SMOKE; export PYTHONWARNINGS=ignore HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 HW4_SKIP_INSTALL=1 HW4_DATA_DIR=$R/data HW4_OUTPUT_DIR=$W/run HW4_VLLM_PYTHON=$R/.venv-vllm/bin/python
export PYTHONPATH=$H/stub REPLAY_DIR=$H/../reuse_final CUDA_VISIBLE_DEVICES=0,1
$R/.venv5/bin/python -m nbconvert --to notebook --execute NLP_HW4_NTHU_115065538.ipynb --output executed.ipynb --ExecutePreprocessor.timeout=-1 --ExecutePreprocessor.kernel_name=python3 > trial.log 2>&1
echo "exit $?"; for f in submission.csv:final/submission.csv submission_second.csv:final/submission_second.csv submission_v87.csv:versions/v087.csv; do
  cmp "run/${f%%:*}" "$R/submissions/${f##*:}" && echo "${f%%:*} is byte-identical to ${f##*:}"; done; date
