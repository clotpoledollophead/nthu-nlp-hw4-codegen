# Generative AI usage: written with help from Claude (Anthropic).
"""Answers without hidden reasoning that always end with the requested last part. Every row: "messages", "n", "need" (a regular expression that a complete answer matches) and "close" (the text that opens the last part).
An answer that does not match (usually because it was cut at the length limit) is continued with "close". Usage: close255.py IN.jsonl OUT.jsonl MAX_TOKENS CLOSE_TOKENS HUB REVISION."""
import json, re, sys
from pathlib import Path


def main():
    source, target, most, last, hub, revision = sys.argv[1:]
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
    settings = dict(temperature=0.7, top_p=0.8, top_k=20)
    with open(target, "a") as file:
        for start in range(0, len(rows), 384):
            chunk = rows[start:start + 384]
            ids = [tokenizer.apply_chat_template(row["messages"], tokenize=True, add_generation_prompt=True, enable_thinking=False)
                   for row in chunk]
            ids = [list(x["input_ids"]) if hasattr(x, "keys") else list(x) for x in ids]
            first = llm.generate([TokensPrompt(prompt_token_ids=x) for x in ids],
                                 [SamplingParams(n=row["n"], max_tokens=int(most), **settings) for row in chunk], use_tqdm=False)
            texts = [[s.text for s in r.outputs] for r in first]
            open_ = [(i, j) for i, T in enumerate(texts) for j, x in enumerate(T) if not re.search(chunk[i]["need"], x)]
            if open_:
                more = llm.generate([TokensPrompt(prompt_token_ids=ids[i] + tokenizer.encode(texts[i][j].rstrip() + chunk[i]["close"],
                                                                                             add_special_tokens=False)) for i, j in open_],
                                    SamplingParams(n=1, max_tokens=int(last), **settings), use_tqdm=False)
                for (i, j), r in zip(open_, more):
                    texts[i][j] = texts[i][j].rstrip() + chunk[i]["close"] + r.outputs[0].text
            for i, row in enumerate(chunk):
                file.write(json.dumps({"id": row["id"], "texts": texts[i], "closed": sum(1 for a, _ in open_ if a == i)}) + "\n")
            file.flush()


if __name__ == "__main__":
    main()
