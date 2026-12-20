"""E29 / V21 step 1: benchmark frozen code models under 2B on the assignment's own MBPP tasks.

Same prompt as V3 (system prompt + the 3 fixed few-shot examples), 1 greedy + 8 samples at T = 1.0 per task,
execution voting, scored with the tasks' asserts. Tasks: the 31 dev tasks + the 100 training tasks that are not
few-shot examples (no model is trained here, so the training tasks are fair evaluation data).
Usage: python bench21.py <tag> <hub id> [--trust] [--cache DIR] [--think-off]
"""
# Generative AI usage: written with help from Claude (Anthropic).
import argparse, re, gc, json, os, sys, time
from pathlib import Path

ROOT = Path("/home/S115065538/nthu-nlp-hw4-codegen")
OUT = ROOT / "outputs-21"
ap = argparse.ArgumentParser()
ap.add_argument("tag"); ap.add_argument("hub_id")
ap.add_argument("--trust", action="store_true"); ap.add_argument("--cache")
ap.add_argument("--think-off", action="store_true"); ap.add_argument("--batch", type=int, default=8)
ap.add_argument("--limit", type=int, default=0)
# Reasoning models (e.g. DeepCoder): longer answers, the vendor's sampling settings, no system role,
# and only the text after </think> is searched for code.
ap.add_argument("--max-new", type=int, default=512)
ap.add_argument("--inference-only", action="store_true", help="never trained: the limit is 10B by name")
ap.add_argument("--temperature", type=float, default=1.0)
ap.add_argument("--top-p", type=float, default=1.0)
ap.add_argument("--no-system", action="store_true")
ap.add_argument("--strip-think", action="store_true")
ap.add_argument("--template-kw", default=None, help="E122: JSON of extra chat-template arguments, e.g. reasoning_effort")
ap.add_argument("--shot-think", default=None, help="E122: give few-shot answers this empty think field, e.g. think_faster (K2-Horizon template needs one)")
ap.add_argument("--prefill", default="", help="E122: text appended after the generation prompt (e.g. close the think block)")
ap.add_argument("--min-p", type=float, default=0.0, help="E125: min-p sampling (Nguyen et al., ICLR 2025)")
ap.add_argument("--cd-amateur", default=None, help="E126: contrastive decoding amateur model (Li et al. 2023; O'Brien & Lewis 2023)")
ap.add_argument("--cd-beta", type=float, default=0.5); ap.add_argument("--cd-alpha", type=float, default=0.1)
ap.add_argument("--prompt-format", default="plain", choices=["plain", "repeat2", "repeat3", "re2", "docstring"],
                help="E127-E129: how each problem (shots and task) is shown: prompt repetition (Leviathan et al. 2025), "
                     "re-reading (RE2, Xu et al. EMNLP 2024), or the description as the function's docstring")
ap.add_argument("--top-nsigma", type=float, default=0.0,
                help="E132: top-n-sigma sampling (Tang et al., ACL 2025): keep tokens with logit >= max - n * std")
ap.add_argument("--uscd", action="store_true",
                help="E136: USCD-style selective self-contrast (Wang et al. 2024, arXiv 2409.05923): the same model on a "
                     "'lame' prompt (no system prompt, no few-shot examples) is contrasted only at uncertain steps")
ap.add_argument("--uscd-tau", type=float, default=0.5, help="contrast only when the top token's probability < tau")
ap.add_argument("--test", action="store_true", help="E120: also generate the 600 test tasks (not scored; for a submission CSV)")
ap.add_argument("--sample-seed", type=int, default=None, help="torch seed for sampling (default: SEED); few-shot examples unchanged")
# E40 hard prompt search: system prompt wording and few-shot examples (inference only).
ap.add_argument("--vlm", action="store_true",
                help="multimodal checkpoint (e.g. Ministral-3): load with AutoModelForImageTextToText, text input only")
ap.add_argument("--generic-tokenizer", action="store_true",
                help="load tokenizer.json with PreTrainedTokenizerFast (CodeQwen1.5: transformers 5 maps it to the wrong class)")
ap.add_argument("--system", default="base", help="system prompt variant, see SYSTEM_PROMPTS")
ap.add_argument("--n-shots", type=int, default=3, help="number of few-shot examples")
ap.add_argument("--shot-seed", type=int, default=None,
                help="draw all examples with this seed (default: the V3 examples, then extra ones from seed 1)")
ap.add_argument("--rewrites", default=None, help="E74: JSON {task_id: description} replacing the description of tasks and shots")
ap.add_argument("--orig-shots", action="store_true", help="E74: with --rewrites, keep the original few-shot descriptions")
ap.add_argument("--shot-ids", default=None, help="E74: comma-separated train task ids used as the few-shot examples")
ap.add_argument("--pred-asserts", default=None,
                help="E161: JSON {task_id: [predicted output text per input]} (base-model recall, base152.py pred); the "
                     "user turn ends with 'Your code should pass these tests:' and the predicted asserts (MBPP's "
                     "original prompt style). Few-shot examples show their real asserts.")
ap.add_argument("--pa-minlp", type=float, default=None,
                help="E163: with --pred-asserts from base152.py --lp ([text, sum, n, min lp] per call), keep only "
                     "predictions whose lowest token log-prob is above this")
ap.add_argument("--scot", action="store_true",
                help="E75: structured chain-of-thought (Li et al., TOSEM 2025): plan (input, output, numbered "
                     "sequence/branch/loop steps) before the code; the 3 V21 examples get hand-written plans")
ap.add_argument("--reason", default=None, choices=["scot", "plan", "cgo", "tdp", "mot", "tdpe", "tdpr", "sek", "rar",
                                                   "stepback", "analog", "recall", "musts"],
                help="E75-E79: reasoning written before the code (system prompt + hand-written reasoning for the 3 examples)")
