#!/bin/bash
# Can somebody who has only the zip run the notebook? Runs the notebook out of the zip in an empty folder, without the saved answers (HW4_REUSE_DIR is not set) and without a GPU: a stand-in for
# vLLM (stub/) replays the recorded answers at every model call, everything else is real. Only the files of the two steps that load Coder-7B with transformers (steps 1 and 7) are put into the output
# folder beforehand. Usage: trial.sh EMPTY_FOLDER. Written with Claude.
H=$(cd "$(dirname "$0")"; pwd); R=$(cd "$H/../../.."; pwd); W=${1:?folder}; mkdir -p "$W/from_zip" "$W/run"; [ -z "$(ls -A "$W/run")" ] || { echo "$W/run is not empty"; exit 1; }
cd "$W/from_zip" && unzip -q -o "$R/NLP_HW4_NTHU_115065538.zip" && cp "$H"/../reuse_final/{coder_2026.jsonl,coder_2027.jsonl,wording_out.json} "$W/run/"
unset HW4_REUSE_DIR HW4_SMOKE; export PYTHONWARNINGS=ignore HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 HW4_SKIP_INSTALL=1 HW4_DATA_DIR=$R/data HW4_OUTPUT_DIR=$W/run HW4_VLLM_PYTHON=$R/.venv-vllm/bin/python
export PYTHONPATH=$H/stub REPLAY_DIR=$H/../reuse_final CUDA_VISIBLE_DEVICES=0,1
$R/.venv5/bin/python -m nbconvert --to notebook --execute NLP_HW4_NTHU_115065538.ipynb --output executed.ipynb --ExecutePreprocessor.timeout=-1 --ExecutePreprocessor.kernel_name=python3 > "$W/trial.log" 2>&1
echo "exit $?"; md5sum "$W"/run/submission*.csv; date
