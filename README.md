# NTHU NLP HW4: Code Generation (MBPP)

For each of the 600 test tasks (an English description, a function header, and the inputs of a few calls), the system writes Python programs with three inference-only models, runs them in a sandbox, and submits the return values. The models are Qwen2.5-Coder-7B-Instruct, Qwen3-8B and Qwen3.5-9B. Both final submissions score **0.9650** on the public leaderboard.

The full system, all prompts and the report are in the notebook. This README is a map of the repo and a short explanation of how the second final file was built.

## Repository layout

```text
NLP_HW4_NTHU_115065538.ipynb   the submitted notebook: code, prompts, saved model answers, report (question 1 explains every step)
NLP_HW4_NTHU_115065538.zip     the notebook as handed in on NTU COOL
REPRODUCE.md                   how to rerun it (13 min on CPU with the saved answers, or about 13 h on two 24 GB GPUs)
EXPERIMENTS.md                 the full experiment log, E00-E466 and versions V1-V101 (in Chinese)
2026_NLP_HW4_Code_Generation.pdf   the assignment
submissions/
  README.md                    index: every version with date, public score and note
  final/submission.csv         final file 1: version 101 (notebook steps 1-12)
  final/submission_second.csv  final file 2: version 101 + step 13 (see below)
  versions/v001.csv ... v100.csv   earlier versions, zero-padded so they sort
  variants/                    voting variants of version 21
experiments/
  outputs-01 ... outputs-47    output folders of the experiments, one per stage of the project; outputs-47 holds most of the work from version 29 on
  outputs-v21 ... outputs-v28  builds of versions 21-28
  report_experiments/          experiments E01-E07 of the report (zero-shot, few-shot, LoRA, prompt and prefix tuning, beam search, temperature)
tools/                         model download and LoRA merge helpers
outputs-47/                    symlinks only, for the three paths that the notebook's file table names
```

Inside `experiments/outputs-47/`:

- `eNNN/` folders hold experiment ENNN.
- `vNNnb/` folders hold the notebook builds of version NN. `v101nb2/` is the submitted one, with `saved_answers.tar.xz` and the reproducibility scripts in `repro/`.
- `logs/` holds the run logs.

Every experiment is described in `EXPERIMENTS.md` under its ID. The scripts in `experiments/` keep the relative paths they were run with. Some of them expect their old place in the repo and won't run from the new one without changes. Only the notebook and `v101nb2/repro/` were updated and checked.

## How `submission_second.csv` was built

**Why there is a second file.** Kaggle lets you tick two final submissions and scores the better one on the private set. The second file is therefore the place for changes that are *probably* right but not certain enough for the main file. It starts from the answers of the main file, `submission.csv` (the result of step 12 of the notebook), and applies two looser, general rules. Each rule treats every task that meets its conditions the same way. The code is the cell **"Step 13"** of the notebook, and the report describes it in question 1 (6), step 13.

Some background on steps 7-12 of the main pipeline, which both rules build on:

- **Rivals.** When a task's candidate programs produce different results, every result other than the current answer is a *rival*.
- **Description styles.** Step 7 sorts each description into one of two styles. *Short* descriptions are the original one-line MBPP sentences. *Exact* descriptions were rewritten by the organizers to say precisely what the function returns.
- **Evidence.** Each piece of evidence about a rival is a number from -1 (the current answer is right) to 1 (the rival is right). There are three main kinds:
  - the Qwen3.5-9B judge's comparison of the two results;
  - "plain programs": the share of Coder-7B programs, written by continuing a Python file, that return each result;
  - a reasoning pass.
- **Combining.** Each piece becomes log-odds `L = log(p / (1 - p))`, with `p = (1 + signal) / 2` clipped to [0.02, 0.98]. The pieces are summed, with the judge's kinds weighted 0.54. The rival replaces the answer when the sum reaches `log 3` (odds of 3:1).

### Rule 1: learn the authors' habits from the other tasks (short descriptions, experiment E409)

A short sentence often leaves open details such as the form of the result, the order, or 0- vs 1-based positions. The author's habits are visible in the 344 exact descriptions of the test set. Those exact descriptions lack their original short sentence, so two models write the missing halves:

1. **Qwen3-8B** writes an exact description for each solved train/dev task, given its reference code and tests. Twelve test descriptions (every 50th, with no answers) show the style. 119 of 134 are usable: they differ from the original, and the reference program runs in the sandbox.
2. **Qwen3.5-9B** turns each exact test description back into a plausible short sentence, with the 8 most similar solved pairs as examples. It drops any sentence that keeps more than 85% of the content words, which leaves 242. These short forms are used **only as examples for other tasks**. The task being answered is always given with its original description and never appears among its own examples.
3. **Close cases.** The rule considers only short descriptions that step 12 did not change, and only rivals that (a) the plain programs support and (b) still have at least a 10% chance once comparison and plain programs are combined. This gives 11 tasks with 21 rivals.
4. **Qwen3.5-9B** compares the two results again in reasoning mode, with 12 lines of the form `short sentence -> exact description` from the most similar other tasks. The prompt asks it to (1) say where the two results differ, (2) say how the authors settled that point in the examples, and (3) pick one. It runs once in each order, A/B and B/A.
5. **Decision.** The rival wins if the plain programs and this new look both support it and `[L(plain) + 0.54 * (L(comparison) + L(look))] * 3 / (1 + 2 * 0.54) >= log 6`. Compared with step 12, the quick comparison doesn't have to agree, but the threshold rises from 3:1 to 6:1.

On the labelled short descriptions plus a practice set, step 12 alone made 6 right changes and 1 wrong one. Adding rule 1 brought this to 12 right and 2 wrong. On the test set it changes one task:

| Task | Description asks for | `submission.csv` | `submission_second.csv` |
|---|---|---|---|
| MBPP/534 | search a string in a text "and also find the location" | `[0, 7, 19]` (start positions only) | `[["python", 0, 6], ["programming", 7, 18], ["language", 19, 27]]` (pattern, start, end) |

### Rule 2: distinct items with no stated order form a set (exact descriptions, experiment E420)

When grading, a Python `set` is shown sorted by the JSON text of its items, so "returns a set" and "returns a list in order of appearance" give different answers. An exact description that returns a list or tuple usually states the order. If it asks for *distinct* items and names no order, it more likely returns a set.

1. In step 9 the judge picks up to two of 37 general reading rules for each comparison. For exact descriptions, the rule "named order" gets a new text that says the above, plus one invented example.
2. The 22 exact-description tasks (37 rivals) for which step 9 picked that rule are compared again with the new text. The close ones (at least a 10% chance) get a new reasoning pass.
3. The evidence for each rival (the new verdict, the plain programs, the reverse check, and the new reasoning pass for close ones) is combined with the same weights and the same 3:1 threshold as step 12. The step 9b and yes/no checks of step 12 are applied as in the main file.

This changes one task:

| Task | Description asks for | `submission.csv` (3rd call) | `submission_second.csv` (3rd call) |
|---|---|---|---|
| MBPP/490 | pairs that also appear reversed, distinct, smaller number first | `[[8, 9], [10, 11]]` (order of appearance) | `[[10, 11], [8, 9]]` (set, sorted by text) |

### Why these two are not in the main file

Both changes rest mostly on a single kind of evidence, reasoning. For MBPP/534, the reasoning pass with examples picked the new answer both times, but step 11's reasoning without examples picked the old one all four times. For MBPP/490, the only difference is the order, and no labelled task returns a set, so there is nothing to check the rule against.

### Reproduce and check

- The notebook writes `submission.csv` and `submission_second.csv`. Follow method one in [REPRODUCE.md](REPRODUCE.md), which needs no GPU and uses the saved model answers. Both files come out byte-identical to `submissions/final/` (md5 `2a562d63018206dd7ab6283a3417700f` and `31c7fc414123343c2dedb6100afb8ef0`).
- `diff submissions/final/submission.csv submissions/final/submission_second.csv` shows the two rows above and nothing else.
- Development history: `EXPERIMENTS.md`, sections E409 and E420; scripts `experiments/outputs-47/e409/second99.py`, `experiments/outputs-47/v89nb/var89.py` and `experiments/outputs-47/e420/src420.py`.

The code, report and documents were written with the help of Claude (Anthropic).
