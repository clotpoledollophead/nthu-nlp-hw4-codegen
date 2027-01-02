#!/bin/bash
# E160: Qwen2.5-Coder-7B base greedy predictions with log-probabilities (GPU 1)
cd /home/S115065538/nthu-nlp-hw4-codegen/outputs-47
echo "$(date -Is) START E160 pred c7b --lp" >> status.log
if CUDA_VISIBLE_DEVICES=1 ../.venv5/bin/python base152.py c7b pred --test --lp > pred160_c7b_lp.log 2>&1; then
  echo "$(date -Is) DONE E160 pred c7b --lp" >> status.log
else echo "$(date -Is) FAIL E160 pred c7b --lp" >> status.log; fi
grep -q "DONE E160 pred c7b --lp" status.log && ../.venv5/bin/python e160lp47.py 42 520 666 168 9487 5566 1314 888 9527 1337 > score-e160c.log 2>&1 \
  && echo "$(date -Is) DONE E160c score" >> status.log || echo "$(date -Is) FAIL E160c score" >> status.log
