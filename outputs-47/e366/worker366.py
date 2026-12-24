"""E366: adds "Answer:" to the model's own text and reads the probabilities of A and B at this place. Usage: worker366.py IN OUT HUB REVISION. Written with Claude."""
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
    llm = LLM(model=hub, revision=revision, tokenizer_revision=revision, dtype="bfloat16", seed=2026, max_model_len=8192, gpu_memory_utilization=0.90, enable_prefix_caching=True, quantization="fp8", limit_mm_per_prompt={"image": 0, "video": 0})
    tokenizer = llm.get_tokenizer(); names = {tokenizer.encode(form, add_special_tokens=False)[0]: word.lower() for word in ("A", "B") for form in (word, " " + word)}; prompts = []
    for row in rows:
        ids = tokenizer.apply_chat_template(row["messages"], tokenize=True, add_generation_prompt=True, enable_thinking=False)
        prompts.append((list(ids["input_ids"]) if hasattr(ids, "keys") else list(ids)) + tokenizer.encode(row["text"].rstrip() + "\n\nAnswer:", add_special_tokens=False))
    with open(target, "a") as file:
        for row, result in zip(rows, llm.generate([TokensPrompt(prompt_token_ids=p[-8100:]) for p in prompts], SamplingParams(temperature=0.0, max_tokens=1, logprobs=20), use_tqdm=False)):
            p = {"a": 0.0, "b": 0.0}
            for token, info in result.outputs[0].logprobs[0].items():
                if token in names:
                    p[names[token]] += math.exp(info.logprob)
            file.write(json.dumps({"id": row["id"], "p": p}) + "\n")


if __name__ == "__main__":
    main()
