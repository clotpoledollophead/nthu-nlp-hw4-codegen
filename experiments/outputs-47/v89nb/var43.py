"""E343: like E338 (var38.py), but the judge finds its precedents itself: Qwen3.5-9B reads all 240 pairs (short sentence -> exact description of what the author's function returns) as a numbered list, then the new sentence with the two results, and names up to
five examples that show how the authors settle the point at which the two results differ. E338 takes the most similar sentences by common words, which often speak about something else. The examples that the four answers (two orders, the list in both directions) name
most often come last, after the most similar ones (12 in all). A task is never its own precedent; the same text for every task. Steps "choose_list" and "with_named"; the signal is stored as "shots". Usage: var43.py SOURCE OUT (SOURCE: a file made by var38.py). Written with Claude."""
import sys
from pathlib import Path
H = Path(__file__).resolve().parent; s = (H / sys.argv[1]).read_text()
def rep(a, b, n=1):
    global s; assert s.count(a) == n, (s.count(a), a[:90]); s = s.replace(a, b)
rep('else dict(max_model_len=8192, gpu_memory_utilization=0.90,', 'else dict(max_model_len=20480 if kind == "list answers" else 8192, gpu_memory_utilization=0.90,')
rep('''                            "answers": SamplingParams(n=2, temperature=0.6, top_p=0.95, max_tokens=400),''', '''                            "answers": SamplingParams(n=2, temperature=0.6, top_p=0.95, max_tokens=400),
                            "list answers": SamplingParams(n=2, temperature=0.6, top_p=0.95, max_tokens=400),''')
a = s.index('WITH_SHOTS = run_compare("with_precedents"'); b = s.index("\n# %%", a)
s = s[:a] + '''CHOOSE_EXAMPLES = """These tasks come from one collection of small Python exercises. For each one: the short sentence that sums up a finished function, then the exact description of what the author's function returns.

{pairs}

Now a new task of the same collection, for which only the short sentence is known:

{text}

One of the two results is what the author's own function returns. Which of the examples above show how the authors settle the point at which Result A and Result B differ?
First say in one line at which point the two results differ (for example: the kind of value that comes back, what comes back when nothing is found, the order, how items are counted or grouped, whether positions or values are returned). Then name up to five examples that settle this kind of point, the most helpful one first. An example that only has a similar topic does not help.

End with one line in the form
Examples: 12, 57, 130"""
FORM_LIST = sorted(FORM_WORDS, key=lambda tid: int(tid[5:]))


def list_prompt(key, pair, order):
    """All pairs with fixed numbers (the second order of the results reads them from the end); the task's own pair is left out."""
    numbered = [(n, tid) for n, tid in enumerate(FORM_LIST, 1)][:: 1 if order == "old first" else -1]
    pairs = "\\n".join(f"{n}. {SHORT_FORMS[tid]} -> {description(EXACT_FORMS[tid])}" for n, tid in numbered if tid != key.split("|")[0])
    return [{"role": "user", "content": CHOOSE_EXAMPLES.replace("{pairs}", pairs).replace("{text}", compare_text(pair, order))}]


OWN_KEYS = [key for key in PAIRS if key.split("|")[0] in OWN_WORDING]
NAMED_LISTS = run_compare("choose_list", "list answers", {f"{key}|{order}": list_prompt(key, PAIRS[key], order) for order in ORDERS2 for key in OWN_KEYS})


def named_precedents(key, most=6):
    """The examples that the four answers name most often, the most helpful one last."""
    points = Counter()
    for order in ORDERS2:
        for text in NAMED_LISTS[f"{key}|{order}"]["texts"]:
            line = re.findall(r"(?im)^\\W*examples\\W*:\\W*(.*)$", text)
            for place, n in enumerate(list(dict.fromkeys(int(x) for x in re.findall(r"\\d+", line[-1])))[:5] if line else []):
                if 1 <= n <= len(FORM_LIST) and FORM_LIST[n - 1] != key.split("|")[0]:
                    points[FORM_LIST[n - 1]] += 1 - place / 10
    return [tid for tid, _ in points.most_common(most)][::-1]


NAMED = {key: named_precedents(key) for key in OWN_KEYS}
print("examples named:", Counter(len(v) for v in NAMED.values()), "| already among the most similar ones:", f"{sum(tid in precedents(PAIRS[key]['row']) for key, v in NAMED.items() for tid in v) / max(1, sum(map(len, NAMED.values()))):.2f}")
similar_only = precedents


def precedents_for(key, pair, count=12):
    named = NAMED[key]
    return [tid for tid in similar_only(pair["row"], count + len(named)) if tid not in named][-(count - len(named)):] + named


def named_prompt(key, pair, order):
    lines = "\\n".join(f"- {SHORT_FORMS[tid]} -> {description(EXACT_FORMS[tid])}" for tid in precedents_for(key, pair))
    text = PRECEDENTS.replace("{lines}", lines).replace("{rules}", " and in the rules" if CHOSEN[key] else "").replace("The most similar ones, first", "Some similar ones and some that may settle the same point, first")
    return [{"role": "user", "content": compare_head(pair, order, CHOSEN[key]) + "\\n\\n" + text}]


WITH_SHOTS = run_compare("with_named", "verdicts", {f"{key}|{order}": named_prompt(key, PAIRS[key], order) for key in OWN_KEYS for order in ORDERS2})
''' + s[b:]
(H / sys.argv[2]).write_text(s); print(len(s), "characters")
