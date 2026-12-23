# Generative AI usage: written with help from Claude (Anthropic).
"""E257: programs of the two reasoning models with thinking switched off. Reasoning models often replace a stated condition by the usual one, and do so less without thinking (arXiv 2505.17225, Qwen3-32B: 45% instead of 33%).
Usage: direct257.py IN.jsonl OUT.jsonl PREFIX HUB REVISION   (ids become PREFIX + id, so that several models can share one file of results)"""
import json, sys
from pathlib import Path


def main():
    source, target, prefix, hub, revision = sys.argv[1:]
    done = {json.loads(line)["id"] for line in open(target)} if Path(target).exists() else set()
    rows = [row for row in map(json.loads, open(source)) if prefix + row["id"] not in done]
    if not rows:
        return
    from vllm import LLM, SamplingParams
    from vllm.inputs import TokensPrompt
    text_only = {"limit_mm_per_prompt": {"image": 0, "video": 0}} if "Qwen3.5" in hub else {}
    llm = LLM(model=hub, revision=revision, tokenizer_revision=revision, dtype="bfloat16", quantization="fp8",
              gpu_memory_utilization=0.90, enable_prefix_caching=True, seed=2026, max_model_len=6144, **text_only)
    tokenizer = llm.get_tokenizer()
    with open(target, "a") as file:
        for start in range(0, len(rows), 128):
            chunk = rows[start:start + 128]
            ids = [tokenizer.apply_chat_template(row["messages"], tokenize=True, add_generation_prompt=True, enable_thinking=False) for row in chunk]
            ids = [list(x["input_ids"]) if hasattr(x, "keys") else list(x) for x in ids]
            sampling = [SamplingParams(n=row["n"], temperature=0.7, top_p=0.8, top_k=20, max_tokens=700) for row in chunk]
            for row, result in zip(chunk, llm.generate([TokensPrompt(prompt_token_ids=x) for x in ids], sampling, use_tqdm=False)):
                file.write(json.dumps({"id": prefix + row["id"], "texts": [sample.text for sample in result.outputs]}) + "\n")
            file.flush()
            print(f"{min(start + 128, len(rows))}/{len(rows)}", flush=True)


if __name__ == "__main__":
    main()
