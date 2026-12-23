# Generative AI usage: written with help from Claude (Anthropic).
"""Log-probability of a given text after a prompt. Every row: "id", "prefix", "target". Usage: likelihood.py IN.jsonl OUT.jsonl HUB REVISION. Written per row: ll (sum over the tokens of the target) and tokens (one value each)."""
import json, sys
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
    quant = {} if "Coder" in hub else {"quantization": "fp8"}
    llm = LLM(model=hub, revision=revision, tokenizer_revision=revision, dtype="bfloat16", gpu_memory_utilization=0.75, enable_prefix_caching=False, seed=2026,
              max_model_len=4096, max_num_batched_tokens=4096, max_num_seqs=32, **quant, **text_only)
    tokenizer = llm.get_tokenizer()
    with open(target, "a") as file:
        for start in range(0, len(rows), 256):
            chunk, prompts = rows[start:start + 256], []
            for row in chunk:
                a, b = tokenizer.encode(row["prefix"], add_special_tokens=False), tokenizer.encode(row["target"], add_special_tokens=False)
                prompts.append((a[-(4090 - len(b)):], b))
            results = llm.generate([TokensPrompt(prompt_token_ids=a + b) for a, b in prompts], SamplingParams(max_tokens=1, temperature=0.0, prompt_logprobs=1), use_tqdm=False)
            for row, (a, b), result in zip(chunk, prompts, results):
                values = [round(result.prompt_logprobs[len(a) + i][token].logprob, 4) for i, token in enumerate(b)]
                file.write(json.dumps({"id": row["id"], "ll": round(sum(values), 4), "tokens": values}) + "\n")
            file.flush(); print(f"{start + len(chunk)}/{len(rows)}", flush=True)


if __name__ == "__main__":
    main()
