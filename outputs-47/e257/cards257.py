"""E257: the rule cards of E256, one case per card. Weakness in E253/E254: a rule that covers two cases ("the k-th item counts from 1, the n-th column from 0") is applied to the wrong one, and one catch-all rule is chosen
for 86% of the descriptions. So every card is one situation with its own worked example (from train/dev tasks or made up in general terms; none is a test task), and the two rules that hold for every description are
always shown at the end instead of being chosen. The same cards and the same question for every task. Written with Claude."""
C2 = [  # (name, when and what, example)
    ("yes/no", "\"Check\", \"whether\" or \"... or not\": the function returns True or False.", "\"check whether all characters are the same or not\" returns True or False."),
    ("named answers", "The sentence names the possible answers (positive or negative, even or odd): the word that applies is returned as text, with a capital first letter unless the sentence quotes it otherwise.", "\"tell whether a number is positive or negative\" returns 'Positive' or 'Negative'."),
    ("count", "\"Count\", \"number of\" or \"how many\": one number is returned.", "\"count the vowels\" of 'queue' gives 4."),
    ("count for each", "\"Count ... for each ...\": the result gives a number for each of them, not the counted things themselves.", "\"count the words for each length\" of ['to', 'be', 'or', 'not'] gives {2: 3, 3: 1}, not {2: ['to', 'be', 'or'], 3: ['not']}."),
    ("plural", "A plural (numbers, words, pairs, (a,b) tuples): a list of all of them is returned, even if there is only one.", "\"return the (name,age) tuples of the adults\" gives [('Ann', 30)], a list, even when only one person fits."),
    ("items or positions", "Items are asked for: the items themselves are returned, not their positions. Positions are returned only if the sentence asks for an index or a position.", "\"the even numbers\" of [3, 8, 5, 2] are [8, 2]; \"the indices of the even numbers\" are [1, 3]."),
    ("longest or largest part", "The longest, largest or maximum subsequence, subset or sublist, without the words list or string: its length, size or sum is returned, one number. If the sentence asks for the list or string itself, that part is returned.", "\"find the longest common subsequence\" of 'AGGT12', '12TXAYB' and '12XBA' gives 2; \"return the list whose sum is the highest\" gives the list."),
    ("changed copy", "The sentence speaks of changing something (sort, move, remove, replace, swap, reverse): the changed copy is returned, and everything that the sentence does not mention stays as it is, in its old order.", "\"interchange the first and last element\" of [1, 2, 3, 4, 4] gives [4, 2, 3, 4, 1]; \"move all zeroes to the end\" keeps the order of the others."),
    ("add a collection", "A list or tuple is added to, joined with or merged into another one: its items follow one by one, in their order, behind the items of the other, in one flat collection.", "adding the tuple (9, 10) to the list [5, 6, 7] gives [5, 6, 7, 9, 10], not [5, 6, 7, (9, 10)] and not [9, 10, 5, 6, 7]."),
    ("add a single item", "A dictionary, a string or a number is added to a list or tuple: it becomes one item at the end.", "a dictionary {'a': 1} added to the tuple (4, 5) gives (4, 5, {'a': 1})."),
    ("position by position", "An operation on two or more lists or tuples, or on similar or corresponding positions: first items together, second items together, and so on. A list of tuples stays a list of tuples of the same shape.", "the element-wise modulo of (10, 4, 5) and (5, 6, 7) is (0, 4, 5); adding [(1, 5), (2, 3)] and [(4, 2), (1, 7)] position by position gives [(5, 7), (3, 10)]."),
    ("one result per item", "\"Each\", \"every\", \"individually\", \"using map\" or \"using lambda\": one result per item, in the order of the items; the items are not joined and not added up.", "\"cube each number individually\" of [1, 2, 3] gives [1, 8, 27]; for three items there are three results."),
    ("any choice", "The sentence does not say which one, which position or which direction is meant (one of two, either, any, another): it is enough that one choice fits.", "\"check if one number divides another\" is True for (3, 12) and also for (12, 3)."),
    ("match and position", "A search asks for the match together with its position: the matched text, its start index and its end index (the index after its last character) are returned for the first match.", "searching 'fox' in 'The quick brown fox jumps' gives ('fox', 16, 19)."),
    ("pairs", "Pairs of items are counted or listed: every pair of positions counts once, the order inside the pair does not matter, and equal values at different positions are different items.", "[1, 1, 1, 1] has 6 pairs with the sum 2."),
    ("neighbours", "Adjacent or consecutive items: one result per neighbouring pair, one fewer than there are items.", "the consecutive pairs of [1, 5, 7, 9] are (1, 5), (5, 7), (7, 9)."),
    ("contiguous part", "A sublist, subarray or substring is a contiguous part: its items stand side by side.", "[2, 4] is a sublist of [1, 2, 4]; [1, 4] is not."),
    ("duplicates", "Several items can give the same result: results are listed in the order in which they arise. If duplicates are to be kept, equal results are listed as often as they arise.", "the letters of 'noon' with duplicates kept are ['n', 'o', 'o', 'n']."),
    ("separated values", "Things that are described by what separates them (such as comma-separated values): the parts that you get by splitting the text there, as a list of strings.", "the comma-separated values of '7,12,x' are ['7', '12', 'x'], not one text with commas."),
    ("range", "A range \"between a and b\", \"from a to b\", \"within\", \"up to n\" or \"till n\": both ends belong to it.", "the perfect squares between 1 and 25 are 1, 4, 9, 16, 25."),
    ("limits", "A smallest or largest allowed value is given as a limit: the limit itself is still allowed.", "with a minimal height of 6.0 a height of 6.0 is accepted."),
    ("k-th item", "The k-th item or a given position in a list or string: counting starts at 1.", "removing the 3rd element of [1, 1, 2, 3, 4] gives [1, 1, 3, 4]."),
    ("n-th column", "The n-th column or n-th place of each tuple, row or record: counting starts at 0, column 0 is the first one.", "column 2 of the rows (8, 9, 19) and (7, 5, 3) is 19 and 3."),
    ("index returned", "The index of an item in a list or string is returned: it counts from 0, as in Python.", "the index of the smallest item of [4, 1, 7] is 1."),
    ("index in a sequence", "The n-th number of a mathematical sequence, or the index of a number in such a sequence: counting starts at 1, unless the usual definition starts with a term number 0.", "in the squares 1, 4, 9, 16 the number 9 has the index 3."),
    ("number of steps", "The number of operations (swaps, steps, additions, rotations, moves) counts the operations themselves, not the items or terms that take part. It is 0 if nothing has to be done.", "to reach 1 from 8 by halving takes 3 steps (8, 4, 2, 1 are four numbers), and from 1 it takes 0 steps."),
    ("until nothing is left", "A process removes or takes items again and again: it goes on until nothing is left, and every round counts, the last one too.", "taking the smallest item out of [3, 1, 2] again and again gives 1, 2, 3."),
    ("named order", "The sentence names an order: it is followed exactly. If it names none, sorting is ascending.", "\"sorted by the second value, from high to low\" of [('a', 1), ('b', 3)] gives [('b', 3), ('a', 1)]."),
    ("n largest", "The n largest, highest or most expensive ones: they are listed with the largest first. The n smallest ones: with the smallest first.", "the 2 largest numbers of [4, 9, 1, 7] are [9, 7]."),
    ("texts with numbers", "Texts that contain numbers are sorted or compared numerically: they become numbers.", "['4', '12', '45', '-12'] sorted numerically gives [-12, 4, 12, 45]."),
    ("not rounded", "A quotient, an average, an area or another real result: it is not rounded unless the sentence asks for it, and a division gives a float.", "dividing [4, 5, 6] by [1, 2, 3] gives [4.0, 2.5, 2.0]."),
    ("distinct values", "\"Unique\" or \"non-repeated\" numbers in a sum or product: the distinct values, each taken once. A value that occurs twice still counts once.", "the product of the unique numbers of [1, 2, 3, 1] is 1 * 2 * 3 = 6."),
    ("named kind of number", "A named kind of number, sequence, sieve or formula: its standard mathematical definition holds.", "the nth Bell number counts the partitions of a set with n members: 1, 1, 2, 5, 15, ..."),
    ("letter for an argument", "A letter in the sentence (k, n, x) stands for the argument with that name. The calls show whether it is a value that is compared or a number of items.", "in \"check if the tuple contains the k\", called with ((10, 4, 5), 6), k is the value 6 that is looked for."),
    ("written format", "A format is written with names or brackets: it is literal, with the values in place of the names.", "for a=1, b=2, c=3 the format {a:(b,c)} is {1: (2, 3)}, not {'a': (2, 3)}."),
    ("three dots", "A format contains \"...\": more items of the same kind follow on the same level, without an inner list.", "the format (name,scores...) for Ann with 7 and 9 is ('Ann', 7, 9), not ('Ann', [7, 9])."),
    ("order of the arguments", "The sentence lists the arguments: the calls pass them in that order, whatever the parameters are called.", "\"from arguments (width,height)\" with the call f(2, 3) means width 2 and height 3, even if the function is written f(h, w)."),
    ("string representation", "The \"string representation\" of a list, tuple, dictionary or set: the text that str() gives for it.", "the string representation of {1: 'x'} is \"{1: 'x'}\"."),
    ("type word", "A type word stands before the result (string tuples, integer list): it is the type of the items inside.", "\"convert to an integer list\" of ('3', '4') gives [3, 4]; \"an integer list\" is a list whose items are integers."),
    ("special case", "The sentence names a special argument or case (empty, single, standalone, none, impossible): this case has its own result, also when the argument itself is of that kind.", "\"the total of a list, where a bare number is its own total\": f([3, 4]) is 7 and f(7) is 7."),
]
ALWAYS = ["Every phrase of the description has an effect on the result. In \"the words in input order, longest first\" both parts count: longest first, and words of equal length in input order.",
          "The function always does something. A reading in which it would hand back its argument unchanged for all of the calls, or give the same answer for all of them, is wrong."]
