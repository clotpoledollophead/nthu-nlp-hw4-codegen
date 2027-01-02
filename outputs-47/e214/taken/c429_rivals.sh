#!/bin/bash
# E429: comparisons and slower looks for the results that only the forms with solved tasks in front return. Qwen3.5-9B, the notebook's own workers. Written with Claude.
export SKIP=_f1skip EXTRA_FORMS=/home/S115065538/nthu-nlp-hw4-codegen/outputs-47/e429/forms426.json
../v89nb/other89.sh _n1 ../e429/src429.py "test orig short2" "choose with_rules without_rules think last_line"