ap.add_argument("--beams", type=int, default=0,
                help="E50: beam search with this many beams replaces greedy; the top beam is candidate 0, all beams are saved")
ap.add_argument("--think-on", action="store_true", help="pass enable_thinking=True (Bolt E4B's template defaults to off)")
ap.add_argument("--think-marker", default="</think>", help="text that ends the reasoning, for --strip-think")
ap.add_argument("--keep-special", action="store_true", help="decode with special tokens (needed when the marker is one)")
args = ap.parse_args()

os.environ.setdefault("HW4_DATA_DIR", str(ROOT / "data"))
os.environ.setdefault("HW4_OUTPUT_DIR", str(OUT))
nb = json.loads((ROOT / "NLP_HW4_NTHU_115065538-3.ipynb").read_text())
src = lambda i: "".join(nb["cells"][i]["source"])
g = {}
exec(src(3), g); exec(src(9), g); exec(src(10), g); exec(src(12).split("\n\ndef report")[0], g)

def nominal_size_b(name):
    """Size in billions written in the model name, e.g. 'Qwen3-1.7B' -> 1.7. The assignment's size limit is
    judged by this nominal size, not by the counted parameters."""
    sizes = re.findall(r"(\d+(?:\.\d+)?)[bB](?![a-zA-Z])", name.split("/")[-1])
    assert sizes, f"no size in the model name {name!r}"
    return float(sizes[-1])


import random, torch
from transformers import AutoModelForCausalLM, AutoTokenizer, GenerationConfig

SEED = 2026
BASE = ("Return only concise Python source. Define the requested function with its exact name. "
        "Include any required standard-library imports. Follow all rules and edge cases. "
        "Do not include a docstring, test or explanation.")
SYSTEM_PROMPTS = {
    "base": BASE,
    "edge": BASE + " Handle edge cases such as empty inputs, zero, negative numbers and duplicates. "
            "Return exactly the type the task implies (bool, int, float, str, list, tuple or dict).",
    "style": BASE + " Match the conventions of the examples: return the result instead of printing it, "
             "keep the given signature, and prefer the simplest direct solution.",
    "literal": BASE + " When the description is ambiguous, choose its most literal and most common "
               "interpretation, as a standard textbook exercise would.",
    "expert": "You are an expert Python programmer solving short programming exercises. " + BASE,
    "minimal": "Write the requested Python function. Reply with one Python code block only.",
    "full": "You are an expert Python programmer solving short programming exercises. " + BASE +
            " Handle edge cases such as empty inputs, zero, negative numbers and duplicates. "
            "Return exactly the type the task implies. When the description is ambiguous, choose its most "
            "literal and most common interpretation.",
}
# E170: the "ponytail" coding skill (github.com/DietrichGebert/ponytail, MIT), its rules that apply to writing
# one function, followed by the base output rules.
SYSTEM_PROMPTS["ponytail"] = (
    "You are a lazy senior developer. The best code is the code never written. You solve the whole problem with "
    "the least new code. Take the first option that fully works: the standard library; then one line a reader gets "
    "at a glance; otherwise the minimum code that works. No abstraction, wrapper, type conversion, option or "
    "\"for later\" code nobody asked for. Keep values in the form the platform already gives you. A one-liner that "
    "needs decoding is not short. Be lazy about the solution, never about the task: finish every part it needs. "
    "Between options of equal size, take the one that is correct on edge cases. " + BASE)
# E179: precision guide: general in-context examples of how common qualifier phrases in a task description map to
# code (generic phrase patterns, not taken from any task's answer), added to the base rules; descriptions unchanged.
# E180: router: tasks whose description has qualifier phrases (outputs-47/precise_router.py) get the base rules plus
# only the matched rules, quoting the phrase; other tasks keep the base prompt.
SYSTEM_PROMPTS["routed"] = BASE
SYSTEM_PROMPTS["routed2"] = BASE  # E183
SYSTEM_PROMPTS["precise"] = (BASE + " Read every qualifier in the description and implement it exactly. Examples:\n"
    "- 'one-based position k' -> index k - 1; 'zero-based index i' -> index i.\n"
    "- 'in the inclusive interval [a, b]' -> range(a, b + 1); 'smaller than n' -> range(n), excluding n.\n"
    "- 'distinct elements, preserving first-occurrence order' -> list(dict.fromkeys(items)), not set().\n"
    "- 'preserving order and duplicates' -> keep repeated items in their original order.\n"
    "- 'the first longest sublist' -> max(lists, key=len), which keeps the first one on ties.\n"
    "- 'strictly positive' -> x > 0; 'nonnegative' -> x >= 0.\n"
    "- 'rounded to two decimal places' -> round(value, 2).\n"
    "- \"return 'Yes' if ..., otherwise 'No'\" -> return exactly those strings.\n"
    "- 'or None if absent' -> return None when there is no match.\n"
    "- 'check whether ...' with no stated return value -> return True or False.\n"
    "- 'as a tuple' / 'as a list' / 'as a string' -> return exactly that type.")
# E171: Karpathy-style coding guidelines (github.com/forrestchang/andrej-karpathy-skills), the parts that apply to
# writing one function; assumptions go in code comments so the reply stays one code block.
SYSTEM_PROMPTS["karpathy"] = (
    "Think before coding. Don't assume silently: if the task allows several interpretations, choose the one a "
    "standard exercise most likely means and state it, with your other assumptions (input types, bounds, return "
    "type), in one or two # comment lines at the top of the function body. Simplicity first: minimum code that "
    "solves the problem, nothing speculative, no abstractions, no error handling for impossible scenarios. "
    "Would a senior engineer say this is overcomplicated? If yes, simplify. Return only concise Python source in "
    "one code block. Define the requested function with its exact name. Include any required standard-library "
    "imports. Follow all rules and edge cases. Do not include a docstring or explanation outside the code.")
