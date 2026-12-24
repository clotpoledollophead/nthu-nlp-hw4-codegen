
# Generative AI usage: written with help from Claude (Anthropic).
import json, math, sys
from collections import Counter
from pathlib import Path


def main():
    source, target, kind, max_context, hub, revision = sys.argv[1:]
    done = {json.loads(line)["id"] for line in open(target)} if Path(target).exists() else set()
    rows = [row for row in map(json.loads, open(source)) if row["id"] not in done]
    if not rows:
        return
    from vllm import LLM, SamplingParams
    from vllm.inputs import TokensPrompt
    text_only = {"limit_mm_per_prompt": {"image": 0, "video": 0}} if "Qwen3.5" in hub else {}
    llm = LLM(model=hub, revision=revision, tokenizer_revision=revision, dtype="bfloat16",
              quantization=None if "Coder" in hub else "fp8", gpu_memory_utilization=0.90, enable_prefix_caching=True,
              seed=2026, max_model_len=int(max_context), max_logprobs=30, **text_only)
    tokenizer = llm.get_tokenizer()
    if kind == "letters":
        sampling = SamplingParams(max_tokens=1, temperature=1.0, logprobs=30)
    else:  # "chat": 20 chat answers, "plain": 40 continuations of a Python file
        stop = ["\n# Task:", "\nprint(", "\nassert ", "\nif __name__"] if kind == "plain" else None
        sampling = SamplingParams(n=20 if kind == "chat" else 40, temperature=0.8, top_p=0.95, max_tokens=512, stop=stop)
    with open(target, "a") as file:
        size = 128 if kind == "letters" else 64
        for start in range(0, len(rows), size):
            chunk = rows[start:start + size]
            if kind == "chat":
                ids = [tokenizer.apply_chat_template(row["prompt"], tokenize=True, add_generation_prompt=True)
                       for row in chunk]
                ids = [list(x["input_ids"]) if hasattr(x, "keys") else list(x) for x in ids]
            else:
                ids = [tokenizer.encode(row["prompt"], add_special_tokens=False) for row in chunk]
            for row, result in zip(chunk, llm.generate([TokensPrompt(prompt_token_ids=x) for x in ids], sampling,
                                                       use_tqdm=False)):
                if kind == "letters":
                    record = Counter()
                    for token in result.outputs[0].logprobs[0].values():
                        letter = (token.decoded_token or "").strip()
                        if letter in tuple("ABCDEF"):
                            record[letter] += math.exp(token.logprob)
                    record = {"p": dict(record)}
                else:
                    record = {"texts": [sample.text for sample in result.outputs]}
                file.write(json.dumps({"id": row["id"], **record}) + "\n")
            file.flush()


if __name__ == "__main__":
    main()
