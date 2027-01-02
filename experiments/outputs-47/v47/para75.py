"""V75: automatic restatement as an error finder. Qwen3.5-9B (no thinking) restates every description in three ways, Qwen3-8B
(thinking) solves each restatement alone; tasks where these answers agree on something else than the vote are read again.
Works on the original test descriptions (no clarify69 / clarify70) and on the 134 validation tasks (HW4_VAL wording).
  ask  OUT          restatement prompts (ids: [V:]TASK|a, |b, |c)           [run once with and once without HW4_VAL, appends]
  solve REST OUT    step-4 prompts with the description replaced by the restatement  [same]
Usage: [HW4_VAL=...] python para75.py ask|solve ..."""
# Generative AI usage: written with help from Claude (Anthropic).
import json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, str(Path(__file__).parent.parent))
import common47 as C

RULE = ("Keep the meaning exactly: do not add, drop or change any requirement (what is returned, its type and order, limits, special "
        "cases). Do not write code, do not explain how to solve it and do not give results for the calls. Output only the rewritten "
        "description, in at most 120 words.")
STYLE = {
    "a": "Rewrite the description of this exercise in plain, simple words and short sentences: what the function is given, what it has to find out, and what it returns.",
    "b": "Rewrite the description of this exercise as a precise specification. Say exactly what every condition, step and special term in it means.",
    "c": "Rewrite the description of this exercise the way a textbook or a programming contest would state it. If the exercise or a term in it has a standard name, use that name and give its usual definition.",
}
ROWS = {("V:" if C.VAL_MODE else "") + r["task_id"]: r for r in (C.DEV if C.VAL_MODE else C.TEST)}
split = lambda r: r["prompt"].split("\n\nImplement this Python function:")


def clean(t):
    t = re.sub(r"<think>.*?</think>", "", t, flags=re.S).strip()
    t = re.sub(r"^(?:\*\*)?(?:rewritten )?description:?(?:\*\*)?:?\s*", "", t, flags=re.I).strip().strip('"').strip()
    return t if t and len(t) < 1500 and "```" not in t else ""


if sys.argv[1] == "ask":
    assert not any(r.get("clarified") for r in ROWS.values())
    with open(sys.argv[2], "a") as f:
        for i, r in ROWS.items():
            for s, how in STYLE.items():
                f.write(json.dumps({"id": f"{i}|{s}", "messages": [{"role": "user", "content": f"{C.with_calls(r)}\n\n{how} {RULE}"}]}) + "\n")
    print("restatement prompts", 3 * len(ROWS))
else:
    n = bad = 0
    with open(sys.argv[3], "a") as f:
        for x in map(json.loads, open(sys.argv[2])):
            i, s = x["id"].split("|")
            if i not in ROWS: continue
            t = clean(x["texts"][0]); r = dict(ROWS[i])
            if not t: bad += 1; continue
            r["prompt"] = t + "\n\nImplement this Python function:" + split(r)[1]
            f.write(json.dumps({"id": x["id"], "messages": C.chat_q3(r)}) + "\n"); n += 1
    print("solve prompts", n, "| unusable restatements", bad)
