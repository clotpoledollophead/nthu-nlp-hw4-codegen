"""E379 (a), the user's question of 12-25 ("can we fix this by looking at the input"): the author wrote the calls to try out the finished function. So the calls should be more likely after a program that does what the author meant than after another one (repeated values for a function about repeated values, lists of different
lengths where the length matters). Like the reverse test of step 10, but for the short descriptions and with the given calls instead of the sentence as the text whose log-probability is taken: six similar solved tasks (program, calls), then a typical program of a result, then the calls of this task. Only the inputs that every program gets anyway;
no results. Two models: Qwen3.5-9B (inputs35) and Coder-7B (inputs7). Recorded as further evidence, no decision changes. Usage: var73.py SOURCE OUT. Generative AI usage: written with Claude."""
import sys; from pathlib import Path
H = Path(__file__).resolve().parent; s = (H / sys.argv[1]).read_text()
def sub(a, b, n=1):
    global s; assert s.count(a) == n, (s.count(a), a[:90]); s = s.replace(a, b)
CODE = '''

INPUTS_INTRO = "Programs of one collection, each followed by the calls with which its author tried it out.\\n\\n"


def tried_calls(row):
    return "".join("\\n" + shorten(re.sub(r",\\s*\\)$", ")", call), 300) for call in call_texts(row)[:5])


def input_examples(row, count=6):
    """The most similar solved tasks with their calls, the most similar one last."""
    shown = {}
    for example in similar_examples(row, len(EXAMPLES)):
        if len(shown) < count and len(example["code"]) < 900:
            shown.setdefault(example["task_id"], f"Program:\\n{fenced(bare_code(example['code']))}\\nCalls:{tried_calls(example)}\\n\\n")
    return INPUTS_INTRO + "".join(list(shown.values())[::-1])


INPUT_PROMPTS = {}  # {"task|result|number of the program": (text before the calls, calls)}
for key, pair in PAIRS.items():
    tid = pair["row"]["task_id"]
    if tid not in OWN_WORDING:
        continue
    for name, codes in ((f"{tid}|answer", pair["codes"]["old"]), (key, pair["codes"]["new"])):
        if f"{name}|0" not in INPUT_PROMPTS:
            for number, code in enumerate(typical_programs(codes)):
                INPUT_PROMPTS[f"{name}|{number}"] = (input_examples(pair["row"]) + f"Program:\\n{fenced(code)}\\nCalls:", tried_calls(pair["row"]))


def input_evidence(name, model):
    """Difference of the log-probabilities of the calls after the typical programs of the two results."""
    logs = {}
    for i, record in run_compare(name, "reverse", INPUT_PROMPTS, model).items():
        logs.setdefault(i.rsplit("|", 1)[0], []).append(record["ll"])
    mean_ = {i: max(x) + math.log(sum(math.exp(y - max(x)) for y in x) / len(x)) for i, x in logs.items()}
    return {key: mean_[key] - mean_[key.split("|")[0] + "|answer"] for key in PAIRS if key in mean_ and key.split("|")[0] + "|answer" in mean_}


INPUTS35 = input_evidence("inputs35", QWEN35)
INPUTS7 = input_evidence("inputs7", CODER_VLLM)
'''
a = '''           if key in LIKELIHOOD and key.split("|")[0] + "|answer" in LIKELIHOOD}
'''
sub(a, a + CODE)
(H / sys.argv[2]).write_text(s); print(len(s), "characters"); compile("\n".join(c.split("\n", 1)[1] for c in s.split("# %%") if c.strip() and not c.startswith(" [markdown]")), "var73", "exec")
