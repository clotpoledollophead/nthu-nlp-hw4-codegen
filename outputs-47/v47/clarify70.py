"""V70 / V71: more wording fixes on top of clarify69, for descriptions that nearly every sample misread. Each rule rewords a
phrase of the description in plain words (or adds the definition of a named term); none contains an expected answer. In the
test set each rule matches exactly one task. Used through common47 with HW4_CLARIFY=70 or 71.
  V70  "collect each tuple position across a tuple matrix in row-major order" (652): the positions are those inside the tuples
       "additions of A to itself" (218): how additions are counted
  V71  "by swapping one character from each string" (838): what one swap does
       "removed from either end and appended to form" (899): the procedure, step by step
       "lucky sieve numbers" (907): the definition of the sieve"""
# Generative AI usage: written with help from Claude (Anthropic).
import re
from clarify69 import clarify as clarify69

_V70 = [
    (r"\bcollect each tuple position across (an? [\w -]*?matrix) in row-major order\b",
     r"take all the tuples of \1 in row-major order and collect, for each position inside the tuples, the values at that "
     r"position into one column tuple"),
    (r"\badditions of (?:(positive|nonnegative) )?(\w+) to itself\b",
     lambda m: f"additions of {m[1] + ' ' if m[1] else ''}{m[2]} to itself ({m[2]}+{m[2]} is one addition, "
               f"{m[2]}+{m[2]}+{m[2]} is two)"),
]
_V71 = [
    (r"\s+by swapping one character from each string\b",
     ", where each swap exchanges one character of the first string with one character of the second string (at any "
     "positions)"),
    (r"\ball (\w+) entries can be removed from either end and appended to form an? (\w+) sequence\b",
     r"a \2 sequence can be formed by repeatedly removing either the first or the last remaining entry and appending it to "
     r"a new list until all \1 entries are used"),
    (r"\blucky sieve numbers\b",
     "lucky sieve numbers (start with the odd numbers 1, 3, 5, 7, ...; the next number after 1 is 3, so delete every 3rd "
     "number still in the list; the next number left is 7, so delete every 7th number still in the list; and so on)"),
]


def clarify(prompt, level=71):
    desc, sep, rest = clarify69(prompt).partition("\n\nImplement")
    for rx, to in _V70 + (_V71 if level >= 71 else []):
        desc = re.sub(rx, to, desc)
    return desc + sep + rest


if __name__ == "__main__":
    import json, sys
    for f in sys.argv[1:]:
        for r in map(json.loads, open(f)):
            p = r.get("prompt", ""); a, b, c = clarify69(p), clarify(p, 70), clarify(p, 71)
            if c != a:
                print("V70" if b != a else "V71", r["task_id"], "|", c.split("\n\nImplement")[0])