# E172: test-driven development (github.com/obra/superpowers, skills/test-driven-development): the tests are written
# as asserts after the function; a candidate whose own assert fails produces no output and drops out of the vote.
SYSTEM_PROMPTS["tdd"] = (
    "Use test-driven development. First decide two or three test calls with the exact results the task requires, "
    "then write the minimal function that passes them. Return only Python source in one code block: the function, "
    "then the tests as assert lines after it. Define the requested function with its exact name. Include any "
    "required standard-library imports. Follow all rules and edge cases. Do not include a docstring or explanation.")
SYSTEM_PROMPTS["scot"] = (
    "First write a short structured plan: the input, the output, then numbered steps that use only sequence, "
    "branch (if/else) and loop (for/while) structures. Then write the Python function in one ```python code block. "
    "Define the requested function with its exact name. Include any required standard-library imports. "
    "Follow all rules and edge cases. Do not include a docstring, test or explanation after the code.")
# E75: hand-written SCoT plans for the three V21 few-shot examples (they describe the unchanged reference code).
SCOT_PLANS = {
    "MBPP/623": "Input: nums, a list of numbers; n, an integer\nOutput: a list with each number raised to the power n\n"
                "1: result = empty list\n2: for each x in nums:\n3:     append x ** n to result\n4: return result",
    "MBPP/728": "Input: lst1 and lst2, two lists of numbers with the same length\n"
                "Output: a list whose i-th item is lst1[i] + lst2[i]\n"
                "1: result = empty list\n2: for each index i of lst1:\n3:     append lst1[i] + lst2[i] to result\n"
                "4: return result",
    "MBPP/757": "Input: test_list, a list of strings\n"
                "Output: an integer, the number of pairs (i, j) with i <= j where test_list[j] is test_list[i] reversed\n"
                "1: count = 0\n2: for each index i:\n3:     for each index j from i to the end:\n"
                "4:         if test_list[j] equals the reverse of test_list[i]:\n5:             count += 1\n"
                "6: return count",
}
_TAIL = (" Then write the Python function in one ```python code block. Define the requested function with its exact "
         "name. Include any required standard-library imports. Follow all rules and edge cases. "
         "Do not include a docstring, test or explanation after the code.")
# E173 step-back prompting (Zheng et al., ICLR 2024): first name the standard exercise behind the task in its usual
# textbook wording (input, output, edge conventions), then write the code for it.
SYSTEM_PROMPTS["stepback"] = ("First take a step back: in one or two lines starting with Standard exercise:, state the "
                              "standard programming exercise this task is, in its usual textbook wording, with its "
                              "input and the exact output it returns." + _TAIL)
# E174 analogical prompting (Yasunaga et al., ICLR 2024): first recall one or two similar exercises with a one-line
# solution idea and one example call, then solve the task.
SYSTEM_PROMPTS["analog"] = ("First recall one or two similar programming exercises you know, each as one line starting "
                            "with Similar:, giving the exercise, its solution idea and one example call with its "
                            "result." + _TAIL)
# E187 fact recall (aimed at the math/knowledge errors of E184/E186): first state the exact definition, formula or
# first few values of every named quantity, sequence or rule the task uses, then write code that reproduces them.
SYSTEM_PROMPTS["recall"] = ("First recall the facts the task depends on: in one to three lines starting with Facts:, "
                            "state the exact definition or formula of every named number, sequence, shape or rule in "
                            "the task, with its first few values or a worked example." + _TAIL)
# E188 requirement listing (aimed at the spec slips of E184/E186): first list every requirement the task's wording
# states (output type and format, order, ties, edge cases), one per line starting with Must:, then write the code.
SYSTEM_PROMPTS["musts"] = ("First list the requirements stated in the task's wording, one per line starting with "
                           "Must:, covering the output type and format, ordering, ties and edge cases it mentions."
                           + _TAIL)
SHOT_REASONS_E187 = {
    "recall": {
        "MBPP/623": "Facts: x raised to the power n is x ** n, e.g. 2 ** 3 = 8 and 3 ** 2 = 9.",
        "MBPP/728": "Facts: an element-wise sum adds the items at the same index, e.g. [1, 2] and [5, 6] give [6, 8].",
        "MBPP/757": "Facts: the reverse of a string s is s[::-1], e.g. 'abc' reversed is 'cba'.",
    },
    "musts": {
        "MBPP/623": "Must: raise every number in the list to the power n.\nMust: keep the list order.",
        "MBPP/728": "Must: add the items at the same position of the two lists.\nMust: return one sum per position.",
        "MBPP/757": "Must: compare each string with the strings after it.\n"
                    "Must: count a pair when one string is the reverse of the other.",
    },
}
SHOT_REASONS_E173 = {
    "stepback": {
        "MBPP/623": "Standard exercise: given a list of numbers and n, return a new list with each number raised to "
                    "the power n, e.g. nth_nums([1, 2, 3], 2) -> [1, 4, 9].",
        "MBPP/728": "Standard exercise: element-wise sum of two lists of equal length, returned as a list, "
                    "e.g. sum_list([1, 2], [5, 6]) -> [6, 8].",
        "MBPP/757": "Standard exercise: count the pairs of strings in a list where one string is the reverse of the "
                    "other, returned as an integer count.",
    },
    "analog": {
        "MBPP/623": "Similar: square every number in a list: [x ** 2 for x in nums]; square_nums([1, 2]) -> [1, 4].\n"
                    "Similar: cube every number with map: list(map(lambda x: x ** 3, nums)); cube_nums([2]) -> [8].",
        "MBPP/728": "Similar: multiply two lists element-wise: [a * b for a, b in zip(l1, l2)]; "
                    "mul_list([1, 2], [3, 4]) -> [3, 8].",
        "MBPP/757": "Similar: check if a string is a palindrome: s == s[::-1]; is_palindrome('aba') -> True.\n"
                    "Similar: count pairs (i, j) in a list that satisfy a condition with two nested loops over i <= j; "
                    "count_equal_pairs(['a', 'a']) -> 3.",
    },
}
# E76 self-planning (Jiang et al., TOSEM 2024): a few short numbered steps in plain language, then the code.
SYSTEM_PROMPTS["plan"] = "First write a short plan: a few numbered steps in plain language." + _TAIL
SHOT_REASONS = {"scot": SCOT_PLANS, "plan": {
    "MBPP/623": "1. Raise every number in the list to the power n.\n2. Return the new list.",
    "MBPP/728": "1. Add the items at the same position of the two lists.\n2. Return the list of sums.",
    "MBPP/757": "1. For every string, look at it and every later string (including itself).\n"
                "2. Count the pairs where the later string is the first string reversed.\n3. Return the count.",
}}
# E77 chain of grounded objectives (Yeo et al., ECOOP 2025): the goals the function must satisfy, not the steps.
SYSTEM_PROMPTS["cgo"] = ("First list the objectives the function must satisfy: what it returns, its type and format, "
                         "and how it handles special cases." + _TAIL)
