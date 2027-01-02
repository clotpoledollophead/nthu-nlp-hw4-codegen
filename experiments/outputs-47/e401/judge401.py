"""E401, GPU part (Qwen3.5-9B, no hidden reasoning). 1. For every solved comparison of the pool the model is told which result is right and explains it in two or three sentences. 2. X: a new comparison after 8 solved ones with these explanations; the model answers in the same short form, 4 answers per order. 3. S: a new comparison after 24 solved ones without
explanations; only the probabilities of the verdict are read. In the second order all results, also those of the examples, change places. Ideas: an annotator's own earlier decisions as examples (Opt-ICL, arXiv 2510.07105), solved right/wrong pairs for a verifier (Many-Shot ICL, 2404.11018), explanations written by the small model itself (Self-AMPLIFY, 2402.12038).
Usage: judge401.py POOL ASK OUT STAGE [dry]. Written with Claude."""
import json, math, os, re, sys, time
from pathlib import Path
QWEN35 = ("Qwen/Qwen3.5-9B", "c202236235762e1c871ad0ccb60c8ee5ba337b9a"); ORDERS = ("old first", "new first"); LINE = re.compile(r"(?im)^\W*correct\W*(?:result\W*)?(A|B|both|neither|none)\W*$")
INTRO = """All tasks below come from one collection. Their short descriptions, function names and programs follow the same habits: what is returned and in which form, how things are counted, what happens in special cases. For each task you see the results of two programs. Decide which result the author's own program returns."""
LONG = """Answer in two or three short sentences: at which point do the two results differ, and which words of the description decide it? If the words leave it open, say which habit of the collection fits. Do not work out how the values came about. Then end with the line "Correct: A" or "Correct: B"."""
SHORT = """Answer only with the line "Correct: A" or "Correct: B"."""
EXPLAIN = """{text}

In this collection Result {right} is the correct one: it is what the author's own program returns.
Explain this in two or three short sentences, for somebody who will judge other tasks of the same collection: at which point do the two results differ, and which words of the description decide it? If the words leave it open, say so and name the habit of the collection that decides it. Do not work out how the values came about, and do not write anything else."""
def letter(p, order): return "A" if (p["right"] == "old") == (order == "old first") else "B"
def shown(p, order): return ORDERS[(p["flip"] + (order == "new first")) % 2]
def turns(a, order, pool, why, n):
    out = []
    for t in a["demos"][:n][::-1]:  # the most similar one last
        p = pool[t]; o = shown(p, order); out += [{"role": "user", "content": p["texts"][o]}, {"role": "assistant", "content": (why[f"{t}|{o}"] + "\n\n" if why else "") + f"Correct: {letter(p, o)}"}]
    out.append({"role": "user", "content": a["texts"][order]}); out[0] = {"role": "user", "content": INTRO + "\n" + (LONG if why else SHORT) + "\n\n" + out[0]["content"]}; return out
def tidy(s):
    s = re.sub(r"\s+", " ", re.sub(r"(?im)^\W*correct\W*.*$", "", s.replace("**", ""))).strip()
    if len(s) > 650: s = s[:650].rsplit(". ", 1)[0].rstrip(".") + "."
    return s
