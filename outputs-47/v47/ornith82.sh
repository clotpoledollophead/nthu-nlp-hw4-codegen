#!/bin/bash
# E206: Ornith-1.5-9B (thinking, 4 answers) on the 134 validation tasks, with exactly the prompts Qwen3.5-9B got (p65/in.jsonl).
# Fixed before any result: it replaces one of the three models only if the validation vote reaches at least 118/128 (V77: 115). Written with Claude.
cd "$(dirname "$0")" || exit 1; D=../v82; VP=../../.venv-vllm/bin/python; PY=../../.venv5/bin/python
say() { echo "$(date '+%m-%d %H:%M') $*" | tee -a $D/ornith.log ../status.log; }
until grep -q "^exit" $D/download.log; do sleep 3; done; grep -q "^exit 0" $D/download.log || { say "ornith82: download failed"; exit 1; }
CUDA_VISIBLE_DEVICES="" $PY - > $D/ornith_tok.log 2>&1 <<'P' || { say "ornith82: chat format check failed"; exit 1; }
from transformers import AutoTokenizer
import json
t = AutoTokenizer.from_pretrained("ornith-ai/Ornith-1.5-9B", revision="489cb97981b8654bcfcf30ce1f94ed1b62e07b53")
print(repr(t.apply_chat_template([{"role": "user", "content": "hi"}], tokenize=False, add_generation_prompt=True, enable_thinking=True)))
assert len(t.encode("</think>", add_special_tokens=False)) == 1
rows = [json.loads(l) for l in open("../p65/in.jsonl")]
open("../v82/orn_in.jsonl", "w").write("".join(json.dumps(dict(r, id=r["id"][2:])) + "\n" for r in rows if r["id"].startswith("V|")))
P
until grep -q "clause82 generation done" ../status.log; do sleep 3; done
say "ornith82: starting Ornith-1.5-9B on the validation tasks"
for i in 0 1; do CUDA_VISIBLE_DEVICES=$i $VP q82.py $D/orn_in.jsonl $D/orn.$i.jsonl --model ornith --part $i/2 > $D/orn.$i.log 2>&1 & done; wait
say "ornith82: generation done, $(cat $D/orn.?.jsonl | wc -l) of 134 prompts"
CUDA_VISIBLE_DEVICES="" $PY clause82.py eval $D/orn.0.jsonl,$D/orn.1.jsonl $D/orn_val.json > $D/orn_eval.log 2>&1; say "ornith82 eval: exit $? | $(tail -1 $D/orn_eval.log)"