SHOT_REASONS["cgo"] = {
    "MBPP/623": "Objectives:\n- Return a new list of the same length as nums.\n- Item i is nums[i] ** n.",
    "MBPP/728": "Objectives:\n- Return a list (not a tuple) of the same length as the inputs.\n"
                "- Item i is lst1[i] + lst2[i].",
    "MBPP/757": "Objectives:\n- Return an integer count.\n- Count pairs (i, j) with i <= j where test_list[j] equals "
                "test_list[i] reversed.\n- A string that is a palindrome counts as a pair with itself.",
}
# E78 test-driven prompting (cf. ClarifyGPT; IEEE Access 2026): write example calls with the results the description
# implies, then code that satisfies them. The examples' calls come from their own training asserts.
SYSTEM_PROMPTS["tdp"] = ("First write two or three example calls of the function with the exact results the description "
                         "implies, as plain lines starting with Example: (no code block)." + _TAIL)
SHOT_REASONS["tdp"] = {
    "MBPP/623": "Example: nth_nums([1, 2, 3], 2) == [1, 4, 9]\nExample: nth_nums([10, 20], 3) == [1000, 8000]",
    "MBPP/728": "Example: sum_list([10, 20, 30], [15, 25, 35]) == [25, 45, 65]\n"
                "Example: sum_list([1, 2], [5, 6]) == [6, 8]",
    "MBPP/757": "Example: count_reverse_pairs([\"best\", \"tseb\", \"for\"]) == 1\n"
                "Example: count_reverse_pairs([\"geeks\", \"skeeg\", \"best\", \"tseb\"]) == 2",
}
# E81 test-driven with an edge case: as tdp, but one example must be an edge case (empty input, zero, negative,
# single item, or the special case the description implies).
SYSTEM_PROMPTS["tdpe"] = ("First write two or three example calls of the function with the exact results the description "
                          "implies, as plain lines starting with Example: (no code block). At least one example must be "
                          "an edge case, such as an empty input, zero, a negative number, a single item or a special "
                          "case the description implies." + _TAIL)
SHOT_REASONS["tdpe"] = {
    "MBPP/623": "Example: nth_nums([1, 2, 3], 2) == [1, 4, 9]\nExample: nth_nums([10, 20], 3) == [1000, 8000]\n"
                "Example: nth_nums([-2, 0], 3) == [-8, 0]",
    "MBPP/728": "Example: sum_list([10, 20, 30], [15, 25, 35]) == [25, 45, 65]\n"
                "Example: sum_list([1, 2], [5, 6]) == [6, 8]\nExample: sum_list([], []) == []",
    "MBPP/757": "Example: count_reverse_pairs([\"best\", \"tseb\", \"for\"]) == 1\n"
                "Example: count_reverse_pairs([\"geeks\", \"skeeg\", \"best\", \"tseb\"]) == 2\n"
                "Example: count_reverse_pairs([\"aba\", \"xy\"]) == 1",
}
# E83 test-driven on the real calls: the user turn lists the task's own calls (inputs only, no expected results);
# the model writes the result it expects for each call, then the code. The few-shot answers give the true results
# of their own calls (reference solutions from train.jsonl).
SYSTEM_PROMPTS["tdpr"] = ("The user lists the calls the function will receive. First, for each listed call, write one "
                          "plain line Example: <call> == <the exact result the description implies> (no code block)."
                          + _TAIL)


def _calls(row):
    """The task's calls as source text, e.g. ["f([1, 2], 3)"], from its assert lines (None if unreadable)."""
    import ast as _ast
    out = []
    for test in row["test_list"]:
        call = next((n for n in _ast.walk(_ast.parse(test)) if isinstance(n, _ast.Call)
                     and isinstance(n.func, _ast.Name) and n.func.id == row["entry_point"]), None)
        if call is None:
            return None
        out.append(_ast.unparse(call))
    return out


def _with_calls(row):
    calls = _calls(row)
    if not calls:
        return row["prompt"]
    return row["prompt"].rstrip("\n") + "\n\nThe function will be called like this:\n" + "\n".join(calls) + "\n"


def _shot_results(row):
    env = {}
    exec(row["code"], env)
    return "\n".join(f"Example: {c} == {eval(c, env)!r}" for c in _calls(row))


# E88 self-explained keywords (SEK; Fan, Chen, Liu, Findings of ACL 2025, arXiv 2410.15966), one-call version:
# pick the key terms of the description and explain what each means for this function, then the code.
SYSTEM_PROMPTS["sek"] = ("First list the two or three key terms of the description, each as a plain line '- term: what it "
                         "means for this function' (no code block)." + _TAIL)
