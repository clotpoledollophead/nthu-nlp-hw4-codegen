"""E453: two advocates and a judge. For every comparison of the short descriptions one model explains in at most 80 words how the sentence has to be read so that Result A comes out, and in another answer the same for Result B (it does not know which result is ours); the other model reads both explanations and compares the results as in step 9. Both directions: Qwen3-8B speaks and Qwen3.5-9B judges, and the other way round.
Reason: the judge often misreads a sentence in the same way as the programs; here the other reading is always on the table. Description, results and rules are shown exactly as in the quick comparison (e452/dump452.py). One text for all tasks.
Usage: make453.py speak -> in_speak.jsonl (kind "answers"); make453.py judge MODEL -> in_judge_MODEL.jsonl (kind "verdicts") from out_speak_MODEL.jsonl. ids MODE|TASK|NUMBER|ORDER|SIDE or ...|SAMPLE. Generative AI usage: written with help from Claude."""
import json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); O = os.path.dirname(H); src = open(f"{O}/v101nb/nb101_src.py").read()
def text_of(name): space = {}; exec(re.search(rf'(?ms)^{name} = (?:"""|\().*?(?:"""|"\))\n', src)[0], space); return space[name]
COMPARE, OPEN_POINTS, OPEN_WITH_RULES = map(text_of, ("COMPARE", "OPEN_POINTS", "OPEN_WITH_RULES"))
BE = {"MBPP/" + t for t in re.search(r'BEHIND = \{"MBPP/" \+ t for t in "([\d ]+)"', open(f"{O}/e257/make257.py").read())[1].split()}; KEEP = set(json.load(open(f"{O}/e308/kept308_form.json"))) - {f"MBPP/{x}" for x in "143 159 452 857 838".split()}
SPEAK = """One of these two results is what the function of the author really returns; nobody has told us which one. Speak for Result {side}: explain in at most 80 words how the description has to be read so that exactly Result {side} comes out for these calls, and quote the words that support this reading. Say only what is true and check your reading against the calls above. If no reasonable reading of the description leads to Result {side}, answer only: "No reading leads to this result.\""""
HEARD = """Two colleagues have looked at the results. Each of them was asked to speak for one side, so do not count how convincing they sound; check what they say against the words of the description.

For Result A: {a}

For Result B: {b}"""
def heads():
    for m in ("orig", "short2", "test"):
        for f in (f"{O}/e452/heads_{m}.json", f"{O}/e452/heads2_{m}.json"):
            for k, d in (json.load(open(f)) if os.path.exists(f) else {}).items():
                if not (m == "orig" and d["task"] in BE or m == "short2" and d["task"] not in KEEP): yield f"{m}|{k}", d
if __name__ == "__main__":
    L = []
    if sys.argv[1] == "speak":
        for i, d in heads(): L += [{"id": f"{i}|{o}|{s}", "messages": [{"role": "user", "content": d["heads"][o] + "\n\n" + SPEAK.format(side=s)}]} for o in d["heads"] for s in "AB"]
        out = f"{H}/in_speak.jsonl"
    else:
        S = {r["id"]: r["texts"] for r in map(json.loads, open(f"{H}/out_speak_{sys.argv[2]}.jsonl"))}; clean = lambda x: " ".join(x.split())[:900] or "No reading leads to this result."
        for i, d in heads():
            for o in d["heads"]:
                if f"{i}|{o}|A" not in S or f"{i}|{o}|B" not in S: continue
                for n in (0, 1): L.append({"id": f"{i}|{o}|{n}", "messages": [{"role": "user", "content": "\n\n".join([d["heads"][o], HEARD.format(a=clean(S[f"{i}|{o}|A"][n]), b=clean(S[f"{i}|{o}|B"][n])), COMPARE.format(open=OPEN_WITH_RULES if d["rules"] else OPEN_POINTS)])}]})
        out = f"{H}/in_judge_{sys.argv[2]}.jsonl"
    open(out, "w").write("".join(json.dumps(x) + "\n" for x in L)); print(out, len(L), "prompts | longest", max(len(x["messages"][0]["content"]) for x in L)); print(L[len(L) // 3]["messages"][0]["content"][-1500:])
