#!/bin/bash
# E427: many slower looks (test) and more quick comparisons for the close short descriptions; then the slower looks that step 11 did not ask on the labelled and practice tasks. Qwen3.5-9B. Written with Claude.
$VP ../v89nb/store/qwen_worker.py ../e427/in_t.jsonl ../v89nb/store/many_think@_m16.jsonl 0 1 8192 $Q35
$VP ../e424/compare_worker.py ../e427/in_j.jsonl ../e427/out_j.jsonl verdicts $Q35
$VP ../v89nb/store/qwen_worker.py ../e427/in_t2.jsonl ../v89nb/store/many_think@_m16b.jsonl 0 1 8192 $Q35
../v89nb/other89.sh _m16 ../e427/src427.py "test orig short2" "many_last_line"
