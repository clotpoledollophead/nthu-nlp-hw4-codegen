# Generative AI usage: written with help from Claude (Anthropic).
"""E258: verdicts asked in the positive form. Weakness found in E254: when a cut analysis was continued with "Contradicts:", the model often named the result that its own text had just called correct. Here it says which
result is correct. Stored in the same form as E254 (a = only A is wrong = only B is correct; both = both wrong), so eval254.py can read the file.
Usage: judge258.py new IN.jsonl OUT.jsonl SAMPLES MAX_TOKENS HUB REVISION              (answers that end with "Correct: A | B | both | neither"; the probabilities are read where the model writes the verdict,
                                                                                       cut answers are continued with "Correct:")
       judge258.py cut IN.jsonl[,..] ANSWERS.jsonl[,..] OUT.jsonl HUB REVISION          (saved answers of E242c that were cut before their verdict: continued with a positive sentence)"""
import json, math, re, sys
from pathlib import Path

OWN = re.compile(r"(?im)^\W*contradicts\W*(?:result\W*)?(?:A|B|both|neither|none)\W*$")
LINE = re.compile(r"(?im)^\W*correct\W*(?:result\W*)?(A|B|both|neither|none)\W*$")
WRONG = {"A": "b", "B": "a", "both": "neither", "neither": "both"}  # "only A is correct" = "B is wrong"


def main():
    mode, hub, revision = sys.argv[1], sys.argv[-2], sys.argv[-1]
    target = sys.argv[4] if mode == "cut" else sys.argv[3]
    done = {json.loads(line)["id"] for line in open(target)} if Path(target).exists() else set()
    rows = [r for p in sys.argv[2].split(",") for r in map(json.loads, open(p)) if r["id"] not in done]
    saved = {r["id"]: r["texts"] for p in sys.argv[3].split(",") for r in map(json.loads, open(p))} if mode == "cut" else {}
    if mode == "cut":
        rows = [r for r in rows if any(not OWN.search(x) for x in saved.get(r["id"], []))]
    if not rows:
        return
    from vllm import LLM, SamplingParams
    from vllm.inputs import TokensPrompt
    text_only = {"limit_mm_per_prompt": {"image": 0, "video": 0}} if "Qwen3.5" in hub else {}
    llm = LLM(model=hub, revision=revision, tokenizer_revision=revision, dtype="bfloat16", quantization="fp8",
              gpu_memory_utilization=0.90, enable_prefix_caching=True, seed=2026, max_model_len=8192, **text_only)
    tokenizer = llm.get_tokenizer()
    names = {}  # token id -> verdict word, for the token after "Correct:"
    for word, name in (("A", "A"), ("B", "B"), ("both", "both"), ("Both", "both"), ("neither", "neither"), ("Neither", "neither")):
        for form in (" " + word, word):
            names.setdefault(tokenizer.encode(form, add_special_tokens=False)[0], name)
    print("verdict tokens:", {tokenizer.decode([i]): n for i, n in names.items()})

    def chat(row):
        ids = tokenizer.apply_chat_template(row["messages"], tokenize=True, add_generation_prompt=True, enable_thinking=False)
        return list(ids["input_ids"]) if hasattr(ids, "keys") else list(ids)

    def verdict(options):
        """Probabilities of the four verdicts from the most likely tokens at one position."""
        p = {"a": 0.0, "b": 0.0, "both": 0.0, "neither": 0.0}
        for token, info in options.items():
            if token in names:
                p[WRONG[names[token]]] += math.exp(info.logprob)
        return {k: round(v, 5) for k, v in p.items()}

    with open(target, "a") as file:
        for start in range(0, len(rows), 512):
            chunk = rows[start:start + 512]
            prompts = [chat(row) for row in chunk]
            records = [{"id": row["id"], "p": [], "texts": [], "read": []} for row in chunk]
            if mode == "cut":
                flat = [(i, j, p + tokenizer.encode(x.rstrip() + "\n\nIn short, the result that agrees with the description is Result", add_special_tokens=False))
                        for i, (row, p) in enumerate(zip(chunk, prompts)) for j, x in enumerate(saved[row["id"]]) if not OWN.search(x)]
                for i, row in enumerate(chunk):
                    records[i]["p"] = [None] * len(saved[row["id"]])
            else:
                sampling = SamplingParams(n=int(sys.argv[4]), temperature=0.7, top_p=0.8, top_k=20, max_tokens=int(sys.argv[5]))  # no token probabilities here (they slow the generation down)
                flat = []
                for i, r in enumerate(llm.generate([TokensPrompt(prompt_token_ids=p) for p in prompts], sampling, use_tqdm=False)):
                    for j, s in enumerate(r.outputs):
                        hit = list(LINE.finditer(s.text)); text = s.text[:hit[-1].start(1)].rstrip() if hit else s.text.rstrip() + "\n\nCorrect:"  # up to the verdict word that the model wrote, or with the line added
                        records[i]["texts"].append(s.text); records[i]["p"].append(None); records[i]["read"].append(bool(hit)); flat.append((i, j, prompts[i] + tokenizer.encode(text, add_special_tokens=False)))
            if flat:
                answers = llm.generate([TokensPrompt(prompt_token_ids=ids[-8100:]) for _, _, ids in flat],
                                       SamplingParams(temperature=0.0, max_tokens=1, logprobs=20), use_tqdm=False)
                for (i, j, _), r in zip(flat, answers):
                    records[i]["p"][j] = verdict(r.outputs[0].logprobs[0])
            for record in records:
                file.write(json.dumps(record) + "\n")
            file.flush()
            print(f"{min(start + 512, len(rows))}/{len(rows)}", flush=True)


if __name__ == "__main__":
    main()
