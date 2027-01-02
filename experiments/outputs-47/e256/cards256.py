"""E256: rules as cards. Weakness in E253: the model has the right rule among 25 but does not apply it. Papers: RuleBench (CCL 2025: small models follow a rule much worse among 30 other rules than among 2), RuleArena
(2412.08972: rules that hold only under a condition are the ones that are overlooked; a worked example makes models use them). So (1) the model itself says for every rule whether it concerns the description
(probability of "yes"), (2) only the best few rules are shown, each with a small worked example. The examples come from train/dev tasks or are made up in general terms; none is a test task.
The same questions for every task. Written with Claude."""
import sys
CARDS = [  # (rule, example) in the order of RULES_A in e252/prep252.py
    ("\"Check\", \"whether\", \"matches\" and \"... or not\" return True or False. If the sentence names the possible answers, the word that applies is returned as text, with a capital first letter unless the sentence quotes it otherwise.",
     "\"check whether all characters are the same or not\" returns True or False; \"tell whether a number is positive or negative\" returns 'Positive' or 'Negative'."),
    ("\"Count\", \"number of\", \"sum\", \"length\" and \"size\" return one number. \"Count ... for each ...\" gives a number for each of them, not the counted things.",
     "\"count the words for each length\" of ['to', 'be', 'or', 'not'] gives {2: 3, 3: 1}, not {2: ['to', 'be', 'or'], 3: ['not']}."),
    ("A plural (numbers, words, pairs, (a,b) tuples) returns the list of all of them, even if there is only one. The things themselves are returned, not their positions, unless an index or position is asked for.",
     "\"return the (name,age) tuples of the adults\" gives [('Ann', 30)], a list, even when only one person fits."),
    ("The longest, largest or maximum subsequence, subset or sublist: usually its length, size or sum is returned as a number. The part itself is returned only if the sentence asks for the list or string itself.",
     "\"find the longest common subsequence\" of 'AGGT12', '12TXAYB' and '12XBA' gives 2; \"return the list whose sum is the highest\" gives the list."),
    ("If the sentence speaks of changing something (sort, move, remove, replace, swap, reverse), the changed copy is returned. Nothing is trimmed, converted, sorted, rounded or left out unless the sentence says so.",
     "\"interchange the first and last element\" of [1, 2, 3, 4, 4] gives [4, 2, 3, 4, 1]; \"move all zeroes to the end\" keeps the order of the others."),
    ("The function always does something. A reading in which it would hand back its argument unchanged, or in which a yes/no function would give the same answer for all of the calls, is wrong.",
     "if every call of a check function would return False with your reading, read the sentence again."),
    ("Adding, joining or merging two collections puts the items of the added one, one by one and in their order, behind the items of the other. A dictionary or a single string or number is added as one item.",
     "adding the tuple (9, 10) to the list [5, 6, 7] gives [5, 6, 7, 9, 10], not [5, 6, 7, (9, 10)]; a dictionary d added to the tuple (4, 5) gives (4, 5, d)."),
    ("An operation on several lists or tuples, or on corresponding or similar positions, works position by position: first items together, second items together, and so on. A list of tuples stays a list of tuples of the same shape.",
     "the element-wise modulo of (10, 4, 5) and (5, 6, 7) is (0, 4, 5); adding [(1, 5), (2, 3)] and [(4, 2), (1, 7)] position by position gives [(5, 7), (3, 10)]."),
    ("\"Each\", \"every\", \"individually\" and \"using map\" or \"lambda\" give one result per item, in the order of the items; the items are not joined.",
     "\"cube each number individually\" of [1, 2, 3] gives [1, 8, 27]; for three items there are three results."),
    ("If the sentence does not say which one, which position or which direction is meant (one of two, either, any, another), every choice is allowed.",
     "\"check if one number divides another\" is True for (3, 12) and also for (12, 3)."),
    ("A search that asks for the match and its position returns the matched text, its start index and its end index (the index after the last character), for the first match.",
     "searching 'fox' in 'The quick brown fox jumps' gives ('fox', 16, 19)."),
    ("Pairs are unordered pairs of positions: every pair of positions counts once, also when the values are equal. Adjacent or consecutive items give one result per neighbouring pair, one fewer than there are items.",
     "[1, 1, 1, 1] has 6 pairs with the sum 2; the consecutive pairs of [1, 5, 7, 9] are (1, 5), (5, 7), (7, 9)."),
    ("A sublist or subarray is a contiguous part. Hits are listed in the order in which they occur. If duplicates are kept, equal results are listed as often as they arise.",
     "[1, 4] is not a sublist of [1, 2, 4]; the letters of 'noon' with duplicates kept are n, o, o, n."),
    ("Things that are described by what separates them (such as comma-separated values) are the parts that you get by splitting the text there, as strings.",
     "the comma-separated values of '7,12,x' are ['7', '12', 'x'], a list of strings, not one text with commas."),
    ("A range \"between a and b\", \"from a to b\", \"within\" or \"up to n\" includes both ends. Minimal and maximal values that are given as limits are themselves allowed.",
     "the perfect squares between 1 and 25 are 1, 4, 9, 16, 25; with a minimal height of 6.0 a height of 6.0 is accepted."),
    ("The k-th item and a given position count from 1. The n-th column and the index of an item in a list or string count from 0; the index of a number in a mathematical sequence counts from 1.",
     "removing the 3rd element of [1, 1, 2, 3, 4] gives [1, 1, 3, 4]; column 2 of a row (8, 9, 19) is 19."),
    ("A number of operations (swaps, steps, additions, rotations, moves) counts the operations themselves, not the items or terms; it is 0 if nothing has to be done. A process that removes or takes items goes on until nothing is left.",
     "to reach 1 from 8 by halving takes 3 steps (8, 4, 2, 1 are four numbers), and from 1 it takes 0 steps."),
    ("An order that the sentence names is followed exactly. Otherwise sorting is ascending, and the n largest or most expensive ones come largest first. Texts that contain numbers become numbers when they are sorted numerically.",
     "['4', '12', '45', '-12'] sorted numerically gives [-12, 4, 12, 45]."),
    ("Quotients, averages, areas and other real results are not rounded unless the sentence asks for it. A division returns a float. \"Unique\" or \"non-repeated\" numbers are the distinct values, each taken once.",
     "dividing [4, 5, 6] by [1, 2, 3] gives [4.0, 2.5, 2.0]; the product of the unique numbers of [1, 2, 3, 1] is 6."),
    ("A named kind of number, sequence, sieve or formula is meant in its standard mathematical definition. If you know this definition for certain, write it out in words.",
     "the nth Bell number counts the partitions of a set with n members: 1, 1, 2, 5, 15, ..."),
    ("A letter in the sentence (k, n, x) is the argument with that name. See from the calls whether it is a value that is compared or a number of items.",
     "in \"check if the tuple contains the k\", called with ((10, 4, 5), 6), k is the value 6 that is looked for."),
    ("A format that is written with names or brackets is literal, with the values in place of the names. \"...\" means that more items follow on the same level, without an inner list.",
     "for a=1, b=2, c=3 the format {a:(b,c)} is {1: (2, 3)}, not {'a': (2, 3)}; the format (name,scores...) for Ann with 7 and 9 is ('Ann', 7, 9), not ('Ann', [7, 9])."),
    ("If the sentence lists the arguments, the calls pass them in that order, whatever the parameters are called. \"String representation\" means str() of a plain list, tuple, dictionary or set. A type word before the result (string tuples, integer list) is the type of its items.",
     "\"from arguments (width,height)\" with the call f(2, 3) means width 2 and height 3, even if the function is written f(h, w); the string representation of {1: 'x'} is \"{1: 'x'}\"."),
    ("A phrase about a special argument or case (empty, single, standalone, none, impossible) is a case of its own with its own result, also when the argument itself is of that kind.",
     "\"the total of a list, where a bare number is its own total\": f([3, 4]) is 7 and f(7) is 7."),
    ("Every phrase of the sentence has an effect on the result. Never drop one; if a phrase seems superfluous, say what it changes.",
     "in \"the words in input order, longest first\" both parts count: longest first, and words of equal length in input order."),
]
LAST = len(CARDS) - 1  # the general rule at the end is always shown
ROUTE = """{sheet}

Rule: {rule}
Example: {example}

Does a word or phrase of this description fall under this rule, so that the rule decides what the function returns? Answer with yes or no."""
def shown_rules(scores, most=4, low=0.5):
    """Numbers of the rules to show: the best ones with a probability of at least `low`, then the last one."""
    ids = sorted((i for i in range(LAST) if scores.get(i, 0) >= low), key=lambda i: -scores[i])[:most]; return sorted(ids) + [LAST]
def card_block(ids, title="Rules for reading the descriptions of this collection that seem to matter here, each with an example from another task:"):
    return title + "\n" + "\n".join(f"{n + 1}. {CARDS[i][0]}\n   Example: {CARDS[i][1]}" for n, i in enumerate(ids))
USED = {"MBPP/" + t for t in "573 589 607 608 610 611 616 618 625 632 720 722 741 747 749 750 766 767 805 808".split()}  # train/dev tasks behind the examples; left out of the labelled score
