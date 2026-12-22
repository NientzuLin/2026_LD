# Perspective and blocking in *ziji* and *mình*

Rule-based analysis of long-distance reflexives in manually annotated trees. Python 3.12 or 3.14, standard library only.

## Commands

```sh
python reproduce.py
python reproduce.py --trace 4b 7b 9b 10a
python reproduce.py --trace HL2001_79 HL2001_fn18 CP2026_81
python check_handout.py
python run_tests.py
```

`reproduce.py` writes [results by reading](results/replication.md) and [rule traces](results/predictions.json). The `--trace` option prints selected examples without writing files.

```sh
python main.py
python main.py --model M4 --id CP2026_9a CP2026_11b CP2026_16b
python main.py --model M4 --profile COLE2006
python main.py --ablate
```

## Development data

| Subset | Examples | M3 | M4 main | M4 alt |
|---|---:|---:|---:|---:|
| Handout (1) to (10) | 19 | 37/42 | 42/42 | 42/42 |
| Mandarin and Vietnamese | 94 | 151/181 | 178/181 | 176/181 |
| All four languages | 118 | 166/211 | 208/211 | 206/211 |

Each score counts matches per labeled reading. The subsets overlap. The independent speaker pronoun `sp` is scored separately from the 42 handout readings.

| Gold | Matching predictions |
|---|---|
| `ok` | ACCEPTED |
| `*`, `#` | REJECTED |
| `?`, `??` | MARGINAL |
| `?*` | MARGINAL or REJECTED |
| `%` | CONTEXT_DEPENDENT or MARGINAL |

Missing and undetermined readings count toward the totals above. Precision, recall and F1 use covered readings only, with `ok` as the positive class. Unlabeled candidates are excluded.

## Files

| Path | Contents |
|---|---|
| `data/inputs.json`, `data/gold.json` | Annotated trees and judgments, built by `data/build_data.py` |
| `data/handout.json`, `data/probes.json` | Handout examples and diagnostic items |
| `src/tree.py`, `src/features.py`, `src/kb.py` | Tree relations, features and lexicon |
| `src/models.py`, `src/profiles.py`, `src/rules.py` | Models, language profiles and rule sources |
| `src/predictor.py`, `src/evaluator.py` | Candidate predictions and scoring |
| `src/semantics.py` | Unscored predicate sketches |
| [CHECK.md](CHECK.md) | 中文例句與判讀 |
| [metrics.txt](results/metrics.txt), [ablation.txt](results/ablation.txt) | Model scores and rule ablations |

## Sources

* Huang, C.-T. J. and C.-S. L. Liu (2001). Logophoricity, attitudes, and ziji at the interface. Example numbers follow the manuscript.
* Chou, C.-T. T. and T. Phan (2025). [Vietnamese mình: Attitudes, empathy and the blocking effect](https://doi.org/10.1075/lali.00250.cho). *Language and Linguistics* 27(1), pp. 1 to 52. The record prefix `CP2026` uses the issue year.
