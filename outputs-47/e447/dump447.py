"""E447 (from E432): exact descriptions; runs v89nb/collect89.py for one task set and also writes the programs behind the two results of every comparison: pairs_MODE.json {comparison: {"old": [programs], "new": [programs], "old_key", "new_key"}}. Env SRC, TAG, EXTRA_FORMS as for collect89.py (own TAG).
Usage: dump447.py MODE. Generative AI usage: written with help from Claude."""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); f = os.path.join(os.path.dirname(H), "v89nb", "collect89.py"); mode = sys.argv[1]; space = {"__name__": "__main__", "__file__": f}; os.chdir(os.path.dirname(f))
exec(compile(open(f).read(), f, "exec"), space)
g, key = space["g"], space["key"]; D = {k: {"old": p["codes"]["old"], "new": p["codes"]["new"], "old_key": key(g["FINAL"][k.split("|")[0]][1]), "new_key": p["key"]} for k, p in space["P"].items() if k.split("|")[0] not in g["OWN_WORDING"]}
json.dump(D, open(f"{H}/pairs_{mode}.json", "w")); print("pairs written:", mode, len(D))
