"""E268, shared parts: the 40 cards of E257 plus the two rules that used to be shown for every description, now chosen like the others, and two conventions that no card covered (items at the top level, whole numbers as text); the block of chosen cards; the note about how results are compared, marked as a note and shown
only when one of the results contains a tuple, a set or a dictionary outside of a text (weakness in E259: the thinking judge took "a set counts the same as the sorted list of its items" for a part of the description of 709,
whose results are texts). Import after ask258. Written with Claude."""
import re
EXTRA6 = [("unchanged result", "The function always does something: a reading in which it hands back its argument unchanged for all of the calls, or gives the same answer for all of them, is wrong.", "\"list the words of each sentence\" returns a list of words for every sentence, not the sentences as they were."),
          ("every part counts", "Every phrase of the description and every argument of the calls has an effect on the result: a reading that ignores one of them is wrong.", "in \"the words in input order, longest first\" both parts count: longest first, and words of equal length in input order; a function f(n, total) uses the total that it is given."),
          ("top-level items", "An item or element of a list is what stands at its top level: an inner list or tuple is one item.", "the elements of [[1, 2], [3]] are [1, 2] and [3]; 1 is not one of them."),
          ("number as text", "A number is returned as a text: a whole number is written without a decimal point, as str() gives it for an integer.", "the number of items of [7, 8, 9] as a string is '3', not '3.0'.")]
def cards(C2): return list(C2) + EXTRA6
def read6(text, n):
    m = re.findall(r"(?im)^\W*rules\W*:\W*(.*)$", text); return None if not m else [i - 1 for i in dict.fromkeys(int(x) for x in re.findall(r"\d+", m[-1])) if 1 <= i <= n][:3]
def block6(ids, C6): return "How such phrases are meant in this collection of tasks, each with an example from another task:\n" + "\n".join(f"- {C6[i][1]} Example: {C6[i][2]}" for i in ids)
NOTE = "(A note on the display, not a part of the description: a tuple and a list with the same items count as equal, and a set counts as the sorted list of its items.)"
def note(t):
    """The note, if a result of this pair (typed form) has a tuple, a set or a dictionary outside of quotes."""
    bare_ = lambda s: re.sub(r"'(?:[^'\\]|\\.)*'|\"(?:[^\"\\]|\\.)*\"", "", s or ""); return NOTE if any(re.search(r"[({]", bare_(x)) for side in ("v87", "other") for x in t[side].values()) else ""