SELECT2 = """Programmers write a function from its description alone. Some phrases of such descriptions are easily misread. Here are rules that say what such phrases mean in this collection of descriptions:

""" + "\n".join(f"{i + 1}. {n.capitalize()}: {r}" for i, (n, r, _) in enumerate(C2)) + """

Now a description:

{sheet}

Which of the rules decide what this function returns? A rule counts only if a word or phrase of this description falls under it and a programmer who does not know the rule could return something else. Name at most three rules, the most important one first.

First quote, in one or two short lines, the phrases that matter. Then end with one line in the form
Rules: 4, 12
or, if none of them matters,
Rules: none"""
def read_choice(text):
    import re
    m = re.findall(r"(?im)^\W*rules\W*:\W*(.*)$", text); return None if not m else [i - 1 for i in dict.fromkeys(int(x) for x in re.findall(r"\d+", m[-1])) if 1 <= i <= len(C2)][:3]
def block2(ids, title="How such phrases are meant in this collection of tasks, each with an example from another task:"):
    lines = [f"{C2[i][1]} Example: {C2[i][2]}" for i in ids] + ALWAYS; return title + "\n" + "\n".join("- " + x for x in lines)
FIT2 = {  # labelled tasks behind the examples or with a clear convention -> the card that should be chosen (only for measuring the choice)
    "750": "add a collection", "747": "longest or largest part", "773": "match and position", "607": "match and position", "589": "range", "728": "position by position", "616": "position by position", "610": "k-th item",
    "749": "texts with numbers", "777": "distinct values", "573": "distinct values", "722": "limits", "618": "not rounded", "608": "named kind of number", "625": "changed copy", "632": "changed copy", "611": "n-th column", "720": "add a single item",
    "741": "yes/no", "766": "neighbours", "767": "pairs", "805": "longest or largest part", "808": "letter for an argument"}
if __name__ == "__main__":
    print(len(C2), "cards;", len(SELECT2), "characters in the question"); assert len({n for n, *_ in C2}) == len(C2) and set(FIT2.values()) <= {n for n, *_ in C2}; print(block2([8, 21])); print(read_choice("x\nRules: 9, 28"), read_choice("Rules: none"), read_choice("**Rules:** 3"))
