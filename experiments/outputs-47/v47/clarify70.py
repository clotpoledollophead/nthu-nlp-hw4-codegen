"""V70 / V71: more wording fixes on top of clarify69, for descriptions that nearly every sample misread. Each rule rewords a
phrase of the description in plain words (or adds the definition of a named term); none contains an expected answer. In the
test set each rule matches exactly one task. Used through common47 with HW4_CLARIFY=70 or 71.
  V70  "collect each tuple position across a tuple matrix in row-major order" (652): the positions are those inside the tuples
       "additions of A to itself" (218): how additions are counted
  V71  "by swapping one character from each string" (838): what one swap does
       "removed from either end and appended to form" (899): the procedure, step by step
       "lucky sieve numbers" (907): the definition of the sieve
  V72  three wordings were still misread (218: terms counted instead of additions; 838: only one string seen as changing; 907:
       always deleting by the first number), so they say more exactly what happens: where the count starts, an example of one
       swap, and the sieve position by position
  V74  838 and 907 were still misread, so they use the terms these problems are usually stated in: swapping any two characters
       that belong to different strings, and the usual name of the sieve"""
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


_V70_2 = [  # V72's wording of 218; 652 as in V70
    _V70[0],
    (_V70[1][0], lambda m: f"additions of {m[1] + ' ' if m[1] else ''}{m[2]} to itself (start with {m[2]} alone, which is 0 "
                           f"additions; {m[2]}+{m[2]} is 1 addition, {m[2]}+{m[2]}+{m[2]} is 2 additions)"),
]
_V72 = [
    (_V71[0][0], ", where each swap exchanges one character of the first string with one character of the second string (at any "
                 "two positions, so both strings change; for example, one swap turns '00' and '11' into '10' and '10')"),
    _V71[1],
    (_V71[2][0], "lucky sieve numbers (start with the odd numbers 1, 3, 5, 7, ...; then go through the list position by "
                 "position, beginning at the 2nd position: take the number v at the current position, delete every v-th number "
                 "still in the list, and move on to the next position; so first every 3rd number is deleted, then every 7th, "
                 "and so on)"),
]


def _names(rest):
    """The parameter names of the function's signature."""
    m = re.search(r"def \w+\(([^)]*)\)", rest)
    return [x.split(":")[0].split("=")[0].strip() for x in m[1].split(",")] if m else []


def _V74(names):
    a, b = (names + ["a", "b"])[:2]
    return [
        (_V71[0][0], f", where you can swap any two characters that belong to different strings, which means swapping {a}[i] and "
                     f"{b}[j] for any i and j"),
        _V71[1],
        (_V71[2][0], "lucky numbers (Ulam's sieve, OEIS A000959: start with the odd numbers 1, 3, 5, 7, ...; then go through the "
                     "list position by position, beginning at the 2nd position: take the number v at the current position, delete "
                     "every v-th number still in the list, and move on to the next position)"),
    ]


def clarify(prompt, level=71):
    desc, sep, rest = clarify69(prompt).partition("\n\nImplement")
    if level >= 74:
        for rx, to in _V70_2 + _V74(_names(rest)):
            desc = re.sub(rx, to, desc)
        return desc + sep + rest
    for rx, to in (_V70_2 + _V72) if level >= 72 else _V70 + (_V71 if level >= 71 else []):
        desc = re.sub(rx, to, desc)
    return desc + sep + rest


if __name__ == "__main__":
    import json, sys
    for f in sys.argv[1:]:
        for r in map(json.loads, open(f)):
            p = r.get("prompt", ""); a = clarify69(p)
            for v in (70, 71, 72, 74):
                b = clarify(p, v)
                if b != a:
                    print(f"V{v}", r["task_id"], "|", b.split("\n\nImplement")[0]); a = b
