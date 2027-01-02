"""E180: rule-based qualifier detector for the precision router.
detect(description) -> list of (quoted phrase found in the description, rule). Tasks with no match keep the normal prompt;
tasks with matches get the base rules plus only the matched rules, each quoting the phrase it was triggered by."""
# Generative AI usage: written with help from Claude (Anthropic).
import re

RULES = [
    (r"\bone-based\b|\b1-based\b", "count positions from 1: position k is index k - 1."),
    (r"\bzero-based\b|\b0-based\b", "count positions from 0: position i is index i."),
    (r"\binclusive\b", "include both end points, e.g. range(a, b + 1)."),
    (r"\bexclusive\b", "exclude the end point(s)."),
    (r"\b(smaller|less) than\b", "strictly smaller: exclude the bound itself."),
    (r"\b(at most|no more than|up to)\b", "the bound itself is allowed (<=)."),
    (r"\bat least\b", "the bound itself is allowed (>=)."),
    (r"\bstrictly (positive|negative|greater|less|increasing|decreasing)\b", "strict comparison: no equality."),
    (r"\bnon-?negative\b", "zero counts: x >= 0."),
    (r"first[- ]occurrence order|order of first (appearance|occurrence)", "keep distinct items in the order they first appear, e.g. list(dict.fromkeys(items)), not set()."),
    (r"\b(in (input|occurrence|original|the same) order|preserving (the )?order)\b", "keep the items in their original order; do not sort."),
    (r"\b(and|with|keeping) duplicates\b|\bpreserving duplicates\b", "keep repeated items; do not deduplicate."),
    (r"\b(distinct|unique)\b", "each value counts once."),
    (r"\b(the )?first (longest|shortest|largest|smallest|maximum|minimum|occurrence|match|pair)\b", "on ties return the first one in input order (max/min with key keep the first)."),
    (r"\b(the )?last (occurrence|match|index|position)\b", "on ties return the last one."),
    (r"\bin (ascending|increasing) order\b|\bsorted ascending\b", "sort ascending."),
    (r"\bin (descending|decreasing) order\b|\bsorted descending\b", "sort descending."),
    (r"\bcase-?insensitive\b|\bignoring case\b", "compare without case: lower() both sides."),
    (r"\bcase-?sensitive\b", "upper and lower case differ."),
    (r"\brounded to (\w+) decimal", "use round(value, n) with that many decimals."),
    (r"\brounded (up|down)\b|\bceiling\b|\bfloor\b", "round in that direction (math.ceil / math.floor)."),
    (r"\bor None\b|\bNone if\b|\breturn None\b", "return None in that case, not an empty value or a message."),
    (r"\breturn '[^']+'.*?'[^']+'|'[^']+' (if|or|otherwise)", "return exactly the quoted strings, character for character."),
    (r"\b(as|returning) a (decimal )?string\b|\bstring representation\b", "return a str, e.g. str(value)."),
    (r"\b(as|returning) a tuple\b", "return a tuple."),
    (r"\b(as|returning) a list\b", "return a list."),
    (r"\b(as|returning) a (dict|dictionary)\b", "return a dict."),
    (r"\bcheck (whether|if)\b", "return True or False unless another return value is stated."),
    (r"\bregex\b|\bregular expression\b", "use the re module as described."),
    (r"\bwhole[- ]word\b", "match whole words only, e.g. with \\b in a regex."),
]
_C = [(re.compile(p, re.I), r) for p, r in RULES]


def detect(description):
    hits, seen = [], set()
    for rx, rule in _C:
        m = rx.search(description)
        if m and rule not in seen:
            seen.add(rule); hits.append((m.group(0), rule))
    return hits


def system_prompt(base, description):
    """None when no qualifier is found (the task keeps the normal prompt)."""
    hits = detect(description)
    if not hits:
        return None
    lines = "\n".join(f'- The description says "{p}": {r}' for p, r in hits)
    return base + " Read every qualifier in the description and implement it exactly. Qualifiers found in this task:\n" + lines


# E183 gentle variant: only order / tie / bound / sign / rounding / None / quoted-string qualifiers, and the prompt only
# points at the phrases (no prescribed code). Dropped: check whether -> bool, distinct, regex, return-type rules.
GENTLE = re.compile("|".join([
    r"\bone-based\b|\b1-based\b|\bzero-based\b|\b0-based\b", r"\binclusive\b|\bexclusive\b",
    r"\b(smaller|less|greater|larger) than\b|\b(at most|at least|no more than|up to)\b",
    r"\bstrictly \w+\b|\bnon-?negative\b|\bpositive\b",
    r"first[- ]occurrence order|order of first (appearance|occurrence)|first-seen( key)? order",
    r"\b(in (input|occurrence|original|the same|row-major) order|preserving (the )?order)\b",
    r"\b(and|with|keeping|retaining|preserving) duplicates\b",
    r"\b(the )?(first|last) (longest|shortest|largest|smallest|maximum|minimum|occurrence|match|pair|index|position)\b",
    r"\bon ties\b|\bbreaking ties\b|\bties\b", r"\b(ascending|descending|increasing|decreasing) (order|frequency|value|count)\b",
    r"\bstabl[ey]\b", r"\brounded (to \w+ decimal places|up|down)\b",
    r"\bor None\b|\bNone if\b|\bNone unless\b", r"'[^']+'",
]), re.I)


def gentle_prompt(base, description):
    found = list(dict.fromkeys(m.group(0) for m in GENTLE.finditer(description)))
    if not found:
        return None
    return base + " Pay close attention to these details of the description: " + "; ".join(f'"{p}"' for p in found) + "."
