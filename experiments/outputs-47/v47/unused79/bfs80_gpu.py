"""Idea Y on the GPU (after the reboot): the breadth-first-search prompt of bfs79.py for every matching task, N programs per task, with vLLM.
bfs80_gpu.py MODEL(7b|qwen3) N OUT.jsonl   run with .venv-vllm for the answers, then: apply80.py OUT.jsonl CSV N. Written with Claude."""
import json, os, re, sys
from pathlib import Path
O = Path(__file__).resolve().parents[1]; R = O.parent; MODEL, N, OUT = sys.argv[1], int(sys.argv[2]), Path(sys.argv[3])
src = (O / "v47/bfs79.py").read_text(); ASK = re.search(r'ASK = """(.*?)"""', src, re.S).group(1)
rows = json.load(open(O / "v78/bfs_rows.json"))  # {task: [description, signature]}, written by bfs79.py --rows
if __name__ == "__main__":
    from vllm import LLM, SamplingParams
    name = {"7b": "Qwen/Qwen2.5-Coder-7B-Instruct", "qwen3": "Qwen/Qwen3-8B"}[MODEL]; think = MODEL == "qwen3"
    llm = LLM(name, dtype="bfloat16", max_model_len=12288, gpu_memory_utilization=0.9, seed=2026)
    sp = SamplingParams(n=N, temperature=0.6 if think else 0.8, top_p=0.95, top_k=20 if think else -1, max_tokens=8192 if think else 700)
    out = llm.chat([[{"role": "user", "content": ASK.format(d=d, sig=s)}] for d, s in rows.values()], sp, chat_template_kwargs={"enable_thinking": think} if think else None)
    with open(OUT, "w") as f:
        for t, o in zip(rows, out): f.write(json.dumps({"task_id": t, "samples": [c.text.split("</think>")[-1] if think else c.text for c in o.outputs]}) + "\n")
    print("wrote", OUT)