SHOT_REASONS["sek"] = {
    "MBPP/623": "- n-th power: each number multiplied by itself n times, x ** n.\n"
                "- each number in a list: apply it to every item and return a new list in the same order.",
    "MBPP/728": "- [a_1+b_1,...,a_n+b_n]: add the items at the same position.\n"
                "- two lists: both have the same length, and the result has that length too.",
    "MBPP/757": "- reverse strings: a string read backwards, e.g. \"best\" and \"tseb\".\n"
                "- pairs: count each string together with every string at the same or a later position that equals "
                "its reverse (a palindrome matches itself).",
}
# E89 rephrase and respond (RaR; Deng, Zhang, Chen, Gu, arXiv 2311.04205), one-step version: restate the task
# precisely in your own words, then the code.
SYSTEM_PROMPTS["rar"] = ("First restate the task precisely in your own words in one or two plain sentences starting with "
                         "Task: (no code block), including what is returned." + _TAIL)
SHOT_REASONS["rar"] = {
    "MBPP/623": "Task: return a new list in which every number of nums is raised to the power n, in the same order.",
    "MBPP/728": "Task: add the two lists item by item (first with first, second with second, ...) and return the list "
                "of sums.",
    "MBPP/757": "Task: return how many pairs (i, j) with i <= j have test_list[j] equal to test_list[i] reversed; a "
                "palindrome counts as a pair with itself.",
}
# E79 modularization-of-thought (Pan & Zhang, arXiv 2503.12483): a reasoning tree with high-level (H), intermediate
# (I) and detailed (D) nodes; each node is one sub-task, children refine their parent.
SYSTEM_PROMPTS["mot"] = ("First write a short reasoning tree: high-level tasks (H1, H2, ...), each split into "
                         "intermediate steps (I1.1, ...) and, where needed, detailed implementation steps (D1.1.1, ...)."
                         + _TAIL)
SHOT_REASONS["mot"] = {
    "MBPP/623": "H1 [High-Level]: Raise every number to the power n\n"
                "  I1.1 [Intermediate-Level]: Go through nums in order\n"
                "    D1.1.1 [Detailed-Level]: Map each x to x ** n and collect the results in a list\n"
                "H2 [High-Level]: Return the list",
    "MBPP/728": "H1 [High-Level]: Add the two lists item by item\n"
                "  I1.1 [Intermediate-Level]: Pair the items at the same index\n"
                "    D1.1.1 [Detailed-Level]: For i in range(len(lst1)), compute lst1[i] + lst2[i]\n"
                "H2 [High-Level]: Return the list of sums",
    "MBPP/757": "H1 [High-Level]: Find the reverse pairs\n"
                "  I1.1 [Intermediate-Level]: Compare every string with itself and every later string\n"
                "    D1.1.1 [Detailed-Level]: Two loops, i over all indices and j from i to the end\n"
                "  I1.2 [Intermediate-Level]: A pair matches when test_list[j] is test_list[i] reversed\n"
                "H2 [High-Level]: Count the matching pairs and return the integer",
}
if args.scot:
    args.reason = "scot"
SHOT_REASONS.update(SHOT_REASONS_E173)
SHOT_REASONS.update(SHOT_REASONS_E187)
if args.reason:
    args.system = args.reason
# E131 (FunCoder divide step, Chen et al., NeurIPS 2024, arXiv 2405.20092): the solution as small helper functions,
# each with a one-line docstring, plus the requested function. The three shots are rewritten by hand in that style
# (same behaviour as the reference solutions).
SYSTEM_PROMPTS["funcs"] = (
    "Return only concise Python source. Split the solution into small helper functions, each with a one-line "
    "docstring saying what it returns, defined above the requested function, which keeps its exact name and "
    "signature and calls them. Include any required standard-library imports. Follow all rules and edge cases. "
    "Do not include tests or explanation."
)
SHOT_CODE = {"funcs": {
    "MBPP/623": "def power(x, n):\n    %(q)sReturn x raised to the power n.%(q)s\n    return x ** n\n\n\n"
                "def nth_nums(nums, n):\n    return [power(x, n) for x in nums]",
    "MBPP/728": "def add_pair(a, b):\n    %(q)sReturn the sum of two items.%(q)s\n    return a + b\n\n\n"
                "def sum_list(lst1, lst2):\n    return [add_pair(lst1[i], lst2[i]) for i in range(len(lst1))]",
    "MBPP/757": "def is_reverse(a, b):\n    %(q)sReturn True if string b is string a reversed.%(q)s\n    return b == a[::-1]\n\n\n"
                "def count_reverse_pairs(test_list):\n    return sum(1 for i in range(len(test_list)) "
                "for j in range(i, len(test_list)) if is_reverse(test_list[i], test_list[j]))",
}}
SHOT_CODE = {k: {t: c % {"q": '"' * 3} for t, c in v.items()} for k, v in SHOT_CODE.items()}
SYSTEM_PROMPT = SYSTEM_PROMPTS[args.system]
V3_SHOTS = random.Random(SEED).sample(g["train_rows"], 3)
if args.shot_seed is not None:
    SHOTS = random.Random(args.shot_seed).sample(g["train_rows"], args.n_shots)
else:  # the V3 examples first; extra examples are drawn from the remaining tasks with seed 1
    rest = [r for r in g["train_rows"] if r not in V3_SHOTS]
    SHOTS = (V3_SHOTS + random.Random(1).sample(rest, max(0, args.n_shots - 3)))[: args.n_shots]
if args.shot_ids:
    by_id = {r["task_id"]: r for r in g["train_rows"]}
    SHOTS = [by_id[t] for t in args.shot_ids.split(",")]
