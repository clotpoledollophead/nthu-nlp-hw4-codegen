"""E252: how many descriptions does each candidate rule touch? (Only a check that a rule is general: it should touch at least three descriptions. The patterns are used nowhere else.) Written with Claude."""
import sys; sys.argv = sys.argv[:1]; sys.path[:0] = ["../e251", "../e216", "../e213"]
from prep251 import *
import schemes213 as V
C = {
 "separated items": r"\b\w+-separated\b|\bseparated (?:by|with)\b|\bsplit\b",
 "position by position": r"\b(?:element-?\s?wise|corresponding|same (?:index|position)|similar indices|each (?:tuple )?position|position-?wise|respective|index-?wise|pairwise|interleav|zip)\b",
 "number of operations": r"\b(?:additions?|swaps?|operations?|rotations?|jumps?|steps?|moves?|flips?|replacements|insertions?|deletions?|removals?|times)\b",
 "free choice": r"\b(?:one (?:\w+ )?(?:from|of) (?:each|the other|another)|either|any (?:two|one|of)|a subset of another|swapping)\b",
 "process until nothing left": r"\b(?:until|repeatedly|either end|successively|one by one|recursively)\b",
 "named numbers": r"\b(?:[A-Za-z'-]+ (?:numbers?|primes?|sequence|series|triangle|polynomial|coefficients?))\b(?<!of numbers)(?<!the number)(?<!given number)",
 "string representation": r"\bstring representation\b|\bas a string\b|\bto (?:a )?string\b",
 "adjacent items": r"\b(?:adjacent|consecutive|successive|neighbou?ring)\b",
 "literal format": r"[\[{(]\s*[\[{(]?\s*\w+\s*[,:]\s*[^)\]}]*[\])}]",
 "dots": r"\.\.\.",
 "pair of values": r"\breturn (?:the |a )?[\w-]*\s*pair\b|\bfind (?:the |a )?[\w-]*\s*pair\b",
 "duplicates kept": r"\b(?:duplicates?|repeated|repetitions?|repeating)\b",
 "count for each": r"\bcount\b.*\b(?:each|every|per|for all|dictionary)\b|\bfrequenc",
 "add X to Y": r"\b(?:add|append|insert|join|concatenat\w*|merge|extend|combine)\b",
 "special argument": r"\b(?:standalone|single|empty|none|only one|itself|if (?:the|there|no|n|it|any|not))\b",
 "text and span": r"\b(?:search|find|locate|match|occurrence)\w*\b.*\b(?:location|position|index|indices|span|start)\w*\b",
 "yes/no": r"\b(?:check|whether|verify|validate|determine|test if|return true|true if|matches a string)\b",
 "plural tuples": r"\([\w.]+(?:\s*,\s*[\w.]+)+\)\s+(?:\w+\s+)?(?:tuples|pairs|triples)\b",
 "nothing unasked": r"",
 "individually": r"\b(?:individual(?:ly)?|each|every|respectively|using (?:the )?(?:map|lambda|filter))\b",
 "A or B": r"\b(?:is|are|be)\s+(?:an?\s+)?(\w+)\s+or\s+(?!not\b)(?:an?\s+)?(\w+)\b",
 "first n": r"\bfirst n\b|\bfirst k\b",
 "letters are arguments": r"\b(?:k|n|x|m|K|N)\b",
 "camel case": r"\bcamel",
 "whole/partial match": r"\bmatch\w*\b.*\b(?:pattern|regex|string|followed)\b",
 "k-th / position": r"\b(?:\w'?th|nth|kth|specified (?:position|index)|given (?:position|index)|1-based|0-based|one-based|zero-based)\b",
 "inclusive ranges": r"\b(?:between|from \w+ to|within|up to|range|inclusive|less than|smaller than|at most|at least)\b",
}
S = {"train/dev": [tidy(ROW[t]["prompt"]) for t in V.VAL], "test own": [tidy(ROW[t]["prompt"]) for t in json.load(open(O / "e247/split247lm.json"))["own"]]}
own = set(json.load(open(O / "e247/split247lm.json"))["own"]); rest = [t for t in V.TEST if t not in own]; S["test rewritten"] = [tidy(ROW[t]["prompt"]) for t in rest]
print({k: len(v) for k, v in S.items()})
for n, p in C.items(): print(f"{n:28s}", " ".join(f"{k} {sum(bool(re.search(p, d, re.I if n not in ('letters are arguments',) else 0)) for d in L):4d}" for k, L in S.items()))
print("affected tasks:", {("own" if t in own else "rewritten"): sorted(int(x[5:]) for x in V.TEST if x in KNOWN and (x in own) == (t in own)) for t in (next(iter(own)), rest[0])})
