#!/bin/bash
# E178: download the three candidate models (inference only).
D=/workspace/hf_cache/models; O=/home/S115065538/nthu-nlp-hw4-codegen/outputs-47
export HF_HOME=/workspace/hf_cache HF_HUB_ENABLE_HF_TRANSFER=0
for m in nvidia/Nemotron-Cascade-8B ibm-granite/granite-4.2-8b XiaomiMiMo/MiMo-V2.6-Distill-Qwen-9B; do
  n=${m#*/}
  /home/S115065538/nthu-nlp-hw4-codegen/.venv5/bin/hf download $m --local-dir $D/$n --exclude "*.gguf" --exclude "*.pth" --exclude "original/*" \
    > $O/dl-$n.log 2>&1 && echo "$(date -Is) DONE dl $n" >> $O/status.log || echo "$(date -Is) FAIL dl $n" >> $O/status.log
done