if args.rewrites:  # replace only the description; keep "Implement this Python function:" and the signature
    _rw = json.loads(Path(args.rewrites).read_text())
    _sep = "\n\nImplement this Python function:"

    def _apply(r):
        if r["task_id"] not in _rw or _sep not in r["prompt"]:
            return r
        return dict(r, prompt=_rw[r["task_id"]].strip() + _sep + r["prompt"].split(_sep, 1)[1])
    if not args.orig_shots:
        SHOTS = [_apply(s) for s in SHOTS]
# Never score a task that is a few-shot example in this run or in V3 (so results stay comparable).
shot_ids = {s["task_id"] for s in SHOTS} | {s["task_id"] for s in V3_SHOTS}
print("system:", args.system, "| shots:", [s["task_id"] for s in SHOTS], flush=True)
rows = [dict(r, split="dev") for r in g["dev_rows"]] + \
       [dict(r, split="train") for r in g["train_rows"] if r["task_id"] not in shot_ids]
if args.rewrites:
    rows = [_apply(r) for r in rows]
if args.test:  # E120: test tasks first, then the 131 offline tasks (scored as before)
    rows = [dict(q, split="test") for q in g["questions"]] + rows
if args.limit:
    rows = rows[: args.limit]


_SIG = "\n\nImplement this Python function:\n"
_TQ = '"' * 3


def fmt(p):
    """E127-E129: the problem text in the chosen format (only the user turns change)."""
    if args.prompt_format == "repeat2":
        return p + "\n\n" + p
    if args.prompt_format == "repeat3":
        return p + "\n\n" + p + "\n\n" + p
    if args.prompt_format == "re2":
        return p + "\n\nRead the question again: " + p
    if args.prompt_format == "docstring" and _SIG in p:
        desc, sig = p.split(_SIG, 1)
        desc = desc.strip().replace(_TQ, "'" * 3)
        return "Complete this Python function.\n```python\n" + sig.rstrip() + "\n    " + _TQ + desc + _TQ + "\n```"
    return p


_PA = None
if args.pred_asserts:
    import ast as _ast2
    sys.path.insert(0, str(ROOT / "outputs-42"))
    from nbfuncs import g as _G42
    _PA = json.loads(Path(args.pred_asserts).read_text())


def _pa_prompt(row, shot=False):
    """E161: description + asserts (the shot's real ones, or the predicted ones for the task)."""
    if shot:
        lines = list(row["test_list"])
    else:
        ins = row.get("inputs") or _G42["assert_inputs"](row) or []
        lines = []
        for a, x in zip(ins, _PA.get(row["task_id"], [])):
            if args.pa_minlp is not None and isinstance(x, list) and x[3] <= args.pa_minlp:
                continue
            x = (x[0] if isinstance(x, list) else x or "").strip()
            try:
                _ast2.literal_eval(x)
            except Exception:
                continue
            lines.append("assert " + _G42["call_text"](row, a) + " == " + x)
    if not lines:
        return row["prompt"]
    return row["prompt"].rstrip("\n") + "\n\nYour code should pass these tests:\n" + "\n".join(lines) + "\n"


def chat(row):
    sp = SYSTEM_PROMPT
    if args.system == "routed":  # E180
        sys.path.insert(0, "/home/S115065538/nthu-nlp-hw4-codegen/outputs-47"); from precise_router import system_prompt
        sp = system_prompt(BASE, row["prompt"].split("\n\nImplement")[0]) or BASE
    if args.system == "routed2":  # E183 gentle router
        sys.path.insert(0, "/home/S115065538/nthu-nlp-hw4-codegen/outputs-47"); from precise_router import gentle_prompt
        sp = gentle_prompt(BASE, row["prompt"].split("\n\nImplement")[0]) or BASE
    m = [] if args.no_system else [{"role": "system", "content": sp}]
    for s in SHOTS:
        answer = "```python\n" + SHOT_CODE.get(args.system, {}).get(s["task_id"], s["code"].expandtabs(4).strip()) + "\n```"
        if args.system == "tdd":  # E172: the shot answers end with two of their own (training-set) asserts
            answer = answer[:-4] + "\n\n" + "\n".join(s["test_list"][:2]) + "\n```"
        if args.reason == "tdpr":
            answer = _shot_results(s) + "\n\n" + answer
        elif args.reason:
            answer = SHOT_REASONS[args.reason][s["task_id"]] + "\n\n" + answer
        prompt = _with_calls(s) if args.reason == "tdpr" else _pa_prompt(s, True) if _PA else s["prompt"]
        m += [{"role": "user", "content": fmt(prompt)}, {"role": "assistant", "content": answer, **({args.shot_think: ""} if args.shot_think else {})}]
    m += [{"role": "user", "content": fmt(_with_calls(row) if args.reason == "tdpr" else _pa_prompt(row) if _PA else row["prompt"])}]
    if args.no_system:  # put the instructions in the first user turn instead
        m[0] = dict(m[0], content=SYSTEM_PROMPT + "\n\n" + m[0]["content"])
    return m


if os.environ.get("PA_DRY"):  # E161: print the chat of the first test task and the first offline task, then stop
    for _r in (rows[0], rows[-1]):
        print(json.dumps(chat(_r)[-1]["content"])); print(json.dumps(chat(_r)[-2]["content"])[:400])
    sys.exit()


if args.strip_think:
    _clean = g["clean_code"]

    def _clean_after_think(raw, row):
        # keep only the final answer after the reasoning; an unfinished reasoning gives no answer
        # E122: --think-marker may list several markers separated by ';;' (the last one found ends the reasoning)
        hits = [(raw.rfind(m), m) for m in args.think_marker.split(";;") if m in raw]
        if not hits:
            return ""
        pos, m = max(hits)
        return _clean(raw[pos + len(m):], row)

    g["clean_code"] = _clean_after_think
    exec("pass", g)  # run_candidates looks clean_code up in g at call time


