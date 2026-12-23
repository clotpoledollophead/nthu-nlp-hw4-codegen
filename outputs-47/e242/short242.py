# Generative AI usage: written with help from Claude (Anthropic).
"""E242c: the questions of prep242.py answered without hidden reasoning (enable_thinking = False): the model writes a short comparison and then its verdict. Output format of worker226.py ("texts", "cut").
Usage: short242.py IN.jsonl OUT.jsonl SAMPLES MAX_TOKENS HUB REVISION."""
import json, sys
from pathlib import Path


def main():
    source, target, n, most, hub, revision = sys.argv[1:]
    done = {json.loads(line)["id"] for line in open(target)} if Path(target).exists() else set()
    rows = [row for row in map(json.loads, open(source)) if row["id"] not in done]
    if not rows:
        return
    from vllm import LLM, SamplingParams
    from vllm.inputs import TokensPrompt
    text_only = {"limit_mm_per_prompt": {"image": 0, "video": 0}} if "Qwen3.5" in hub else {}
    llm = LLM(model=hub, revision=revision, tokenizer_revision=revision, dtype="bfloat16", quantization="fp8",
              gpu_memory_utilization=0.90, enable_prefix_caching=True, seed=2026, max_model_len=6144, **text_only)
    tokenizer = llm.get_tokenizer()
    ids = [tokenizer.apply_chat_template(row["messages"], tokenize=True, add_generation_prompt=True, enable_thinking=False)
           for row in rows]
    ids = [list(x["input_ids"]) if hasattr(x, "keys") else list(x) for x in ids]
    sampling = SamplingParams(n=int(n), temperature=0.7, top_p=0.8, top_k=20, max_tokens=int(most))
    with open(target, "a") as file:
        for row, result in zip(rows, llm.generate([TokensPrompt(prompt_token_ids=x) for x in ids], sampling, use_tqdm=False)):
            file.write(json.dumps({"id": row["id"], "texts": [s.text for s in result.outputs],
                                   "cut": [s.finish_reason == "length" for s in result.outputs]}) + "\n")


if __name__ == "__main__":
    main()
