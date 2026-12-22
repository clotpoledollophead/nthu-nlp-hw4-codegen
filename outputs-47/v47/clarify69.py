"""V69: two general wording fixes applied to a task's prompt before the models see it. Both only act on the description and
the signature, never on expected answers. Used through common47 with HW4_CLARIFY=1.
  argument names: "... from arguments (a,b)" names the call arguments in order; when the signature uses other names, the
    models follow the signature's names and swap the roles. The signature takes the description's names (calls are
    positional, so nothing else changes).
  "return whitespace-separated words": as the object of "return" the phrase can be misread as the format of the result;
    it becomes "return words (split at whitespace)", its meaning wherever else the descriptions use it."""
# Generative AI usage: written with help from Claude (Anthropic).
import re

_ARGS = re.compile(r"\bfrom arguments \((\w+(?:\s*,\s*\w+)*)\)")
_SIG = re.compile(r"(def \w+\()(\w+(?:\s*,\s*\w+)*)(\))")
_WORDS = re.compile(r"\breturn whitespace-separated (\w+s)\b", re.I)
_split = lambda s: [x.strip() for x in s.split(",")]


def clarify(prompt):
    desc, sep, rest = prompt.partition("\n\nImplement")
    m, sig = _ARGS.search(desc), _SIG.search(rest)
    if m and sig:
        want, have = _split(m.group(1)), _split(sig.group(2))
        if len(want) == len(have) and want != have and len(set(want)) == len(want):
            rest = rest[:sig.start()] + sig.group(1) + ", ".join(want) + sig.group(3) + rest[sig.end():]
    return _WORDS.sub(r"return \1 (split at whitespace)", desc) + sep + rest


if __name__ == "__main__":
    import json, sys
    for f in sys.argv[1:]:
        for r in map(json.loads, open(f)):
            p = r.get("prompt", "")
            if clarify(p) != p:
                print(r["task_id"], "|", clarify(p).replace("\n", " "))
