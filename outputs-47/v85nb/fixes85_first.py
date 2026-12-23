"""The explanations that replace V80's output-form rules and rewrites (user, 12-23: "remove more rule based methods and have them be prompted"). make85.py puts this block into the
notebook. Running this file lists which train, dev and test descriptions each pattern matches. Written with Claude."""
FIXES = r'''
    (r"\bcount distinct ([\w ]+?) for each ([\w ]+?)(?= in\b)",
     r"count, for each \2, how many distinct \1 occur together with it (an integer count, not the values themselves)"),
    (r"\bReturn the dictionary's Python string representation\b",
     r"Return the text str(d), where d is a plain dict with the results (not an OrderedDict or defaultdict),"),
    (r"\breturn (?:the |all )?distinct (\w+)(?![\s\S]*(?:order|sort|ascending|descending|preserv|lexicograph))",
     r"return a Python set of the distinct \1"),
    (r"\binto \[\{(\w+):\{(\w+):(\w+)\}\},\s*\.\.\.\]",
     r"into a list with one nested dictionary per position, [{{\1:{{\2:\3}}}}, ...], where \1, \2 and \3 stand for the "
     r"items of the first, second and third list at that position (the items themselves are the keys, not the words "
     r"'\1' and '\2'),"),
    (r"\binto \((\w+),\s*(\w+)\.\.\.,\s*(\w+)\) tuples\b",
     r"into flat (\1, \2..., \3) tuples, in which each of the \2 is an item of its own (no inner list)"),
    (r"\breturn (\(\w+(?:,\s*\w+)+\) (?:\w+ )?tuples) matched by\b",
     r"return the list of all \1 matched by"),
    (r"\bfind the (\w+) of similar indices in two lists of tuples\b",
     r"compare two lists of tuples position by position and find the \1 of the two values at each position; return a "
     r"list of tuples shaped like the input tuples"),
    (r"\balso find the location within the original string where the pattern occurs\b",
     r"also find the location within the original string where the pattern occurs; return the matched text, its start "
     r"index and its end index (the index after its last character)"),
    (r"\blist out the list of given strings individually using (?:the )?map function\b",
     r"turn each of the given strings individually into the list of its characters, using the map function"),
    (r"\bsort each sub-?list of strings in a given list of lists using (?:a )?lambda function\b",
     r"sort the strings inside each sublist of a given list of lists in Python's default string order, using a lambda "
     r"function (no other sort key is asked for; keep the order of the sublists and do not change any string)"),
    (r"\bretaining duplicates\b",
     r"retaining duplicates (a result that arises several times, for example because the input has equal items, is "
     r"listed that many times; do not remove repeats with a set)"),
    (r"\bis even or odd\b(?![^.]*['\"])",
     r"is even or odd (return the word 'Even' or 'Odd')"),
    (r"\bto (?:an? |the )?camel[\s_-]?case string\b(?![^.]*\blower)",
     r"to a camel case string (UpperCamelCase: every word, also the first one, starts with a capital letter)"),
    (r"\bhas all k elements\b",
     r"has only tuples whose elements are all equal to k"),
'''
if __name__ == "__main__":
    import json, os, re
    from pathlib import Path
    H = Path(__file__).resolve().parent; R = H.parents[1]; new = eval("[" + FIXES + "]")
    os.environ.update(HW4_SKIP_INSTALL="1", HW4_DATA_DIR=str(R / "data"), HW4_OUTPUT_DIR=str(H / "tmp"), HF_HUB_OFFLINE="1", CUDA_VISIBLE_DEVICES=""); os.environ.pop("HW4_REUSE_DIR", None); g = {"__name__": "nb"}
    for c in re.split(r"(?m)^# %%", (H / "nb85_src.py").read_text())[1:]:
        if c.startswith(" [markdown]"): continue
        if "WORDING_FIXES = [" in c: break
        exec(c, g)
    for p, r in new:
        for part in ("TRAIN", "DEV", "TEST"):
            for row in g[part]:
                t = row["prompt"].partition("\n\nImplement")[0]
                if re.search(p, t): print(f"{part:5} {row['task_id'][5:]:>4} | {' '.join(t.split())[17:170]}\n        -> {' '.join(re.sub(p, r.format('a', 'b'), t).split())[17:]}")
