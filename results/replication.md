# Perspective and blocking in *ziji* and *mình*

## Development data

19 examples, 42 labeled readings.

* M3 matches 37/42.
* M4 main matches 42/42.
* M4 alt matches 42/42.

## Five contrasts from Table 4

| Example | Reading i | M3 | M4 main | M4 alt |
|---|---|---|---|---|
| 6a | Zhangsan | REJECTED | ACCEPTED | ACCEPTED |
| 7b | Nguyên | REJECTED | ACCEPTED | ACCEPTED |
| 8b | Tân | REJECTED | ACCEPTED | ACCEPTED |
| 9b | Nguyên | REJECTED | CONTEXT_DEPENDENT | CONTEXT_DEPENDENT |
| 10a | Nguyên | REJECTED | ACCEPTED | ACCEPTED |

## All scored handout readings

| Example | Record | Index | Candidate | Gold | M3 | M4 main | M4 alt |
|---|---|---|---|---|---|---|---|
| 1a | HL2001_3a | i | Zhangsan | ok | ACCEPTED | ACCEPTED | ACCEPTED |
| 1a | HL2001_3a | j | Lisi | ok | ACCEPTED | ACCEPTED | ACCEPTED |
| 1b | CP2026_2 | i | Nguyên | ok | ACCEPTED | ACCEPTED | ACCEPTED |
| 1b | CP2026_2 | j | Tân | ok | ACCEPTED | ACCEPTED | ACCEPTED |
| 2a | HL2001_3b | i | Zhangsan | ok | ACCEPTED | ACCEPTED | ACCEPTED |
| 2a | HL2001_3b | j | Lisi | * | REJECTED | REJECTED | REJECTED |
| 2b | CP2026_4a | i | Ginny | ok | ACCEPTED | ACCEPTED | ACCEPTED |
| 2b | CP2026_4a | j | Luna | * | REJECTED | REJECTED | REJECTED |
| 2b | CP2026_4a | k | Mai | ok | ACCEPTED | ACCEPTED | ACCEPTED |
| 3a | CP2026_5 | i | mẹ của Ginny | ok | ACCEPTED | ACCEPTED | ACCEPTED |
| 3a | CP2026_5 | j | Ginny | * | REJECTED | REJECTED | REJECTED |
| 3a | CP2026_5 | k | Luna | * | REJECTED | REJECTED | REJECTED |
| 3b | CP2026_6a | i | Nam | ok | ACCEPTED | ACCEPTED | ACCEPTED |
| 4a | HL2001_3d | i | Zhangsan | * | REJECTED | REJECTED | REJECTED |
| 4a | HL2001_3d | j | ni | ok | ACCEPTED | ACCEPTED | ACCEPTED |
| 4b | CP2026_9a | i | Nguyên | * | REJECTED | REJECTED | REJECTED |
| 4b | CP2026_9a | j | tao | ok | ACCEPTED | ACCEPTED | ACCEPTED |
| 5 | CP2026_14 | i | John | * | REJECTED | REJECTED | REJECTED |
| 5 | CP2026_14 | j | tao | ok | ACCEPTED | ACCEPTED | ACCEPTED |
| 5 | CP2026_14 | k | Nguyên | ok | ACCEPTED | ACCEPTED | ACCEPTED |
| 6a | HL2001_3c | i | Zhangsan | ok | REJECTED | ACCEPTED | ACCEPTED |
| 6b | CP2026_8a | i | Ginny | * | REJECTED | REJECTED | REJECTED |
| 7a | CP2026_12b | i | Akiu | * | REJECTED | REJECTED | REJECTED |
| 7a | CP2026_12b | j | wo | * | REJECTED | REJECTED | REJECTED |
| 7a | CP2026_12b | k | Bier | ok | ACCEPTED | ACCEPTED | ACCEPTED |
| 7b | CP2026_11b | i | Nguyên | ok | REJECTED | ACCEPTED | ACCEPTED |
| 7b | CP2026_11b | j | tao | * | REJECTED | REJECTED | REJECTED |
| 7b | CP2026_11b | k | Bình | ok | ACCEPTED | ACCEPTED | ACCEPTED |
| 8a | CP2026_69a | i | Akiu | * | REJECTED | REJECTED | REJECTED |
| 8a | CP2026_69a | j | ta | ok | ACCEPTED | ACCEPTED | ACCEPTED |
| 8b | CP2026_69b | i | Tân | ok | REJECTED | ACCEPTED | ACCEPTED |
| 8b | CP2026_69b | j | anh ấy | ok | ACCEPTED | ACCEPTED | ACCEPTED |
| 9a | CP2026_15b | i | Akiu | * | REJECTED | REJECTED | REJECTED |
| 9a | CP2026_15b | j | wo de mama | ok | ACCEPTED | ACCEPTED | ACCEPTED |
| 9a | CP2026_15b | k | wo | * | REJECTED | REJECTED | REJECTED |
| 9b | CP2026_16b | i | Nguyên | % | REJECTED | CONTEXT_DEPENDENT | CONTEXT_DEPENDENT |
| 9b | CP2026_16b | j | mẹ của tao | ok | ACCEPTED | ACCEPTED | ACCEPTED |
| 9b | CP2026_16b | k | tao | * | REJECTED | REJECTED | REJECTED |
| 10a | CP2026_59 | i | Nguyên | ok | REJECTED | ACCEPTED | ACCEPTED |
| 10a | CP2026_59 | j | tao | ok | ACCEPTED | ACCEPTED | ACCEPTED |
| 10b | CP2026_67 | i | Lisi | * | REJECTED | REJECTED | REJECTED |
| 10b | CP2026_67 | j | wo | ok | ACCEPTED | ACCEPTED | ACCEPTED |

