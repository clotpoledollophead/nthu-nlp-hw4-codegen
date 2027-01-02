
# Generative AI usage: written with help from Claude (Anthropic).
"""Generation without hidden reasoning. "plain": continuations of a Python file. "answers": chat answers. "programs": 40 of them.
"verdicts": chat answers that end with "Correct: ..." and the probabilities of the four verdicts at this place. "reverse": log-probability of a
given text after a prompt. "long plain": continuations of a page with two programs. "choices": an own answer that stopped before its last line, with "Answer:" added; the probabilities of A and B."""
import json, math, re, sys
from pathlib import Path

LINE = re.compile(r"(?im)^\W*correct\W*(?:result\W*)?(A|B|both|neither|none)\W*$")


def main():
    source, target, kind, hub, revision = sys.argv[1:]
    done = {json.loads(line)["id"] for line in open(target)} if Path(target).exists() else set()
    rows = [row for row in map(json.loads, open(source)) if row["id"] not in done]
    if not rows:
        return
    from vllm import LLM, SamplingParams
    from vllm.inputs import TokensPrompt
    size = dict(max_model_len=4096, max_num_batched_tokens=4096, max_num_seqs=32, gpu_memory_utilization=0.75,
                enable_prefix_caching=False) if kind == "reverse" else dict(max_model_len=8192, gpu_memory_utilization=0.90,
                                                                            enable_prefix_caching=True)
    if "Coder" not in hub:
        size["quantization"] = "fp8"
    if "Qwen3.5" in hub:  # it can also read images
        size["limit_mm_per_prompt"] = {"image": 0, "video": 0}
    llm = LLM(model=hub, revision=revision, tokenizer_revision=revision, dtype="bfloat16", seed=2026, **size)
    tokenizer = llm.get_tokenizer()
    names = {tokenizer.encode(form, add_special_tokens=False)[0]: word.lower()
             for word in ("A", "B", "both", "Both", "neither", "Neither") for form in (word, " " + word)}

    def chat(row):
        ids = tokenizer.apply_chat_template(row["messages"], tokenize=True, add_generation_prompt=True, enable_thinking=False)
        return list(ids["input_ids"]) if hasattr(ids, "keys") else list(ids)

    def encode(text):
        return tokenizer.encode(text, add_special_tokens=False)

    with open(target, "a") as file:
        batch = 64 if kind in ("plain", "long plain", "programs") else 512
        for start in range(0, len(rows), batch):
            chunk = rows[start:start + batch]
            if kind == "reverse":
                pairs = [(encode(row["prefix"]), encode(row["target"])) for row in chunk]
                pairs = [(a[-(4090 - len(b)):], b) for a, b in pairs]
                results = llm.generate([TokensPrompt(prompt_token_ids=a + b) for a, b in pairs],
                                       SamplingParams(max_tokens=1, temperature=0.0, prompt_logprobs=1), use_tqdm=False)
                records = [{"id": row["id"], "ll": sum(result.prompt_logprobs[len(a) + i][token].logprob
                                                       for i, token in enumerate(b))}
                           for row, (a, b), result in zip(chunk, pairs, results)]
            elif kind == "choices":
                prompts = [TokensPrompt(prompt_token_ids=(chat(row) + encode(row["text"].rstrip() + "\n\nAnswer:"))[-8100:])
                           for row in chunk]
                records = []
                for row, result in zip(chunk, llm.generate(prompts, SamplingParams(temperature=0.0, max_tokens=1, logprobs=20),
                                                           use_tqdm=False)):
                    p = {"a": 0.0, "b": 0.0}
                    for token, info in result.outputs[0].logprobs[0].items():
                        if names.get(token) in p:
                            p[names[token]] += math.exp(info.logprob)
                    records.append({"id": row["id"], "p": p})
            else:
                prompts = [encode(row["prefix"]) if "prefix" in row else chat(row) for row in chunk]
                sampling = {"plain": SamplingParams(n=40, temperature=0.8, top_p=0.95, max_tokens=512, stop=[
                                "\n# Task:", "\nprint(", "\nassert ", "\nif __name__"]),
                            "long plain": SamplingParams(n=40, temperature=0.8, top_p=0.95, max_tokens=900, stop=[
                                "\n## Exercise", "\n## Solution in Java", "\n## Explanation"]),
                            "answers": SamplingParams(n=2, temperature=0.6, top_p=0.95, max_tokens=400),
                            "programs": SamplingParams(n=40, temperature=0.8, top_p=0.95, max_tokens=1000),
                            "verdicts": SamplingParams(n=2, temperature=0.7, top_p=0.8, top_k=20, max_tokens=900),
                            "long verdicts": SamplingParams(n=2, temperature=0.7, top_p=0.8, top_k=20, max_tokens=2000)}[kind]
                results = llm.generate([TokensPrompt(prompt_token_ids=p) for p in prompts], sampling, use_tqdm=False)
                records = [{"id": row["id"], "texts": [sample.text for sample in result.outputs]}
                           for row, result in zip(chunk, results)]
                if kind.endswith("verdicts"):  # the text up to the verdict word, or with the line added if the answer was cut
                    second = []
                    for prompt, record in zip(prompts, records):
                        for text in record["texts"]:
                            hit = list(LINE.finditer(text))
                            text = text[:hit[-1].start(1)].rstrip() if hit else text.rstrip() + "\n\nCorrect:"
                            second.append(TokensPrompt(prompt_token_ids=(prompt + encode(text))[-8100:]))
                    tops = iter(llm.generate(second, SamplingParams(temperature=0.0, max_tokens=1, logprobs=20), use_tqdm=False))
                    for record in records:
                        record["p"] = []
                        for _ in record["texts"]:
                            p = {"a": 0.0, "b": 0.0, "both": 0.0, "neither": 0.0}
                            for token, info in next(tops).outputs[0].logprobs[0].items():
                                if token in names:
                                    p[names[token]] += math.exp(info.logprob)
                            record["p"].append(p)
            for record in records:
                file.write(json.dumps(record) + "\n")
            file.flush()


if __name__ == "__main__":
    main()