opts = dict(trust_remote_code=args.trust)
if args.cache:
    opts["cache_dir"] = args.cache
if args.generic_tokenizer:
    from transformers import PreTrainedTokenizerFast
    tok = PreTrainedTokenizerFast.from_pretrained(args.hub_id, padding_side="left", **opts)
else:
    tok = AutoTokenizer.from_pretrained(args.hub_id, padding_side="left", **opts)
import transformers
dtype_kw = "dtype" if int(transformers.__version__.split(".")[0]) >= 5 else "torch_dtype"
if args.vlm:
    from transformers import AutoModelForImageTextToText as _Auto
else:
    _Auto = AutoModelForCausalLM
model = _Auto.from_pretrained(args.hub_id, **{dtype_kw: torch.bfloat16}, **opts).to("cuda")
model.eval(); model.requires_grad_(False)
n_params = sum(p.numel() for p in model.parameters())
size_limit = 10 if args.inference_only else 2  # inference-only models: under 10B; trained: at most 2B
assert nominal_size_b(args.hub_id) <= size_limit, f"{args.hub_id} is over {size_limit}B by name"
print(f"nominal size {nominal_size_b(args.hub_id)}B, counted {n_params:,} parameters", flush=True)
if tok.pad_token_id is None:
    tok.pad_token = tok.eos_token
eos = model.generation_config.eos_token_id
eos = list(eos) if isinstance(eos, (list, tuple)) else [eos if eos is not None else tok.eos_token_id]
for t in ("<|im_end|>", "<|EOT|>", "<|endoftext|>", "<|end_of_text|>", "<|eot_id|>", "<|im_end|>"):
    tid = tok.convert_tokens_to_ids(t)
    if isinstance(tid, int) and tid != tok.unk_token_id and tid is not None:
        eos.append(tid)
eos = list(dict.fromkeys(e for e in eos if e is not None))
model.generation_config = GenerationConfig(do_sample=False, max_new_tokens=args.max_new, pad_token_id=tok.pad_token_id,
                                           eos_token_id=eos)
kw = {"enable_thinking": False} if args.think_off else ({"enable_thinking": True} if args.think_on else {})
if args.template_kw:
    kw.update(json.loads(args.template_kw))
print(f"{args.tag}: {args.hub_id} {n_params:,} params, eos {eos}", flush=True)


class TopNSigma:
    """E132: top-n-sigma (Tang et al., ACL 2025, arXiv 2411.07641). Temperature-invariant: scaling the logits scales
    the max and the std alike, so the kept set is the same at any temperature."""

    def __init__(self, n):
        self.n = n

    def __call__(self, input_ids, scores):
        x = scores.float()
        finite = torch.isfinite(x)
        cnt = finite.sum(-1, keepdim=True).clamp(min=1)
        mean = torch.where(finite, x, 0.0).sum(-1, keepdim=True) / cnt
        var = torch.where(finite, (x - mean) ** 2, 0.0).sum(-1, keepdim=True) / cnt
        thr = x.masked_fill(~finite, float("-inf")).max(-1, keepdim=True).values - self.n * var.sqrt()
        return scores.masked_fill(x < thr, float("-inf"))


class SelfContrast:
    """E136: the expert is the model on the full prompt, the amateur the same model on a lame prompt (task only).
    At steps where the expert's top probability is below tau: score = (1 + beta) log p - beta log p_lame over the
    tokens with p >= alpha * p_max (as in contrastive decoding); other steps are left unchanged."""

    def __init__(self, m, lame_ids, lame_mask, beta, alpha, tau):
        self.m, self.ids, self.mask0, self.beta, self.tau = m, lame_ids, lame_mask, beta, tau
        self.logalpha = __import__("math").log(alpha)
        self.past, self.mask = None, None

    def __call__(self, input_ids, scores):
        if self.past is None:
            self.mask = self.mask0
            pos = (self.mask.cumsum(-1) - 1).clamp(min=0)
            out = self.m(input_ids=self.ids, attention_mask=self.mask, position_ids=pos, use_cache=True, logits_to_keep=1)
        else:
            self.mask = torch.cat([self.mask, torch.ones_like(input_ids[:, -1:])], dim=1)
            pos = self.mask.sum(-1, keepdim=True) - 1
            out = self.m(input_ids=input_ids[:, -1:], attention_mask=self.mask, position_ids=pos,
                         past_key_values=self.past, use_cache=True)
        self.past = out.past_key_values
        e = scores.float().log_softmax(-1)
        a = out.logits[:, -1, : e.shape[1]].float().log_softmax(-1)
        emax = e.max(-1, keepdim=True).values
        cd = ((1 + self.beta) * e - self.beta * a).masked_fill(e < emax + self.logalpha, float("-inf"))
        uncertain = emax.exp() < self.tau
        return torch.where(uncertain, cd, e).to(scores.dtype)


