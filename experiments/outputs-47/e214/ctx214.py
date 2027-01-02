"""Longest prompt (in tokens) of every waiting job's prompt file; raises the job's context size where prompt + 6,144 reasoning + 1,024 answer + some room does not fit. Written with Claude."""
import json, re, sys
from pathlib import Path
from transformers import AutoTokenizer
T = {"$Q35": AutoTokenizer.from_pretrained("Qwen/Qwen3.5-9B", revision="c202236235762e1c871ad0ccb60c8ee5ba337b9a"), "$Q3": AutoTokenizer.from_pretrained("Qwen/Qwen3-8B", revision="b968826d9c46dd6066d109eabc6255188de91218")}; seen = {}
for f in sorted([*Path("q").iterdir(), *Path("hold").iterdir()]) + ([Path(sys.argv[1])] if len(sys.argv) > 1 else []):
    s = new = f.read_text()
    for m in re.finditer(r"(\S+worker\S*\.py) (\S+\.jsonl) (\S+) (\d) (\d) (\d+) (\$Q35|\$Q3)", s):
        k = (m[2], m[7])
        if k not in seen: seen[k] = max(len(T[m[7]].apply_chat_template(json.loads(l)["messages"], tokenize=False, add_generation_prompt=True)) and len(T[m[7]].encode(T[m[7]].apply_chat_template(json.loads(l)["messages"], tokenize=False, add_generation_prompt=True, enable_thinking=True))) for l in open(m[2]))
        need = seen[k] + 6144 + 1024 + 64; size = next(x for x in (9216, 10240, 11264, 12288, 16384) if x >= need)
        if size > int(m[6]): new = new.replace(m[0], m[0].replace(f" {m[6]} {m[7]}", f" {size} {m[7]}"))
        print(f"{str(f):28s} longest prompt {seen[k]:5d} tokens, context {m[6]} -> {max(size, int(m[6]))}")
    if new != s and f.exists(): f.write_text(new)
