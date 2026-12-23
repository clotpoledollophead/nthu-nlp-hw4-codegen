# Generative AI usage: written with help from Claude (Anthropic).
"""Plain continuation of a text up to the end of the line. Every row: "id", "prefix". Usage: continue275.py IN.jsonl OUT.jsonl HUB REVISION [TEMPERATURE 0]."""
import json, sys
from pathlib import Path


def main():
    source, target, hub, revision, *more = sys.argv[1:]; heat = float(more[0]) if more else 0.0
    done = {json.loads(line)["id"] for line in open(target)} if Path(target).exists() else set()
    rows = [row for row in map(json.loads, open(source)) if row["id"] not in done]
    if not rows:
        return
    from vllm import LLM, SamplingParams
    from vllm.inputs import TokensPrompt
    text_only = {"limit_mm_per_prompt": {"image": 0, "video": 0}} if "Qwen3.5" in hub else {}
    quant = {} if "Coder" in hub else {"quantization": "fp8"}
    llm = LLM(model=hub, revision=revision, tokenizer_revision=revision, dtype="bfloat16", gpu_memory_utilization=0.90, enable_prefix_caching=True, seed=2026, max_model_len=8192, **quant, **text_only)
    tokenizer = llm.get_tokenizer()
    with open(target, "a") as file:
        for start in range(0, len(rows), 512):
            chunk = rows[start:start + 512]; ids = [tokenizer.encode(row["prefix"], add_special_tokens=False)[-7900:] for row in chunk]
            for row, result in zip(chunk, llm.generate([TokensPrompt(prompt_token_ids=x) for x in ids], SamplingParams(temperature=heat, max_tokens=160, stop=["\n"]), use_tqdm=False)):
                file.write(json.dumps({"id": row["id"], "text": result.outputs[0].text}) + "\n")
            file.flush(); print(f"{start + len(chunk)}/{len(rows)}", flush=True)


if __name__ == "__main__":
    main()
