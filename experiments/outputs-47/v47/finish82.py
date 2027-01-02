"""Answers of clause82 that hit the 1024-token limit before their code ended: let the same model continue them (<= 3072 more tokens). The
reasoning was not saved, so the model continues from the prompt and its own unfinished answer. finish82.py IN.jsonl ANS1,ANS2 OUT.jsonl. Written with Claude."""
import json, sys
def main():
    from vllm import LLM, SamplingParams
    from vllm.inputs import TokensPrompt
    P = {x["id"]: x["messages"] for x in map(json.loads, open(sys.argv[1]))}; A = [json.loads(l) for f in sys.argv[2].split(",") for l in open(f)]
    todo = [(i, j) for i, x in enumerate(A) for j, s in enumerate(x["texts"]) if s.count("```") < 2]; print(len(todo), "of", sum(len(x["texts"]) for x in A), "answers to finish", flush=True)
    R = "c202236235762e1c871ad0ccb60c8ee5ba337b9a"
    llm = LLM(model="Qwen/Qwen3.5-9B", revision=R, tokenizer_revision=R, dtype="bfloat16", quantization="fp8", gpu_memory_utilization=0.92, seed=2026, max_model_len=8192, limit_mm_per_prompt={"image": 0, "video": 0})
    tok = llm.get_tokenizer(); ps = []
    for i, j in todo:
        t = tok.apply_chat_template(P[A[i]["id"]], tokenize=False, add_generation_prompt=True, enable_thinking=False) + A[i]["texts"][j]
        ps.append(TokensPrompt(prompt_token_ids=tok.encode(t, add_special_tokens=False)))
    o = llm.generate(ps, SamplingParams(n=1, max_tokens=3072, temperature=0.6, top_p=0.95, top_k=20))
    for (i, j), y in zip(todo, o): A[i]["texts"][j] += y.outputs[0].text; A[i].setdefault("finished", []).append(j)
    open(sys.argv[3], "w").write("".join(json.dumps(x) + "\n" for x in A)); print("still without complete code:", sum(s.count("```") < 2 for x in A for s in x["texts"]))
if __name__ == "__main__": main()
