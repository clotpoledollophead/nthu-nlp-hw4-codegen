# Generative AI usage: written with help from Claude (Anthropic).
"""Probability of "yes" as the first word of the answer (no hidden reasoning). Rows: "id", "messages". Usage: yesno256.py IN.jsonl OUT.jsonl HUB REVISION."""
import json, math, sys
from pathlib import Path


def main():
    source, target, hub, revision = sys.argv[1:]
    done = {json.loads(line)["id"] for line in open(target)} if Path(target).exists() else set()
    rows = [row for row in map(json.loads, open(source)) if row["id"] not in done]
    if not rows:
        return
    from vllm import LLM, SamplingParams
    from vllm.inputs import TokensPrompt
    text_only = {"limit_mm_per_prompt": {"image": 0, "video": 0}} if "Qwen3.5" in hub else {}
    llm = LLM(model=hub, revision=revision, tokenizer_revision=revision, dtype="bfloat16", quantization="fp8",
              gpu_memory_utilization=0.90, enable_prefix_caching=True, seed=2026, max_model_len=4096, **text_only)
    tokenizer = llm.get_tokenizer()
    words = {}
    for word, name in (("yes", "yes"), ("Yes", "yes"), ("YES", "yes"), ("no", "no"), ("No", "no"), ("NO", "no")):
        for form in (word, " " + word):
            ids = tokenizer.encode(form, add_special_tokens=False)
            if len(ids) == 1:
                words[ids[0]] = name
    with open(target, "a") as file:
        for start in range(0, len(rows), 4096):
            chunk = rows[start:start + 4096]
            ids = [tokenizer.apply_chat_template(row["messages"], tokenize=True, add_generation_prompt=True, enable_thinking=False)
                   for row in chunk]
            ids = [list(x["input_ids"]) if hasattr(x, "keys") else list(x) for x in ids]
            results = llm.generate([TokensPrompt(prompt_token_ids=x) for x in ids],
                                   SamplingParams(temperature=0.0, max_tokens=1, logprobs=20), use_tqdm=False)
            for row, r in zip(chunk, results):
                p = {"yes": 0.0, "no": 0.0}
                for token, info in r.outputs[0].logprobs[0].items():
                    if token in words:
                        p[words[token]] += math.exp(info.logprob)
                file.write(json.dumps({"id": row["id"], "yes": round(p["yes"], 5), "no": round(p["no"], 5)}) + "\n")
            file.flush()


if __name__ == "__main__":
    main()
