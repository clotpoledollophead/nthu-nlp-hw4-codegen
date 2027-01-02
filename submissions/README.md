# Submissions

Every leaderboard-style CSV of the project, one file per system version. Public scores and dates come from the overview tables of [EXPERIMENTS.md](../EXPERIMENTS.md); `—` means the table has no score for it. Each CSV has the header `task_id,outputs` and 600 rows.

## final/

The two files ticked as final submissions on Kaggle (the private score is the better of the two).

| File | What | Public | md5 |
|---|---|---:|---|
| [submission.csv](final/submission.csv) | version 101, step 12 of the notebook (main file) | 0.9650 | `2a562d63018206dd7ab6283a3417700f` |
| [submission_second.csv](final/submission_second.csv) | version 101 + step 13 (two looser rules); differs from `submission.csv` only in MBPP/490 and MBPP/534. See [../README.md](../README.md#how-submission_secondcsv-was-built) | 0.9650 | `31c7fc414123343c2dedb6100afb8ef0` |

## versions/

`vNNN.csv` is version NNN (zero-padded so the files sort). Letters and suffixes are variants of that version named as in the log. Version 101 is `final/submission.csv`. Version 83 was removed: it was built with the help of public scores.

| File | Date | Public | Note |
|---|---|---:|---|
| [v001.csv](versions/v001.csv) | 2026-12-01 | 0.8300 |  |
| [v002.csv](versions/v002.csv) | 2026-12-01 | 0.8300 |  |
| [v003.csv](versions/v003.csv) | 2026-12-01 | 0.8500 |  |
| [v004.csv](versions/v004.csv) | 2026-12-01 | 0.8500 |  |
| [v005.csv](versions/v005.csv) | 2026-12-01 | 0.8450 |  |
| [v006.csv](versions/v006.csv) | 2026-12-01 | — |  |
| [v007.csv](versions/v007.csv) | 2026-12-02 | — |  |
| [v008.csv](versions/v008.csv) | 2026-12-02 | 0.8000 |  |
| [v009.csv](versions/v009.csv) | 2026-12-02 | 0.8100 |  |
| [v010.csv](versions/v010.csv) | 2026-12-02 | — |  |
| [v011.csv](versions/v011.csv) | 2026-12-02 | 0.8300 |  |
| [v020.csv](versions/v020.csv) | 2026-12-02 | not submitted |  |
| [v021.csv](versions/v021.csv) | 2026-12-03 | 0.8950 |  |
| [v022.csv](versions/v022.csv) | 2026-12-03 | 0.8700 |  |
| [v023.csv](versions/v023.csv) | 2026-12-04 | 0.8800 |  |
| [v024.csv](versions/v024.csv) | 2026-12-06 | 0.8850 |  |
| [v024-offline.csv](versions/v024-offline.csv) |  | — | offline rebuild of v024 |
| [v025a.csv](versions/v025a.csv) | 2026-12-06 | 0.8950 |  |
| [v025b.csv](versions/v025b.csv) | 2026-12-06 | 0.8950 |  |
| [v026.csv](versions/v026.csv) | 2026-12-06 | 0.8650 |  |
| [v027.csv](versions/v027.csv) | 2026-12-06 | not submitted |  |
| [v028.csv](versions/v028.csv) | 2026-12-06 | 0.8650 |  |
| [v031.csv](versions/v031.csv) | 2026-12-21 | 0.9150 |  |
| [v032.csv](versions/v032.csv) |  | — |  |
| [v033.csv](versions/v033.csv) | 2026-12-21 | 0.9100 |  |
| [v036.csv](versions/v036.csv) |  | — |  |
| [v037.csv](versions/v037.csv) |  | — |  |
| [v038.csv](versions/v038.csv) |  | — |  |
| [v045.csv](versions/v045.csv) | 2026-12-21 | 0.9200 | hand-written rules or reworded descriptions; not allowed as a final |
| [v047.csv](versions/v047.csv) | 2026-12-21 | 0.9300 | hand-written rules or reworded descriptions; not allowed as a final |
| [v048.csv](versions/v048.csv) | 2026-12-21 | 0.9300 | hand-written rules or reworded descriptions; not allowed as a final |
| [v049.csv](versions/v049.csv) |  | — | hand-written rules or reworded descriptions; not allowed as a final |
| [v050.csv](versions/v050.csv) |  | — | hand-written rules or reworded descriptions; not allowed as a final |
| [v051.csv](versions/v051.csv) |  | — | hand-written rules or reworded descriptions; not allowed as a final |
| [v052.csv](versions/v052.csv) | 2026-12-22 | 0.9300 | hand-written rules or reworded descriptions; not allowed as a final |
| [v054.csv](versions/v054.csv) |  | — | hand-written rules or reworded descriptions; not allowed as a final |
| [v054h.csv](versions/v054h.csv) |  | — | hand-written rules or reworded descriptions; not allowed as a final |
| [v055.csv](versions/v055.csv) |  | — | hand-written rules or reworded descriptions; not allowed as a final |
| [v056.csv](versions/v056.csv) |  | — | hand-written rules or reworded descriptions; not allowed as a final |
| [v057.csv](versions/v057.csv) |  | — | hand-written rules or reworded descriptions; not allowed as a final |
| [v058.csv](versions/v058.csv) |  | — | hand-written rules or reworded descriptions; not allowed as a final |
| [v058b.csv](versions/v058b.csv) | 2026-12-22 | 0.9450 | hand-written rules or reworded descriptions; not allowed as a final |
| [v059.csv](versions/v059.csv) |  | — | hand-written rules or reworded descriptions; not allowed as a final |
| [v060.csv](versions/v060.csv) |  | — | hand-written rules or reworded descriptions; not allowed as a final |
| [v061.csv](versions/v061.csv) | 2026-12-22 | 0.9500 | hand-written rules or reworded descriptions; not allowed as a final |
| [v062.csv](versions/v062.csv) |  | — | hand-written rules or reworded descriptions; not allowed as a final |
| [v063.csv](versions/v063.csv) |  | — | hand-written rules or reworded descriptions; not allowed as a final |
| [v064.csv](versions/v064.csv) |  | — | hand-written rules or reworded descriptions; not allowed as a final |
| [v065.csv](versions/v065.csv) |  | — | hand-written rules or reworded descriptions; not allowed as a final |
| [v069.csv](versions/v069.csv) | 2026-12-23 | 0.9550 | hand-written rules or reworded descriptions; not allowed as a final |
| [v070.csv](versions/v070.csv) | 2026-12-23 | not submitted | hand-written rules or reworded descriptions; not allowed as a final |
| [v071.csv](versions/v071.csv) | 2026-12-23 | not submitted | hand-written rules or reworded descriptions; not allowed as a final |
| [v072.csv](versions/v072.csv) | 2026-12-23 | not submitted | hand-written rules or reworded descriptions; not allowed as a final |
| [v073.csv](versions/v073.csv) | 2026-12-23 | not submitted | hand-written rules or reworded descriptions; not allowed as a final |
| [v073-nocheck.csv](versions/v073-nocheck.csv) |  | — | v073 without the last check; hand-written rules or reworded descriptions; not allowed as a final |
| [v074.csv](versions/v074.csv) | 2026-12-23 | not submitted | hand-written rules or reworded descriptions; not allowed as a final |
| [v076.csv](versions/v076.csv) | 2026-12-23 | not submitted | hand-written rules or reworded descriptions; not allowed as a final |
| [v077.csv](versions/v077.csv) | 2026-12-23 | 0.9700 | hand-written rules or reworded descriptions; not allowed as a final |
| [v078.csv](versions/v078.csv) | 2026-12-23 | not submitted | hand-written rules or reworded descriptions; not allowed as a final |
| [v079.csv](versions/v079.csv) | 2026-12-23 | not submitted | hand-written rules or reworded descriptions; not allowed as a final |
| [v080.csv](versions/v080.csv) | 2026-12-23 | 0.9700 | hand-written rules or reworded descriptions; not allowed as a final |
| [v081.csv](versions/v081.csv) |  | — | hand-written rules or reworded descriptions; not allowed as a final |
| [v084.csv](versions/v084.csv) |  | — | hand-written rules or reworded descriptions; not allowed as a final |
| [v085.csv](versions/v085.csv) |  | — | hand-written rules or reworded descriptions; not allowed as a final |
| [v086.csv](versions/v086.csv) |  | — | hand-written rules or reworded descriptions; not allowed as a final |
| [v087.csv](versions/v087.csv) | 2026-12-23 | 0.9300 | follows all rules |
| [v088.csv](versions/v088.csv) | 2026-12-23 | not submitted | follows all rules |
| [v089.csv](versions/v089.csv) | 2026-12-24 | 0.9500 | follows all rules |
| [v090.csv](versions/v090.csv) |  | — | follows all rules |
| [v091.csv](versions/v091.csv) | 2026-12-24 | 0.9500 | follows all rules |
| [v092.csv](versions/v092.csv) | 2026-12-24 | 0.9500 | follows all rules |
| [v094.csv](versions/v094.csv) | 2026-12-25 | 0.9550 | follows all rules |
| [v095.csv](versions/v095.csv) | 2026-12-25 | 0.9550 | follows all rules |
| [v096.csv](versions/v096.csv) | 2026-12-25 | not submitted | follows all rules |
| [v097.csv](versions/v097.csv) | 2026-12-25 | not submitted | follows all rules |
| [v098.csv](versions/v098.csv) | 2026-12-25 | 0.9600 | follows all rules |
| [v099.csv](versions/v099.csv) | 2026-12-25 | not submitted | follows all rules |
| [v100.csv](versions/v100.csv) | 2026-12-25 | not submitted | follows all rules |

## variants/

Voting variants built on the answers of version 21 during the experiments after it; search EXPERIMENTS.md for the file name to find the experiment. None was a final submission.

| File |
|---|
| [submission-29a.csv](variants/submission-29a.csv) |
| [submission-29b.csv](variants/submission-29b.csv) |
| [submission-42f.csv](variants/submission-42f.csv) |
| [submission-44f.csv](variants/submission-44f.csv) |
| [submission-53a.csv](variants/submission-53a.csv) |
| [submission-53b.csv](variants/submission-53b.csv) |
| [submission-53c.csv](variants/submission-53c.csv) |
| [submission-53d.csv](variants/submission-53d.csv) |
| [submission-53e.csv](variants/submission-53e.csv) |
| [submission-53f.csv](variants/submission-53f.csv) |
| [submission-53g.csv](variants/submission-53g.csv) |
| [submission-53h.csv](variants/submission-53h.csv) |
| [submission-53i.csv](variants/submission-53i.csv) |
| [submission-53j.csv](variants/submission-53j.csv) |
