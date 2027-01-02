
# Generative AI usage: written with help from Claude (Anthropic).
import json, sys
from pathlib import Path


def main():  # the guard at the bottom is needed because vLLM may start its engine in a new process
    source, target, part, parts, max_context, hub, revision = sys.argv[1:]
    rows = [json.loads(line) for line in open(source)][int(part)::int(parts)]
    done = {json.loads(line)["id"] for line in open(target)} if Path(target).exists() else set()
    rows = [row for row in rows if row["id"] not in done]
    if not rows:
        return
    from vllm import LLM, SamplingParams
    from vllm.inputs import TokensPrompt
    THINK, ANSWER = 6144, 1024  # a row may bring its own limits in "think" and "answer"
    SIZE = max(64, 768 // max(1, round(sum(row["n"] for row in rows) / len(rows))))  # about 768 answers at a time (few batches, so the GPU rarely waits for the longest answers)
    text_only = {"limit_mm_per_prompt": {"image": 0, "video": 0}} if "Qwen3.5" in hub else {}  # it can also read images
    llm = LLM(model=hub, revision=revision, tokenizer_revision=revision, dtype="bfloat16", quantization="fp8",
              gpu_memory_utilization=0.92, enable_prefix_caching=True, seed=2026, max_model_len=int(max_context),
              **text_only)
    tokenizer = llm.get_tokenizer()
    end = tokenizer.convert_tokens_to_ids("</think>")
    close = tokenizer.encode("\n</think>\n\n", add_special_tokens=False)
    out_of_budget = tokenizer.encode("\n\nConsidering the limited time, I have to give the solution based on the "
                                     "thinking directly now.\n</think>\n\n", add_special_tokens=False)
    sampling = dict(temperature=0.6, top_p=0.95, top_k=20)
    with open(target, "a") as file:
        for start in range(0, len(rows), SIZE):
            chunk = rows[start:start + SIZE]
            prompts = [tokenizer.apply_chat_template(row["messages"], tokenize=True, add_generation_prompt=True,
                                                     enable_thinking=True) for row in chunk]
            prompts = [list(p["input_ids"]) if hasattr(p, "keys") else list(p) for p in prompts]
            thoughts = llm.generate([TokensPrompt(prompt_token_ids=p) for p in prompts],
                                    [SamplingParams(n=row["n"], max_tokens=row.get("think", THINK), stop_token_ids=[end], **sampling)
                                     for row in chunk], use_tqdm=False)
            second, owner = [], []
            for index, result in enumerate(thoughts):
                for sample in result.outputs:
                    cut, ids = sample.finish_reason == "length", list(sample.token_ids)
                    if ids and ids[-1] == end:
                        ids = ids[:-1]
                    second.append(TokensPrompt(prompt_token_ids=prompts[index] + ids + (out_of_budget if cut else close)))
                    owner.append((index, cut, len(ids)))
            answers = llm.generate(second, [SamplingParams(n=1, max_tokens=chunk[index].get("answer", ANSWER), **sampling) for index, _ in owner], use_tqdm=False)
            records = [{"id": row["id"], "texts": [], "cut": [], "think_tokens": []} for row in chunk]
            for (index, cut, length), answer in zip(owner, answers):
                records[index]["texts"].append(answer.outputs[0].text)
                records[index]["cut"].append(cut)
                records[index]["think_tokens"].append(length)
            for record in records:
                file.write(json.dumps(record) + "\n")
            file.flush()


if __name__ == "__main__":
    main()