## Unlabeled candidates (M4 main)

| Example | Candidate | Status |
|---|---|---|
| 1b | sp (pronominal speaker) | ACCEPTED |
| 2b | sp (pronominal speaker) | ACCEPTED |
| 3a | sp (pronominal speaker) | ACCEPTED |
| 3b | Nguyên | ACCEPTED |
| 3b | sp (pronominal speaker) | ACCEPTED |
| 4b | sp (pronominal speaker) | REJECTED |
| 5 | sp (pronominal speaker) | REJECTED |
| 6a | jiaoao | REJECTED |
| 6b | bức thư | ACCEPTED |
| 6b | sp (pronominal speaker) | ACCEPTED |
| 7b | sp (pronominal speaker) | REJECTED |
| 8b | sp (pronominal speaker) | ACCEPTED |
| 9b | sp (pronominal speaker) | REJECTED |
| 10a | sp (pronominal speaker) | REJECTED |

## Speaker reference

Three indexed readings overlap with the handout. Four independent `sp` readings are scored separately.

| Example | Candidate | C&P §4.5.1 | Expected | v3 | v4 | v4.1 |
|---|---|---|---|---|---|---|
| Control | sp | (81) | ACCEPTED | ACCEPTED | ACCEPTED | ACCEPTED |
| 7b | j | (11b) | REJECTED | REJECTED | REJECTED | REJECTED |
| 7b | sp | (82a) | REJECTED | ACCEPTED | REJECTED | REJECTED |
| 9b | k | (16b) | REJECTED | REJECTED | REJECTED | REJECTED |
| 9b | sp | (16b) discussed at (82b) | REJECTED | ACCEPTED | REJECTED | REJECTED |
| 4b | j | (83) | ACCEPTED | ACCEPTED | ACCEPTED | ACCEPTED |
| 4b | sp | (83), pronoun only | REJECTED | ACCEPTED | REJECTED | REJECTED |

Speaker checks (M4 main) | v3 4/7 | v4 7/7 | v4.1 7/7

Example (9b) uses the future marker in C&P (16b), discussed under (82).

### Register effects on `sp`

| Item | Changed candidate | v3 | v4 and v4.1 | Bound tao reading in v4.1 |
|---|---|---|---|---|
| 4b | sp | ACCEPTED | REJECTED | j ACCEPTED |
| 5 | sp | ACCEPTED | REJECTED | j ACCEPTED |
| 7b | sp | ACCEPTED | REJECTED | j REJECTED |
| 9b | sp | ACCEPTED | REJECTED | k REJECTED |
| 10a | sp | ACCEPTED | REJECTED | j ACCEPTED |

## Register and de se (C&P (84), (85))

The target is the embedded *mình* in the *nghĩ* variant.

| Source | Matrix DP | de se | v4 sp | v4.1 sp | v4.1 bound i |
|---|---|---|---|---|---|
| (84) | mình | False | REJECTED | ACCEPTED | REJECTED |
| (85) | tao | False | REJECTED | REJECTED | REJECTED |
| (85) | tao | True | REJECTED | REJECTED | ACCEPTED |

## Mandarin diagnostics (unscored in the handout)

| H&L record | Target | Gold | v4 main | v4.1 main | v4.1 alt |
|---|---|---|---|---|---|
| HL2001_11b | i | ? | MARGINAL | MARGINAL | ACCEPTED |
| HL2001_11c | i | ? | MARGINAL | MARGINAL | ACCEPTED |
| HL2001_73b | i | ?? | REJECTED | REJECTED | REJECTED |
| HL2001_74b | i | ?? | REJECTED | REJECTED | REJECTED |
| HL2001_75b | i | ?? | REJECTED | REJECTED | REJECTED |
| HL2001_79 | i | * | UNDETERMINED | REJECTED | REJECTED |
| HL2001_fn18 | i | ok | ACCEPTED | ACCEPTED | ACCEPTED |

## Topic and deixis manipulations

| Test | M4 main for i |
|---|---|
| (4b), original | REJECTED |
| (4b), only topic = i added | ACCEPTED |
| (10a), preceding question retained but topic annotation removed | REJECTED |
| (10a), original | ACCEPTED |
| (8b), original | ACCEPTED |
| (8b), add deictic competitors to the Vietnamese check | REJECTED |
