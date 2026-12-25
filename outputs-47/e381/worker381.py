"""E381 (b): writes the analysis (no hidden reasoning) and reads the probabilities of the 20 letters at both grades. Usage: worker381.py IN OUT MODEL REVISION. Every line: id, texts, g = [[grade 1, grade 2, share of the 20 letters at both places], ...], grades from 0 (T) to 1 (A). Written with Claude."""
import json, math, re, sys
from pathlib import Path
TAGS = [re.compile(rf"<score_{i}>\s*([A-Ta-t])\b") for i in (1, 2)]
def places(text):
    """The text up to the first and up to the second letter (without the space, which belongs to the letter's token); lines that are missing (the answer was cut or forgot them) are added."""
    a = list(TAGS[0].finditer(text)); one = text[:a[-1].start(1)].rstrip() if a else text.rstrip() + "\n\n<score_1>"
    return one, (lambda letter: one + " " + letter + " </score_1>\n<score_2>"), (a[-1][1].upper() if a else None)
def main():
    source, target, hub, revision = sys.argv[1:]; done = {json.loads(l)["id"] for l in open(target)} if Path(target).exists() else set(); rows = [r for r in map(json.loads, open(source)) if r["id"] not in done]
    if not rows: return
    from vllm import LLM, SamplingParams
    from vllm.inputs import TokensPrompt
    llm = LLM(model=hub, revision=revision, tokenizer_revision=revision, dtype="bfloat16", seed=2026, quantization="fp8", max_model_len=8192, gpu_memory_utilization=0.90, enable_prefix_caching=True, limit_mm_per_prompt={"image": 0, "video": 0}); tok = llm.get_tokenizer(); enc = lambda s: tok.encode(s, add_special_tokens=False)
    letter = {}
    for i in range(20):
        for form in (chr(65 + i), " " + chr(65 + i)):
            if len(enc(form)) == 1: letter[enc(form)[0]] = i
    assert len(set(letter.values())) == 20
    def chat(r): ids = tok.apply_chat_template(r["messages"], tokenize=True, add_generation_prompt=True, enable_thinking=False); return list(ids["input_ids"]) if hasattr(ids, "keys") else list(ids)
    def read(prompts):
        out = []
        for o in llm.generate([TokensPrompt(prompt_token_ids=p[-8100:]) for p in prompts], SamplingParams(temperature=0.0, max_tokens=1, logprobs=20), use_tqdm=False):
            p = [0.0] * 20
            for t, info in o.outputs[0].logprobs[0].items():
                if t in letter: p[letter[t]] += math.exp(info.logprob)
            out.append(p)
        return out
    grade = lambda p: sum(x * (19 - i) / 19 for i, x in enumerate(p)) / sum(p) if sum(p) else None
    with open(target, "a") as file:
        for s in range(0, len(rows), 510):
            chunk = rows[s:s + 510]; P = [chat(r) for r in chunk]; res = llm.generate([TokensPrompt(prompt_token_ids=p) for p in P], SamplingParams(n=2, temperature=0.7, top_p=0.8, top_k=20, max_tokens=600), use_tqdm=False)
            flat = [(i, x.text, places(x.text)) for i, o in enumerate(res) for x in o.outputs]; one = read([P[i] + enc(pl[0]) for i, _, pl in flat])
            two = read([P[i] + enc(pl[1](pl[2] or chr(65 + max(range(20), key=p.__getitem__)))) for (i, _, pl), p in zip(flat, one)]); rec = [{"id": r["id"], "texts": [], "g": []} for r in chunk]
            for (i, text, _), a, b in zip(flat, one, two): rec[i]["texts"].append(text); rec[i]["g"].append([grade(a), grade(b), min(sum(a), sum(b))])
            file.write("".join(json.dumps(r) + "\n" for r in rec)); file.flush(); print(f"{s + len(chunk)}/{len(rows)}", flush=True)
if __name__ == "__main__": main()