def main():
    pool, ask, out, stage = json.loads(Path(sys.argv[1]).read_text()), json.loads(Path(sys.argv[2]).read_text()), Path(sys.argv[3]), sys.argv[4]; dry = len(sys.argv) > 5; ask = [a for a in ask if str(a["stage"]) in stage]
    done = {tuple(r["id"]): r for r in map(json.loads, out.open())} if out.exists() else {}
    if dry:
        why = {f"{t}|{o}": "The results differ in one point. The words decide it." for t in pool for o in ORDERS}; print(json.dumps(turns(ask[0], ORDERS[0], pool, why, 2), indent=1)[:3500]); print(EXPLAIN.format(text="...", right="A")); print(len(ask), "comparisons"); return
    from vllm import LLM, SamplingParams; from vllm.inputs import TokensPrompt
    llm = LLM(model=QWEN35[0], revision=QWEN35[1], tokenizer_revision=QWEN35[1], dtype="bfloat16", seed=2026, max_model_len=8192, gpu_memory_utilization=0.90, enable_prefix_caching=True, quantization="fp8", limit_mm_per_prompt={"image": 0, "video": 0}); tok = llm.get_tokenizer()
    encode = lambda s: tok.encode(s, add_special_tokens=False); names = {encode(f)[0]: w.lower() for w in ("A", "B", "both", "Both", "neither", "Neither") for f in (w, " " + w)}
    def chat(messages):
        ids = tok.apply_chat_template(messages, tokenize=True, add_generation_prompt=True, enable_thinking=False); return list(ids["input_ids"]) if hasattr(ids, "keys") else list(ids)
    def read(prompts):
        out_ = []
        for r in llm.generate([TokensPrompt(prompt_token_ids=p[-8100:]) for p in prompts], SamplingParams(temperature=0.0, max_tokens=1, logprobs=20), use_tqdm=False):
            q = {"a": 0.0, "b": 0.0, "both": 0.0, "neither": 0.0}
            for token, info in r.outputs[0].logprobs[0].items():
                if token in names: q[names[token]] += math.exp(info.logprob)
            out_.append(q)
        return out_
    say = lambda *x: print(time.strftime("%H:%M:%S"), *x, flush=True)
    with out.open("a") as file:
        def save(rows): [file.write(json.dumps(r) + "\n") for r in rows]; file.flush()
        todo = [(t, o) for t in sorted(pool) for o in ORDERS if ("why", t, o) not in done]
        if todo:
            rs = llm.generate([TokensPrompt(prompt_token_ids=chat([{"role": "user", "content": EXPLAIN.format(text=pool[t]["texts"][o], right=letter(pool[t], o))}])) for t, o in todo], SamplingParams(temperature=0.0, max_tokens=220), use_tqdm=False)
            rows = [{"id": ["why", t, o], "text": tidy(r.outputs[0].text)} for (t, o), r in zip(todo, rs)]; save(rows); done.update({tuple(r["id"]): r for r in rows})
        why = {f"{t}|{o}": done[("why", t, o)]["text"] for t in pool for o in ORDERS}; say(len(why), "explanations")
        todo = [(a, o) for a in ask for o in ORDERS if ("X", a["set"], a["key"], o) not in done and not os.environ.get("ONLY_S")]
        for s in range(0, len(todo), 256):
            part = todo[s:s + 256]; prompts = [chat(turns(a, o, pool, why, 8)) for a, o in part]; rs = llm.generate([TokensPrompt(prompt_token_ids=p) for p in prompts], SamplingParams(n=4, temperature=0.7, top_p=0.8, top_k=20, max_tokens=300), use_tqdm=False); second, texts = [], []
            for p, r in zip(prompts, rs):
                for x in r.outputs:
                    hit = list(LINE.finditer(x.text)); texts.append(x.text); second.append(p + encode(x.text[:hit[-1].start(1)].rstrip() if hit else x.text.rstrip() + "\n\nCorrect:"))
            q = read(second); save([{"id": ["X", a["set"], a["key"], o], "p": q[4 * i:4 * i + 4], "texts": texts[4 * i:4 * i + 4]} for i, (a, o) in enumerate(part)]); say("X", s + len(part), "of", len(todo))
        todo = [(a, o) for a in ask for o in ORDERS if ("S", a["set"], a["key"], o) not in done]
        for s in range(0, len(todo), 512):
            part = todo[s:s + 512]; q = read([chat(turns(a, o, pool, None, 24)) + encode("Correct:") for a, o in part]); save([{"id": ["S", a["set"], a["key"], o], "p": [x]} for (a, o), x in zip(part, q)]); say("S", s + len(part), "of", len(todo))
if __name__ == "__main__": main()
