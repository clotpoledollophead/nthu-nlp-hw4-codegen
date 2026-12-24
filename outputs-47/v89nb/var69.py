"""E366: a slower look that stops before its last line (its reasoning and its text both ran into their limits) gets the line "Answer:" added to its own text, and the probabilities of A and B at this place are its vote. Before, such answers were left out (versions 89 to 92) or counted as undecided (E365). Apply last (also after
var65.py or var67.py, the second look at the closest decisions). Usage: var69.py SOURCE OUT. Generative AI usage: written with Claude."""
import re, sys; from pathlib import Path
H = Path(__file__).resolve().parent; s = (H / sys.argv[1]).read_text()
def sub(a, b, n=1):
    global s; assert s.count(a) == n, (s.count(a), a[:90]); s = s.replace(a, b)
sub('''given text after a prompt."""
import json, math, re, sys''', '''given text after a prompt. "choices": an own answer that stopped before its last line, with "Answer:" added; the probabilities of A and B."""
import json, math, re, sys''')
sub('''            else:
                prompts = [encode(row["prefix"]) if kind == "plain" else chat(row) for row in chunk]
''', '''            elif kind == "choices":
                prompts = [TokensPrompt(prompt_token_ids=(chat(row) + encode(row["text"].rstrip() + "\\n\\nAnswer:"))[-8100:])
                           for row in chunk]
                records = []
                for row, result in zip(chunk, llm.generate(prompts, SamplingParams(temperature=0.0, max_tokens=1, logprobs=20),
                                                           use_tqdm=False)):
                    p = {"a": 0.0, "b": 0.0}
                    for token, info in result.outputs[0].logprobs[0].items():
                        if names.get(token) in p:
                            p[names[token]] += math.exp(info.logprob)
                    records.append({"id": row["id"], "p": p})
            else:
                prompts = [encode(row["prefix"]) if kind == "plain" else chat(row) for row in chunk]
''')
sub('''    """prompts: {id: messages, or a text for "plain", or (prefix, target) for "reverse"}. Returns {id: record}."""
''', '''    """prompts: {id: messages, or a text for "plain", or (prefix, target) for "reverse", or (messages, text) for "choices"}.
    Returns {id: record}."""
''')
sub('''        form = {"plain": lambda x: {"prefix": x}, "reverse": lambda x: {"prefix": x[0], "target": x[1]}}
''', '''        form = {"plain": lambda x: {"prefix": x}, "reverse": lambda x: {"prefix": x[0], "target": x[1]},
                "choices": lambda x: {"messages": x[0], "text": x[1]}}
''')
i, j = s.index("def picked(records, key, numbers):"), s.index("\n\nSIGNALS = {key: signals(key) for key in PAIRS}"); s = s[:i] + '''def ask_again_for_a_choice(name, prompts, records):
    """Every answer as a vote from -1 (A) to 1 (B). If an answer stopped before its last line, the model gets its own text back
    with "Answer:" added, and the vote is P(B) - P(A) at this place."""
    letters = {f"{i}|{n}": re.findall(r"(?i)answer\\W{0,6}(?:result\\W{0,3})?([AB])\\b", text)
               for i, *_ in prompts for n, text in enumerate(records[i]["texts"])}
    cut = {f"{i}|{n}": (messages, records[i]["texts"][n]) for i, messages, *_ in prompts for n in range(len(records[i]["texts"]))
           if not letters[f"{i}|{n}"]}
    ends = run_compare(name, "choices", cut) if cut else {}
    vote = lambda i: (1 if letters[i][-1].upper() == "B" else -1) if letters[i] else ends[i]["p"]["b"] - ends[i]["p"]["a"]
    return {i: [vote(f"{i}|{n}") for n in range(len(records[i]["texts"]))] for i, *_ in prompts}


def picked(votes, key, numbers):
    """Mean of the votes: 1 for the second result of the pair, -1 for the first one."""
    mine = [vote * (1 if order == "old first" else -1) for order in ORDERS2 for number in range(numbers)
            for vote in votes[f"{key}|{order}|{number}"]]
    return sum(mine) / len(mine)
''' + s[j:]
a = '''LOOKS = run_qwen("think", QWEN35, ['''; i = s.index(a); j = s.index("], 1024)\n", i) + len("], 1024)\n"); inner = s[i + len(a):j - len("], 1024)\n")]
s = s[:i] + "ASKED = [" + re.sub(r"\n {" + str(len(a) - len("ASKED = [")) + "}", "\n", inner) + ''']
LOOKS = run_qwen("think", QWEN35, ASKED, 1024)
LOOKS = ask_again_for_a_choice("last_line", ASKED, LOOKS)
''' + s[j:]
if "MORE_LOOKS" in s:
    a = '''MORE_LOOKS = run_qwen("again_think", QWEN35, ['''; i = s.index(a); j = s.index("], 1024)\n", i) + len("], 1024)\n"); inner = s[i + len(a):j - len("], 1024)\n")]
    s = s[:i] + "ASKED = [" + re.sub(r"\n {" + str(len(a) - len("ASKED = [")) + "}", "\n", inner) + ''']
MORE_LOOKS = run_qwen("again_think", QWEN35, ASKED, 1024)
MORE_LOOKS = ask_again_for_a_choice("again_last_line", ASKED, MORE_LOOKS)
''' + s[j:]
    sub('''{i: {"texts": MORE_LOOKS[i]["texts"] + (LOOKS[i]["texts"] if i in LOOKS else [])} for i in ids}''', '''{i: MORE_LOOKS[i] + LOOKS.get(i, []) for i in ids}''')
old = " An answer whose reasoning ends without a choice counts as undecided."
if old in s: sub(old, "")
b = "Both orders are asked twice, the exact descriptions again with and without the chosen rules."; b = b if b in s else "Both orders are asked twice."; sub(b, b + ' If an answer stops before its last line, because its reasoning and its text both ran into their limits, the model gets its own text back with "Answer:" added, and the probabilities of A and B at this place are its vote.')
(H / sys.argv[2]).write_text(s); print(len(s), "characters"); compile("\n".join(c.split("\n", 1)[1] for c in s.split("# %%") if c.strip() and not c.startswith(" [markdown]")), "var69", "exec")
