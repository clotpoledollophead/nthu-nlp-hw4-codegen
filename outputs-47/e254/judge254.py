# Generative AI usage: written with help from Claude (Anthropic).
"""E254: a verdict for every comparison answer. In E242c a third of the answers was cut before the verdict line. Here the analysis (complete or cut) is continued with "Contradicts:" and the probabilities of the next
token (A, B, both, neither) are stored, so every answer counts, and not only as yes or no.
Usage: judge254.py old IN.jsonl[,IN.jsonl] ANSWERS.jsonl[,ANSWERS.jsonl] OUT.jsonl HUB REVISION          (saved answers)
       judge254.py new IN.jsonl OUT.jsonl SAMPLES MAX_TOKENS HUB REVISION                              (new answers, then the same step)"""
import json, math, re, sys
from pathlib import Path


def analysis(text):
    """The answer without its verdict line(s)."""
    return re.split(r"(?im)^\W*contradicts\W*(?:result\W*)?(?:A|B|both|neither|none)\W*$", text)[0].rstrip()


def main():
    mode, hub, revision = sys.argv[1], sys.argv[-2], sys.argv[-1]
    target = sys.argv[4] if mode == "old" else sys.argv[3]
    done = {json.loads(line)["id"] for line in open(target)} if Path(target).exists() else set()
    rows = [r for p in sys.argv[2].split(",") for r in map(json.loads, open(p)) if r["id"] not in done]
    saved = {r["id"]: r["texts"] for p in sys.argv[3].split(",") for r in map(json.loads, open(p))} if mode == "old" else {}
    if mode == "old":
        rows = [r for r in rows if r["id"] in saved]
    if not rows:
        return
    from vllm import LLM, SamplingParams
    from vllm.inputs import TokensPrompt
    text_only = {"limit_mm_per_prompt": {"image": 0, "video": 0}} if "Qwen3.5" in hub else {}
    llm = LLM(model=hub, revision=revision, tokenizer_revision=revision, dtype="bfloat16", quantization="fp8",
              gpu_memory_utilization=0.90, enable_prefix_caching=True, seed=2026, max_model_len=8192, **text_only)
    tokenizer = llm.get_tokenizer()
    names = {}  # token id -> verdict, for the token that follows "Contradicts:"
    for word, name in (("A", "a"), ("B", "b"), ("both", "both"), ("Both", "both"), ("neither", "neither"), ("Neither", "neither")):
        for form in (" " + word, word):
            names.setdefault(tokenizer.encode(form, add_special_tokens=False)[0], name)
    print("verdict tokens:", {tokenizer.decode([i]): n for i, n in names.items()})

    def chat(row):
        ids = tokenizer.apply_chat_template(row["messages"], tokenize=True, add_generation_prompt=True, enable_thinking=False)
        return list(ids["input_ids"]) if hasattr(ids, "keys") else list(ids)

    with open(target, "a") as file:
        for start in range(0, len(rows), 256):
            chunk = rows[start:start + 256]
            prompts = [chat(row) for row in chunk]
            if mode == "old":
                texts = [saved[row["id"]] for row in chunk]
            else:
                sampling = SamplingParams(n=int(sys.argv[4]), temperature=0.7, top_p=0.8, top_k=20, max_tokens=int(sys.argv[5]))
                texts = [[s.text for s in r.outputs] for r in llm.generate([TokensPrompt(prompt_token_ids=p) for p in prompts], sampling, use_tqdm=False)]
            flat = [(i, p + tokenizer.encode(analysis(x) + "\n\nContradicts:", add_special_tokens=False))
                    for i, (p, T) in enumerate(zip(prompts, texts)) for x in T]
            results = llm.generate([TokensPrompt(prompt_token_ids=ids[-8100:]) for _, ids in flat],
                                   SamplingParams(temperature=0.0, max_tokens=1, logprobs=20), use_tqdm=False)
            records = [{"id": row["id"], "p": [], "texts": T if mode == "new" else []} for row, T in zip(chunk, texts)]
            for (i, _), r in zip(flat, results):
                p = {"a": 0.0, "b": 0.0, "both": 0.0, "neither": 0.0}
                for token, info in r.outputs[0].logprobs[0].items():
                    if token in names:
                        p[names[token]] += math.exp(info.logprob)
                records[i]["p"].append({k: round(v, 5) for k, v in p.items()})
            for record in records:
                file.write(json.dumps(record) + "\n")
            file.flush()


if __name__ == "__main__":
    main()
