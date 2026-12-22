"""V58: more description-phrase -> output-shape checks, on top of rules45 (same contract: violations(desc, inputs, outs)
names the rules a candidate's outputs break; a breaking candidate gets weight 0 if another candidate passes).
Every rule fires on wording in the task description and checks only the form of the outputs, never a specific value.
Also normalize(desc, outs): a "dictionary's Python string representation" is a plain dict repr, so an OrderedDict /
defaultdict repr string is rewritten to the dict repr it wraps.
SIMILAR_INDICES (V58b only) is kept separate because it is narrower.
"""
# Generative AI usage: written with help from Claude (Anthropic).
import ast
import json
import re
from collections import Counter

from rules45 import _args, _seq

RULES = []


def rule(pat, flags=re.I, group="main"):
    rx = re.compile(pat, flags)
    def deco(f):
        RULES.append((f.__name__, rx, f, group)); return f
    return deco


def _hashable(x):
    try:
        hash(x); return x
    except TypeError:
        return repr(x)


@rule(r"\b(?:retain(?:ing|s)?|keep(?:ing|s)?|preserv(?:e|es|ing)|including|with)\s+(?:all\s+)?duplicates\b")
def retain_duplicates(desc, args, outs):
    """'retaining duplicates': when an input string/list has a repeated element, a returned list has a repeated item."""
    for a, o in zip(args, outs):
        if a is None or not _seq(o) or len(a) != 1:
            continue
        x = a[0]
        if not isinstance(x, (str, list, tuple)) or len(set(map(_hashable, x))) == len(x):
            continue
        items = [_hashable(v) for v in o]
        if items and len(set(items)) == len(items):
            return False
    return True


def _as_dict(o):
    if isinstance(o, dict):
        return o
    if isinstance(o, str):
        try:
            v = ast.literal_eval(o)
            return v if isinstance(v, dict) else None
        except Exception:
            return None
    return None


@rule(r"\bcount (?:the )?(?:distinct|unique|number)\b.*\bdictionar")
def count_dict_values(desc, args, outs):
    """'count distinct/unique ... dictionary' -> the dictionary's values are integer counts, not the items themselves."""
    for o in outs:
        d = _as_dict(o)
        if d is None:
            continue
        if not all(isinstance(v, int) and not isinstance(v, bool) for v in d.values()):
            return False
    return True


@rule(r"^(?!.*\b(?:by|key|length|descending|reverse|according|based|frequency|last|second)\b)"
      r".*\bsort (?:each|every|all(?: the)?) (?:sub-?lists?|inner lists?)\b")
def sort_each_default(desc, args, outs):
    """'sort each sublist' with no key / order wording -> every returned inner list is in Python's default order."""
    for o in outs:
        if not _seq(o):
            continue
        for s in o:
            if not _seq(s) or len(s) < 2:
                continue
            try:
                if list(s) != sorted(s):
                    return False
            except TypeError:
                pass
    return True


@rule(r"\bsimilar indices\b", group="b")
def similar_indices(desc, args, outs):
    """'... of similar indices in two lists of tuples' -> one tuple per index, shaped like the input tuples."""
    for a, o in zip(args, outs):
        if a is None or len(a) != 2 or not all(_seq(x) and x and all(_seq(t) for t in x) for x in a):
            continue
        if not _seq(o) or len(o) != len(a[0]) or any(not _seq(t) or len(t) != len(a[0][0]) for t in o):
            return False
    return True


_KINDS = {"list": list, "lists": list, "tuple": tuple, "tuples": tuple}


@rule(r"\badd (?:the )?given (lists?|tuples?) to (?:the )?given (lists?|tuples?)\b", group="c")
def add_x_to_y(desc, args, outs):
    """V60: 'add the given X to the given Y' (X, Y = list / tuple) -> Y's items come first, then X's."""
    m = re.search(r"\badd (?:the )?given (lists?|tuples?) to (?:the )?given (lists?|tuples?)\b", desc, re.I)
    kx, ky = _KINDS[m.group(1).lower()], _KINDS[m.group(2).lower()]
    if kx is ky:
        return True
    for a, o in zip(args, outs):
        if a is None or len(a) != 2 or not _seq(o):
            continue
        xs = [v for v in a if type(v) is kx]; ys = [v for v in a if type(v) is ky]
        if len(xs) != 1 or len(ys) != 1 or len(o) != len(xs[0]) + len(ys[0]):
            continue
        if list(o) != list(ys[0]) + list(xs[0]):
            return False
    return True


