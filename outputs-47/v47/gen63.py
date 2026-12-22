"""V63: targeted resampling on the contested tasks of V61 (the 112 dev + test ids of ../v62/o_in.jsonl: runner-up
group >= 0.2 x winner's votes). Qwen3-8B (same model, vLLM, thinking, --think 8192) writes 12 more step-4 candidates
per task with two prompts, 6 each:
  A: the step-4 prompt unchanged (another seed, longer reasoning budget);
  B: the step-4 prompt, but first work out from the description alone what each listed call should return.
Each extra candidate gets the step-5 self-repair prompt (same as vote47 prep5). vote47 --extra adds them to the vote.

  prep  OUT        : step-4 prompts, ids TID|A and TID|B, n = 6
  prep5 IN OUT     : step-5 prompts for the q47 output IN, ids TID|A|j, TID|B|j
Usage: python gen63.py prep ../v63/x4_in.jsonl ; python gen63.py prep5 ../v63/x4_out.jsonl ../v63/x5_in.jsonl"""
# Generative AI usage: written with help from Claude (Anthropic).
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, str(Path(__file__).parent.parent))
from common47 import g, TASKS, with_calls, chat_q3, chat_fix

TAIL_B = ("First, using the description alone, work out what each call listed above should return: the value, its type "
          "and its format. Then write the complete Python function `{entry}` so that it returns exactly that. Follow "
          "every detail of the description exactly (return value and type, ordering, bounds, edge cases). Give the "
          "final code in one ```python block with the imports it needs and no tests or examples.")
BY_ID = {r["task_id"]: r for r in TASKS}
CONTESTED = [json.loads(l)["id"] for l in open(Path(__file__).parent.parent / "v62" / "o_in.jsonl")]

if __name__ == "__main__":
    if sys.argv[1] == "prep":
        with open(sys.argv[2], "w") as f:
            for tid in CONTESTED:
                r = BY_ID[tid]
                f.write(json.dumps({"id": f"{tid}|A", "messages": chat_q3(r), "n": 6}) + "\n")
                b = [{"role": "user", "content": with_calls(r) + "\n\n" + TAIL_B.format(entry=r["entry_point"])}]
                f.write(json.dumps({"id": f"{tid}|B", "messages": b, "n": 6}) + "\n")
        print(f"step-4 extra prompts: {2 * len(CONTESTED)} for {len(CONTESTED)} tasks")
    elif sys.argv[1] == "prep5":
        n = 0
        with open(sys.argv[3], "w") as f:
            for x in map(json.loads, open(sys.argv[2])):
                r = BY_ID[x["id"].split("|")[0]]
                for j, t in enumerate(x["texts"]):
                    code = g["clean_code"](t, r)
                    if code and r["inputs"]:
                        f.write(json.dumps({"id": f"{x['id']}|{j}", "messages": chat_fix(r, code), "n": 1}) + "\n"); n += 1
        print(f"step-5 extra prompts: {n}")
