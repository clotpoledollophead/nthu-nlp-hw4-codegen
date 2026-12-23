# Generative AI usage: written with help from Claude (Anthropic).
"""Answers without the hidden reasoning, any of the chat models. Every row: "id", "messages", "n", optional "max_tokens". Usage: plainchat.py IN.jsonl OUT.jsonl HUB REVISION [MAX_TOKENS 400] [TEMPERATURE 0.6]."""
import json, sys
from pathlib import Path


def main():
    source, target, hub, revision, *more = sys.argv[1:]; most = int(more[0]) if more else 400; heat = float(more[1]) if len(more) > 1 else 0.6
    done = {json.loads(line)["id"] for line in open(target)} if Path(target).exists() else set()
    rows = [row for row in map(json.loads, open(source)) if row["id"] not in done]
    if not rows:
        return
    from vllm import LLM, SamplingParams
    from vllm.inputs import TokensPrompt
    text_only = {"limit_mm_per_prompt": {"image": 0, "video": 0}} if "Qwen3.5" in hub else {}
    quant = {} if "Coder" in hub else {"quantization": "fp8"}
    llm = LLM(model=hub, revision=revision, tokenizer_revision=revision, dtype="bfloat16", gpu_memory_utilization=0.90, enable_prefix_caching=True, seed=2026, max_model_len=8192, **quant, **text_only)
    tokenizer = llm.get_tokenizer(); switch = {} if "Coder" in hub else {"enable_thinking": False}
    with open(target, "a") as file:
        for start in range(0, len(rows), 256):
            chunk = rows[start:start + 256]
            ids = [tokenizer.apply_chat_template(row["messages"], tokenize=True, add_generation_prompt=True, **switch) for row in chunk]
            ids = [list(x["input_ids"]) if hasattr(x, "keys") else list(x) for x in ids]
            sampling = [SamplingParams(n=row["n"], temperature=heat, top_p=0.95, max_tokens=row.get("max_tokens", most)) for row in chunk]
            for row, result in zip(chunk, llm.generate([TokensPrompt(prompt_token_ids=x) for x in ids], sampling, use_tqdm=False)):
                file.write(json.dumps({"id": row["id"], "texts": [s.text for s in result.outputs], "cut": [s.finish_reason == "length" for s in result.outputs]}) + "\n")
            file.flush(); print(f"{start + len(chunk)}/{len(rows)}", flush=True)


if __name__ == "__main__":
    main()