@rule(r"\bone (?:tuple|list|set) is a subset of another\b", group="c")
def subset_either_way(desc, args, outs):
    """V60: 'one tuple is a subset of another' (no direction) -> True whenever either argument's items are all in the
    other, False when neither is."""
    for a, o in zip(args, outs):
        if a is None or len(a) != 2 or not all(_seq(x) for x in a) or not isinstance(o, bool):
            continue
        try:
            s, t = set(a[0]), set(a[1])
        except TypeError:
            continue
        if o != (s <= t or t <= s):
            return False
    return True


@rule(r"\bcounting a standalone list as one\b", group="d")
def standalone_list_one(desc, args, outs):
    """V61: 'counting a standalone list as one' -> a call whose only argument is a list returns 1."""
    for a, o in zip(args, outs):
        if a is not None and len(a) == 1 and isinstance(a[0], list) and o != 1:
            return False
    return True


@rule(r"\bsearch\b.*\bstring\b.*\b(?:location|position)s?\b", group="e")
def search_text_and_span(desc, args, outs):
    """V64 (12-22): 'search a ... string ... find the location/position' -> each found match is reported as
    (matched text, start, end). Both training references of this family return that form (MBPP/607 'return the
    matching substring, a start index and an end index'; MBPP/773 occurrence and position -> (substring, start, end)),
    and E198 lost 773 by dropping the text. None stays allowed for a call without a match."""
    for o in outs:
        if o is None:
            continue
        if not (isinstance(o, list) and len(o) == 3 and isinstance(o[0], str)
                and all(type(v) is int for v in o[1:])):
            return False
    return True


_WRAP = re.compile(r"^(?:OrderedDict|defaultdict)\((?:<class '\w+'>, )?(\{.*\})\)$", re.S)
_DICT_REPR = re.compile(r"\bdict(?:ionary)?(?:'s)? (?:python )?string representation\b|\bstring representation of (?:the |a )?dict", re.I)


@rule(r"\b(?:check|whether|verify|validate|determine|test)\b", group="f")
def true_false_varies(desc, args, outs):
    """V68, from the train/dev references: 17 of 17 true/false tasks (3-6 calls each) return both True and False across
    their calls, so an answer that is the same for every call loses to one that varies."""
    return not (len(outs) >= 3 and all(isinstance(o, bool) for o in outs) and len(set(outs)) == 1)


_NAMES = r"\((\w+(?:\.\.\.)?(?:\s*,\s*\w+(?:\.\.\.)?)+)\)"


@rule(r"\b(?:return|sort|into)\b[^.()]*" + _NAMES + r"\s+(?:\w+\s+)?(?:tuples|pairs|triples)\b", group="g")
def plural_tuple_spec(desc, args, outs):
    """V69: 'return (a,b,c) ... tuples' (plural) -> a sequence of such tuples, not one flat tuple. The other test
    descriptions with this wording ('(word, count) pairs', '(subject, mark) tuples') all name several tuples, and a
    single one is written without the noun ('return (label,total) for the largest')."""
    names = re.search(_NAMES + r"\s+(?:\w+\s+)?(?:tuples|pairs|triples)\b", desc, re.I).group(1)
    n = None if "..." in names else names.count(",") + 1
    for o in outs:
        if o is None or isinstance(o, str):
            continue
        if not _seq(o) or any(not _seq(t) or (n and len(t) != n) for t in o):
            return False
    return True


def _strings(x):
    if isinstance(x, str):
        yield x
    elif isinstance(x, dict):
        for k, v in x.items():
            yield from _strings(k); yield from _strings(v)
    elif isinstance(x, (list, tuple, set)):
        for v in x:
            yield from _strings(v)


@rule(r"^(?!.*(?:space|strip|trim|blank|clean))", group="g")
def no_unasked_strip(desc, args, outs):
    """V69: the description says nothing about spaces -> input strings are returned as given, not trimmed. (No train/dev
    reference has padded input strings, so this rests on the description alone.)"""
    for a, o in zip(args, outs):
        if a is None:
            continue
        given = set(_strings(a)); got = set(_strings(o))
        for s in given:
            t = s.strip()
            if t and t != s and s not in got and t in got and t not in given:
                return False
    return True


