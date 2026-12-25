"""E396: step 11 for the short descriptions. So far Qwen3.5-9B's slower look is asked there only if the comparison and the plain completions both favour the other result, so it can confirm but never settle a disagreement. Here it is asked for every close
comparison (the limit of the exact descriptions, summed log-odds >= log 1/9), also when the two quick kinds of evidence contradict each other. The question stays the same; the same rule for every short description; what step 12 does with the answers is decided
on the practice set and the labelled tasks. Usage: var78.py SOURCE OUT. Written with Claude."""
import sys
from pathlib import Path
H = Path(__file__).resolve().parent; s = (H / sys.argv[1]).read_text(); a = "CLOSE = [key for key in PAIRS if possible(key) and evidence(key) >= math.log(1 / 9)]\n"
assert s.count(a) == 1; s = s.replace(a, "CLOSE = [key for key in PAIRS if evidence(key) >= math.log(1 / 9)]\n"); (H / sys.argv[2]).write_text(s); print(sys.argv[2], len(s), "characters")
