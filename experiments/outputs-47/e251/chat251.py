# Generative AI usage: written with help from Claude (Anthropic).
"""Chat answers of Coder-7B with vLLM. Every row has "prompt" (messages) and "n". Usage: chat251.py IN.jsonl OUT.jsonl HUB REVISION."""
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
    llm = LLM(model=hub, revision=revision, tokenizer_revision=revision, dtype="bfloat16", gpu_memory_utilization=0.90,
              enable_prefix_caching=True, seed=2026, max_model_len=6144)
    tokenizer = llm.get_tokenizer()
    with open(target, "a") as file:
        for start in range(0, len(rows), 128):
            chunk = rows[start:start + 128]
            ids = [tokenizer.apply_chat_template(row["prompt"], tokenize=True, add_generation_prompt=True) for row in chunk]
            ids = [list(x["input_ids"]) if hasattr(x, "keys") else list(x) for x in ids]
            sampling = [SamplingParams(n=row["n"], temperature=0.8, top_p=0.95, max_tokens=512) for row in chunk]
            for row, result in zip(chunk, llm.generate([TokensPrompt(prompt_token_ids=x) for x in ids], sampling, use_tqdm=False)):
                file.write(json.dumps({"id": row["id"], "texts": [sample.text for sample in result.outputs]}) + "\n")
            file.flush()


if __name__ == "__main__":
    main()