def _plain_json(v):
    """The value as JSON shows it (tuples and lists look the same); None when it has no JSON form."""
    try:
        return json.dumps(v)
    except TypeError:
        return None


@rule(r"^(?!.*\b(?:cop(?:y|ies)|clone|convert\w*|cast|unchanged|as is)\b)", group="g")
def input_unchanged(desc, args, outs):
    """V69: a function that hands its only argument back unchanged on every call (3 or more) does nothing, so that answer
    loses to one that does something. Train/dev references: 1 of 128 does it (MBPP/587, 'convert a list to a tuple',
    where JSON hides the change); descriptions that ask for a copy or a conversion are left alone."""
    if len(outs) < 3 or any(a is None or len(a) != 1 for a in args):
        return True
    return not all(_plain_json(a[0]) is not None and _plain_json(a[0]) == _plain_json(o) for a, o in zip(args, outs))


@rule(r"\bindividual(?:ly)?\b", group="g")
def individually_per_item(desc, args, outs):
    """V69: a list handled 'individually' / by 'individual elements' -> a returned list has one item per input item."""
    for a, o in zip(args, outs):
        if a is not None and len(a) == 1 and _seq(a[0]) and _seq(o) and len(o) != len(a[0]):
            return False
    return True


_EITHER = r"\b(?:check|whether|determine|find|tell)\b[^.]*?\b(?:is|are)\s+(?:an?\s+)?(\w+)\s+or\s+(?!not\b)(?:an?\s+)?(\w+)\b"


@rule(_EITHER, group="h")
def either_or_words(desc, args, outs):
    """V73: 'check whether X is A or B' -> an answer given as one of the two named words is capitalised ('Even', 'Odd').
    Evidence: 22 of the 24 fixed answer strings that the test descriptions quote start with a capital letter. A description
    that quotes the words itself is left alone."""
    m = re.search(_EITHER, desc, re.I); words = {m.group(1).lower(), m.group(2).lower()}
    if re.search(r"['\"]\w+['\"]", desc):
        return True
    return not any(isinstance(o, str) and o.lower() in words and o != o.capitalize() for o in outs)


@rule(r"\breturn the first n\b(?!\s*(?:characters|letters|digits|items?|elements?|entries|rows|columns)\b)", group="h")
def first_n_items(desc, args, outs):
    """V73: 'return the first n <numbers>' -> the returned list has n items (n = the only argument)."""
    for a, o in zip(args, outs):
        if a is not None and len(a) == 1 and type(a[0]) is int and a[0] >= 0 and isinstance(o, list) and len(o) != a[0]:
            return False
    return True


@rule(r"\bto\s+(?:an?\s+|the\s+)?camel[\s_-]?case\b", group="i")
def to_camel_case(desc, args, outs):
    """V77: converting 'to camel case' gives UpperCamelCase ('GooglePixel') unless the text says 'lower'.
    Evidence from the test descriptions and inputs only: another task with the same signature, snake_to_camel(word), is
    described as "convert lowercase snake_case to UpperCamelCase", and 5 of the 6 camel-case strings given as inputs of the two
    camel_to_snake tasks start with a capital letter ('GoogleAssistant', 'ChromeCast', 'QuadCore', ...)."""
    if re.search(r"\blower", desc, re.I):
        return True
    return not any(isinstance(o, str) and o[:1].islower() for o in outs)


MISSING = {}  # V78: {kind of answer: Counter of the "nothing found" values that descriptions state}; set by vote47 --rules78
_STATES = re.compile(r"\b(?:or|else|otherwise)\s+(?:return\s+)?(None|-1|False)(?![\w'])")
_SAYS = re.compile(r"\bNone\b|-1\b|\bFalse\b|\botherwise\b|\babsent\b|\bimpossible\b|\bunreachable\b|\belse\b|\bempty\b|"
                   r"\bnot found\b|\bif (?:no|none|there)\b", re.I)


def answer_kind(desc):
    """What the function normally returns: a position, a number of things, or a value / item."""
    if re.search(r"\b(?:index|position)\b(?!-)", desc, re.I):
        return "position"
    if re.search(r"\b(?:count|number of|how many|fewest|minimum (?:operations|swaps|jumps|steps|moves|number))\b", desc, re.I):
        return "count"
    return "value"