class ContrastiveDecoding:
    """E126: contrastive decoding (Li et al., ACL 2023), in the O'Brien & Lewis (2023) form:
    score = (1 + beta) * log p_expert - beta * log p_amateur, only over tokens with p_expert >= alpha * max p_expert.
    The amateur keeps its own KV cache; one instance per generate call (left padding, pad tokens masked)."""

    def __init__(self, am, pad_id, beta, alpha):
        self.am, self.pad, self.beta, self.logalpha = am, pad_id, beta, __import__("math").log(alpha)
        self.past, self.mask = None, None

    def __call__(self, input_ids, scores):
        if self.past is None:
            self.mask = (input_ids != self.pad).long()
            pos = (self.mask.cumsum(-1) - 1).clamp(min=0)
            out = self.am(input_ids=input_ids, attention_mask=self.mask, position_ids=pos, use_cache=True, logits_to_keep=1)
        else:
            self.mask = torch.cat([self.mask, torch.ones_like(input_ids[:, -1:])], dim=1)
            pos = (self.mask.sum(-1, keepdim=True) - 1)
            out = self.am(input_ids=input_ids[:, -1:], attention_mask=self.mask, position_ids=pos,
                          past_key_values=self.past, use_cache=True)
        self.past = out.past_key_values
        a = out.logits[:, -1, :].float().log_softmax(-1)
        e = scores.float().log_softmax(-1)
        if a.shape[1] < e.shape[1]:  # expert vocab padded past the tokenizer; those tokens are never plausible
            a = torch.cat([a, a.new_full((a.shape[0], e.shape[1] - a.shape[1]), 0.0)], dim=1)
        cd = (1 + self.beta) * e - self.beta * a[:, : e.shape[1]]
        cd = cd.masked_fill(e < e.max(-1, keepdim=True).values + self.logalpha, float("-inf"))
        return cd.to(scores.dtype)


amateur = None
if args.cd_amateur:
    amateur = AutoModelForCausalLM.from_pretrained(args.cd_amateur, **{dtype_kw: torch.bfloat16}).to("cuda").eval()
    assert nominal_size_b(args.cd_amateur) <= 10


@torch.inference_mode()
def gen(batch, n=0):
    prompts = [tok.apply_chat_template(chat(r), tokenize=False, add_generation_prompt=True, **kw) + args.prefill for r in batch]
    enc = tok(prompts, padding=True, add_special_tokens=False, return_tensors="pt").to("cuda")
    extra = dict(do_sample=True, num_return_sequences=n, temperature=args.temperature, top_p=args.top_p, top_k=0) if n else {}
    if n and args.min_p:
        extra["min_p"] = args.min_p
    if n and args.top_nsigma:
        from transformers import LogitsProcessorList
        extra.setdefault("logits_processor", LogitsProcessorList()).append(TopNSigma(args.top_nsigma))
    if args.uscd:
        from transformers import LogitsProcessorList
        lame = [tok.apply_chat_template([{"role": "user", "content": fmt(r["prompt"])}], tokenize=False,
                                        add_generation_prompt=True, **kw) for r in batch]
        le = tok(lame, padding=True, add_special_tokens=False, return_tensors="pt").to("cuda")
        rep = max(n, 1) if n else (args.beams or 1)
        extra.setdefault("logits_processor", LogitsProcessorList()).append(SelfContrast(
            model, le.input_ids.repeat_interleave(rep, 0), le.attention_mask.repeat_interleave(rep, 0),
            args.cd_beta, args.cd_alpha, args.uscd_tau))
    if args.cd_amateur:
        from transformers import LogitsProcessorList
        extra["logits_processor"] = LogitsProcessorList([ContrastiveDecoding(amateur, tok.pad_token_id, args.cd_beta, args.cd_alpha)])
    if not n and args.beams:
        extra = dict(num_beams=args.beams, num_return_sequences=args.beams, early_stopping=True)
    out = model.generate(input_ids=enc.input_ids, attention_mask=enc.attention_mask, **extra)
    texts = tok.batch_decode(out[:, enc.input_ids.shape[1]:], skip_special_tokens=not args.keep_special)
    k = n or (args.beams or 1)
    return [texts[i * k:(i + 1) * k] for i in range(len(batch))]


torch.manual_seed(SEED if args.sample_seed is None else args.sample_seed)
t0 = time.time()
raw = {}
with open(OUT / f"raw-21_{args.tag}.jsonl", "w") as log:
    for i in range(0, len(rows), args.batch):
        b = rows[i:i + args.batch]
        gr = gen(b); sa = gen(b, 8)
        for r, x, y in zip(b, gr, sa):
            raw[r["task_id"]] = x[:1] + y
            rec = {"task_id": r["task_id"], "greedy": x[:1], "samples": y}
            if args.beams:
                rec["beams"] = x
            log.write(json.dumps(rec) + "\n")
gen_min = (time.time() - t0) / 60
del model; gc.collect(); torch.cuda.empty_cache()

score = {s: {"greedy": 0, "vote": 0, "coverage": 0, "pass_at_1": 0.0, "n": 0} for s in ("dev", "train", "all")}
per_task = {}
for r in [r for r in rows if r["split"] != "test"]:
    inputs = g["assert_inputs"](r)
    codes, outs = g["run_candidates"](dict(r, inputs=inputs or []), raw[r["task_id"]]) if inputs else \
        ([g["clean_code"](a, r) for a in raw[r["task_id"]]], [[]] * 9)
    passed = [g["passes_dev"](r, c) for c in codes]
    w = g["vote"](outs)[0] if inputs else 0
    per_task[r["task_id"]] = {"split": r["split"], "passed": passed, "winner": w}
    for s in (r["split"], "all"):
        sc = score[s]; sc["n"] += 1
        sc["greedy"] += passed[0]; sc["vote"] += passed[w]; sc["coverage"] += any(passed)
        sc["pass_at_1"] += sum(passed) / len(passed)
for sc in score.values():
    sc["pass_at_1"] = round(sc["pass_at_1"] / max(sc["n"], 1), 4)
result = {"tag": args.tag, "hub_id": args.hub_id, "params": n_params, "generation_min": round(gen_min, 1),
          "score": score, "per_task": per_task}
(OUT / f"results-21_{args.tag}.json").write_text(json.dumps(result, indent=1))
a = score["all"]
print(f"{args.tag}: greedy {a['greedy']}/{a['n']} vote {a['vote']}/{a['n']} coverage {a['coverage']}/{a['n']} "
      f"pass@1 {a['pass_at_1']:.1%} | dev vote {score['dev']['vote']}/31 | {gen_min:.1f} min", flush=True)
