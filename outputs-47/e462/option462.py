"""E462: what may go into the second final file?  Kaggle counts the better of two files, so the value of the second file is E[max(0, S)], S = (its right answers) - (version 101's right answers) on the private part.
A change is right with probability a, spoils a right answer with probability b, does nothing otherwise; it is in the private part with probability 2/3.  Exact distribution by convolution, no simulation.
Usage: option462.py.  Generative AI usage: written with help from Claude."""
import numpy as np
SHARE = 2 / 3
def dist(changes, share=SHARE):
    """Distribution of S for a list of (a, b); index 0 = -len(changes)."""
    d = np.array([1.0])
    for a, b in changes: d = np.convolve(d, [b * share, 1 - (a + b) * share, a * share])
    return d
def value(changes, share=SHARE):
    d = dist(changes, share); s = np.arange(len(d)) - len(changes); return float((d * np.maximum(s, 0)).sum()), float(d[s > 0].sum())
if __name__ == "__main__":
    now = [(.42, .42)] * 2; v0, p0 = value(now); print(f"present second file (490 and 534, both a coin flip): +{v0:.2f} tasks, better than version 101 with probability {p0:.0%}")
    print("\nbreak-even odds a : b for one more change (a + b = 0.85), by the number of coin flips already in the file")
    for n in (0, 1, 2, 4, 8):
        lo, hi = 0.0, 1.0; base = value([(.42, .42)] * n)[0]
        for _ in range(40):
            r = (lo + hi) / 2; a = .85 * r / (1 + r)
            if value([(.42, .42)] * n + [(a, .85 - a)])[0] > base: hi = r
            else: lo = r
        print(f"  {n} coin flips: {hi:.2f} : 1")
    print("\nvalue of the present file plus k more changes with odds r : 1")
    print("   r     " + "".join(f"k={k:<11}" for k in (1, 2, 4, 6, 10)))
    for r in (.3, .5, .6, .8, 1.0, 1.5):
        a = .85 * r / (1 + r); print(f"  {r:.1f}   " + "".join("+{:.2f} ({:.0%})   ".format(*value(now + [(a, .85 - a)] * k)) for k in (1, 2, 4, 6, 10)))
    good, tie, bad = (.8, .1), (.42, .42), (.1, .8)
    print("\nafter a blind reading (clearly better, cannot tell, clearly worse) added to the present file")
    for g, t, w in ((0, 1, 0), (0, 2, 0), (0, 2, 1), (0, 3, 1), (1, 0, 0), (1, 0, 1), (1, 1, 1), (0, 4, 2), (2, 0, 1), (0, 0, 1)): print(f"  {g} better, {t} tie, {w} worse: " + "+{:.2f} ({:.0%})".format(*value(now + [good] * g + [tie] * t + [bad] * w)))