def stated_missing(descs):
    """V78 idea 1: count the values that descriptions state for 'nothing found' ('or None if absent'), per kind of answer."""
    out = {}
    for d in descs:
        m = _STATES.search(d)
        if m and not re.search(r"\breturn true\b", d, re.I):  # 'return True if ..., otherwise False' answers a yes/no question
            out.setdefault(answer_kind(d), Counter())[m.group(1)] += 1
    return out


def usual_missing(kind, least=5, share=0.75):
    """The value most descriptions of this kind state, or "" when the count is small or not clear."""
    c = MISSING.get(kind) or Counter(); n = sum(c.values()); v, k = c.most_common(1)[0] if c else ("", 0)
    return v if n >= least and k >= share * n else ""


def _inside(x, v):
    return any(_inside(y, v) for y in x) if isinstance(x, (list, tuple, set)) else type(x) in (int, float) and x == v


@rule(r"\b(?:find|return|get|search)\b.*\b(?:first|last|second|third|next|nearest|largest|smallest|longest|shortest)\b", group="j")
def usual_missing_value(desc, args, outs):
    """V78 idea 1: the task looks for one item and the description does not say what to return without one. A call that returns
    None / -1 / False next to ordinary answers must then use the value that the other descriptions of this kind state."""
    usual = usual_missing(answer_kind(desc))
    if _SAYS.search(desc) or not usual:
        return True
    special = [o is None or o is False or (type(o) in (int, float) and o == -1 and not _inside(a or (), -1)) for a, o in zip(args, outs)]
    if all(special) or not any(special) or all(isinstance(o, bool) for o, s in zip(outs, special) if not s):
        return True
    return all(str(o) == usual for o, s in zip(outs, special) if s)


NAME_CAPITALS = False  # V78: switched on by vote47 --rules78


def name_capitals(desc, inputs, outs):
    """V78 ideas 2 and 3: when every answer is a fixed word that the description names without quotes ('spring March 20, summer June
    21', 'even or odd') and that does not come from the input, its first letter is made a capital before the vote, so that
    'winter' and 'Winter' share their votes. Evidence: 22 of the 24 fixed answers quoted in the test descriptions start with a
    capital letter. Descriptions that quote their answers are left alone."""
    if not outs or not NAME_CAPITALS or re.search(r"['\"]\w[^'\"]*['\"]", desc):
        return outs
    named = {w.lower() for w in re.findall(r"[A-Za-z]+", desc)}; given = {w.lower() for w in re.findall(r"[A-Za-z]+", " ".join(inputs))}
    if not all(isinstance(o, str) and re.fullmatch(r"[A-Za-z]{2,}", o) and o.lower() in named - given for o in outs):
        return outs
    return [o[:1].upper() + o[1:] for o in outs]


SET_ORDER = False  # V70: switched on by vote47 --rules70
_DISTINCT = re.compile(r"\breturn (?:the |all )?distinct \w+", re.I)
_STATED = re.compile(r"\border|\bsort|ascending|descending|increasing|decreasing|preserv|lexicograph|\boriginal\b|"
                     r"\bfirst[- ](?:occur|seen|appear)", re.I)


def unordered_distinct(desc):
    """V70: "return distinct X" without a stated order describes a set, and the output format lists a set's items sorted by
    their JSON text ([10, 11] before [8, 9])."""
    return bool(_DISTINCT.search(desc)) and not _STATED.search(desc)


def normalize(desc, outs):
    if outs and SET_ORDER and unordered_distinct(desc):
        outs = [sorted(o, key=lambda v: json.dumps(v, sort_keys=True)) if isinstance(o, list) else o for o in outs]
    if not outs or not _DICT_REPR.search(desc):
        return outs
    return [(_WRAP.match(o).group(1) if isinstance(o, str) and _WRAP.match(o) else o) for o in outs]


def violations(desc, inputs, outs, groups=("main",)):
    if not outs:
        return []
    args = _args(inputs); bad = []
    for name, rx, f, grp in RULES:
        if grp in groups and rx.search(desc):
            try:
                if not f(desc, args, outs): bad.append(name)
            except Exception:
                pass
    return bad


def fires(desc, groups=("main", "b", "c", "d", "e", "f", "g")):
    return [name for name, rx, f, grp in RULES if grp in groups and rx.search(desc)]
