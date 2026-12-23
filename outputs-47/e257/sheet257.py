# Generative AI usage: written with help from Claude (Anthropic).
"""E257, choice of the rule cards by one yes/no sheet per description: the model writes "1. no", "2. yes", ... for all cards, and the probability of "yes" is read at every line. Two sheets per description, with the
cards in normal and in reversed order. The caller subtracts every card's average over all descriptions, so that cards that seem to fit everything do not crowd out the others.
Usage: sheet257.py sheet_in.jsonl OUT.jsonl HUB REVISION. Every input row: "id", "messages", "order" (card numbers in the order of the prompt), "lines"."""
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
              gpu_memory_utilization=0.90, enable_prefix_caching=True, seed=2026, max_model_len=8192, **text_only)
    tokenizer = llm.get_tokenizer()
    names = {}
    for word in ("yes", "Yes", "no", "No"):
        for form in (" " + word, word):
            ids = tokenizer.encode(form, add_special_tokens=False)
            if len(ids) == 1:
                names[ids[0]] = word.lower()
    start_text = tokenizer.encode("1.", add_special_tokens=False)
    with open(target, "a") as file:
        for start in range(0, len(rows), 256):
            chunk = rows[start:start + 256]
            ids = [tokenizer.apply_chat_template(row["messages"], tokenize=True, add_generation_prompt=True, enable_thinking=False) for row in chunk]
            ids = [(list(x["input_ids"]) if hasattr(x, "keys") else list(x)) + start_text for x in ids]
            sampling = SamplingParams(temperature=0.0, max_tokens=9 * len(chunk[0]["order"]), logprobs=10)
            for row, result in zip(chunk, llm.generate([TokensPrompt(prompt_token_ids=x) for x in ids], sampling, use_tqdm=False)):
                out, p = result.outputs[0], []
                for token, info in zip(out.token_ids, out.logprobs):
                    if token in names:
                        q = {"yes": 0.0, "no": 0.0}
                        for t, x in info.items():
                            if t in names:
                                q[names[t]] += math.exp(x.logprob)
                        p.append(round(q["yes"] / (q["yes"] + q["no"]), 5))
                good = len(p) == len(row["order"])
                file.write(json.dumps({"id": row["id"], "p": {str(i): v for i, v in zip(row["order"], p)} if good else None, "text": "" if good else out.text[:400]}) + "\n")
            file.flush()


if __name__ == "__main__":
    main()
