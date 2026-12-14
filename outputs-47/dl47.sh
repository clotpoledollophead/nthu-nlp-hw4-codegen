#!/bin/bash
# E122-E124 downloads (public HF models, inference only, <=10B by name)
export HF_HOME=/workspace/hf_cache HF_HUB_DISABLE_XET=1
for m in IFM/K2-Horizon-7B InfosysEnterprise/Mify-Coder-2.5B OrionLLM/OxCoder-9B; do
  /home/S115065538/nthu-nlp-hw4-codegen/.venv5/bin/hf download $m --local-dir /workspace/hf_cache/models/${m#*/} > /home/S115065538/nthu-nlp-hw4-codegen/outputs-47/dl-${m#*/}.log 2>&1 \
    && echo "$(date -Is) DONE download $m" >> /home/S115065538/nthu-nlp-hw4-codegen/outputs-47/status.log \
    || echo "$(date -Is) FAIL download $m" >> /home/S115065538/nthu-nlp-hw4-codegen/outputs-47/status.log
done
