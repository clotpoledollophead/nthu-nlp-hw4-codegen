# Generative AI usage: written with help from Claude (Anthropic).
"""E250: writes LISTS checklists per task from the description alone, then answers them for every result of the programs. No hidden reasoning. Output per task: {"id", "lists": [text], "answers": [[text per result]
per list]}. Usage: worker250.py IN.jsonl OUT.jsonl LISTS HUB REVISION."""
import json, sys
from pathlib import Path


def main():
    source, target, lists, hub, revision = sys.argv[1:]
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

    def ask(texts, n, most, temperature):
        ids = [tokenizer.apply_chat_template([{"role": "user", "content": text}], tokenize=True,
                                             add_generation_prompt=True, enable_thinking=False) for text in texts]
        ids = [list(x["input_ids"]) if hasattr(x, "keys") else list(x) for x in ids]
        sampling = SamplingParams(n=n, temperature=temperature, top_p=0.8, top_k=20, max_tokens=most)
        return [[sample.text for sample in result.outputs]
                for result in llm.generate([TokensPrompt(prompt_token_ids=x) for x in ids], sampling, use_tqdm=False)]

    checklists = ask([row["first"] for row in rows], int(lists), 900, 0.7)
    jobs = [(i, j, k) for i, row in enumerate(rows) for j in range(int(lists)) for k in range(len(row["options"]))]
    replies = ask([rows[i]["second"].replace("{results}", rows[i]["options"][k])
                   .replace("{questions}", checklists[i][j].strip()) for i, j, k in jobs], 1, 700, 0.0)
    answers = {job: reply[0] for job, reply in zip(jobs, replies)}
    with open(target, "a") as file:
        for i, row in enumerate(rows):
            file.write(json.dumps({"id": row["id"], "lists": checklists[i],
                                   "answers": [[answers[i, j, k] for k in range(len(row["options"]))]
                                               for j in range(int(lists))]}) + "\n")


if __name__ == "__main__":
    main()
