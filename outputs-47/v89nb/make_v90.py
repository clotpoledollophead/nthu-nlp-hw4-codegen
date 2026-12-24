"""Builds the scoring source for version 90 from its parts: the new sources of rivals (cache/nb89_src_v90.py: E292, E294, E295, E296, E297, E298; without E293's rule "at least three programs in total", which was rejected) and, with "hand",
the results worked out by hand (E303, E306). Usage: make_v90.py [hand] -> cache/nb89_src_v90b.py or cache/nb89_src_v90h.py. Written with Claude."""
import subprocess, sys; from pathlib import Path
H = Path(__file__).resolve().parent; s = (H / "cache/nb89_src_v90.py").read_text()
a = '''    if tid not in OWN_WORDING:  # E293: also the results of at least three programs in total
        strong |= {key for key, count in total.items() if count >= 3}
'''
assert s.count(a) == 1; s = s.replace(a, ""); (H / "cache/nb89_src_v90b.py").write_text(s)
if "hand" in sys.argv: subprocess.run([sys.executable, str(H / "var03.py"), "cache/nb89_src_v90b.py", "cache/nb89_src_v90h.py"], check=True)
