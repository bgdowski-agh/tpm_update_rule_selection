# Paper 1 — generated tables

Sources: final_main, final_delta. All rows deduplicated on the resume key.

## Scale of the study

- 11680 configurations over 259 parameter points, 11,680,000 reconciliations in total
- (K,N) pairs: (5,4), (5,5), (5,13), (5,34), (5,89), (7,4), (9,4), (11,4)
- L: 2, 4, 6 | QBER: 3, 5, 7 | R: 1000

## Rescored tallies (own-best-adversary vs best fixed rule)

### attacker=naive, R=1000

| scheme | wins vs {heb,rw} | wins vs {heb,rw,aheb} | median gain (pp) |
|---|---|---|---|
| pub | 0/139 | 0/139 | nan |
| key | 122/139 | 89/139 | 4.53 |
| state_sigma | 119/139 | 63/139 | 1.48 |
| legacy_rows | 1/139 | 0/139 | nan |
| legacy_matrix | 0/139 | 0/139 | nan |

### attacker=geometric, R=1000

| scheme | wins vs {heb,rw} | wins vs {heb,rw,aheb} | median gain (pp) |
|---|---|---|---|
| pub | 0/139 | 0/139 | nan |
| key | 139/139 | 139/139 | 18.39 |
| state_sigma | 116/139 | 116/139 | 9.93 |
| legacy_rows | 0/139 | 0/139 | nan |
| legacy_matrix | 0/139 | 0/139 | nan |

## Which fixed rule a defender should actually choose

| attacker | R | anti-Hebbian | random walk | Hebbian | points |
|---|---|---|---|---|---|
| naive | 1000 | 76 | 54 | 9 | 139 |
| geometric | 1000 | 21 | 9 | 109 | 139 |

## delta: cost or security? (SEL-STATE-W margin sweep)

| qber | margin | configs | points | mean delta % | mean steps | mean overlap % | sig. vs m=0 | mean sync % | sig. vs m=0 |
|---|---|---|---|---|---|---|---|---|---|
| 3 | 0 | 316 | 79 | 29.53 | 1601 | 20.13 | -- | 68.94 | -- |
| 3 | 2 | 316 | 79 | 16.24 | 1098 | 20.2 | 61/79 | 71.69 | 69/79 |
| 3 | 4 | 316 | 79 | 4.79 | 621 | 20.77 | 59/79 | 72.65 | 72/79 |
| 3 | 8 | 316 | 79 | 0.38 | 347 | 20.95 | 64/79 | 72.96 | 73/79 |
| 5 | 0 | 312 | 78 | 30.57 | 2114 | 20.81 | -- | 68.95 | -- |
| 5 | 2 | 312 | 78 | 17.34 | 1483 | 20.86 | 53/78 | 72.05 | 66/78 |
| 5 | 4 | 312 | 78 | 5.15 | 809 | 21.52 | 58/78 | 73.08 | 67/78 |
| 5 | 8 | 312 | 78 | 0.37 | 435 | 21.74 | 61/78 | 73.43 | 71/78 |
| 7 | 0 | 312 | 78 | 30.82 | 2796 | 21.11 | -- | 68.98 | -- |
| 7 | 2 | 312 | 78 | 17.63 | 1696 | 21.07 | 54/78 | 72.17 | 66/78 |
| 7 | 4 | 312 | 78 | 5.33 | 914 | 21.68 | 56/78 | 73.21 | 68/78 |
| 7 | 8 | 312 | 78 | 0.38 | 512 | 21.94 | 64/78 | 73.6 | 72/78 |

## Geometric attacker vs passive, matched pairs (e4 + x4 + x5)

| qber | matched pairs | mean gain (pp) | max overlap % | max full-key recovery % |
|---|---|---|---|---|
| 3 | 940 | 9.04 | 64.58 | 6.3 |
| 5 | 920 | 10.8 | 72.35 | 10.4 |
| 7 | 920 | 11.66 | 78.9 | 13.0 |

### Geometric gain by victim scheme (best adversary)

| victim scheme | parameter points | mean gain, overlap (pp) | gap to row above (pp) | mean gain, sync (pp) | gap to row above (pp) |
|---|---|---|---|---|---|
| legacy_rows | 139 | 26.75 | -- | 11.71 | 0.44 $\pm$ 0.14 |
| rw | 139 | 25.12 | 1.63 $\pm$ 0.77 | 12.15 | -- |
| aheb | 139 | 25.05 | 0.07 $\pm$ 0.57 | 10.01 | 0.96 $\pm$ 0.5 |
| pub | 139 | 25.0 | 0.05 $\pm$ 1.27 | 10.97 | 0.45 $\pm$ 0.23 |
| legacy_matrix | 139 | 23.89 | 1.11 $\pm$ 1.03 | 11.42 | 0.29 $\pm$ 0.13 |
| heb | 139 | 16.28 | 7.61 $\pm$ 0.69 | 8.34 | 1.67 $\pm$ 0.43 |
| state_sigma | 139 | 12.6 | 3.68 $\pm$ 0.95 | 6.71 | 1.63 $\pm$ 0.51 |
| key | 139 | 3.69 | 8.9 $\pm$ 0.81 | 2.22 | 4.49 $\pm$ 0.36 |

## Metric floors, censoring and viability

| L | chance overlap % | published distance metric, non-learning attacker % |
|---|---|---|
| 2 | 20.0 | 72.55 |
| 4 | 11.11 | 69.55 |
| 6 | 7.69 | 67.9 |

- configurations with at least one censored run: 2033 (36.56% of 5560)
- configurations where every run hit the cap: 13

## SEL-KEY seed economics (one pool bit per iteration)

| M | configs | mean steps | key bits (K*N*log2(2L+1)) | bits spent per key bit |
|---|---|---|---|---|
| M=1 | 268 | 408 | 250 | 1.63 |
| M=L | 288 | 42 | 319 | 0.13 |

## Full key recovery, and sub-chance attackers

- passive configurations with non-zero full-key recovery: 195 of 2780 (max 1.4%); of these, 2 have SEL-KEY victims
- configurations where the attacker ends more than 3 pp BELOW the chance floor: 156; of those, 156 have the attacker committed to a rule opposed to the victim's

## Schemes vs a single fixed rule chosen once (Reading B test)

### attacker=naive, R=1000

| scheme | vs Hebbian | vs random walk | vs anti-Hebbian | vs per-point best |
|---|---|---|---|---|
| pub | 5/139 | 0/139 | 4/139 | 0/139 |
| key | 139/139 | 122/139 | 106/139 | 89/139 |
| state_sigma | 133/139 | 122/139 | 75/139 | 63/139 |
| legacy_rows | 50/139 | 1/139 | 3/139 | 0/139 |
| legacy_matrix | 68/139 | 0/139 | 41/139 | 0/139 |

### attacker=geometric, R=1000

| scheme | vs Hebbian | vs random walk | vs anti-Hebbian | vs per-point best |
|---|---|---|---|---|
| pub | 0/139 | 5/139 | 18/139 | 0/139 |
| key | 139/139 | 139/139 | 139/139 | 139/139 |
| state_sigma | 116/139 | 139/139 | 139/139 | 116/139 |
| legacy_rows | 0/139 | 2/139 | 17/139 | 0/139 |
| legacy_matrix | 0/139 | 19/139 | 52/139 | 0/139 |

## Per-point tables (format of Appl. Sci. 2025, 15, 7958)


**Table 1.** Scenario 1--K = 5, N = 4, L = 2, M = 1, QBER = 3, R = 1000.

| Update Rules | Victims' Updates | Attacker's Overlap (%) | Boundary (%) |
|---|---|---|---|
| all parties: hebbian | 11.06 ± 0.61 | 27.41 ± 0.74 | 61.91 $\pm$ 0.60 |
| all parties: random walk | 19.51 ± 1.11 | 28.31 ± 0.78 | 45.61 $\pm$ 0.88 |
| all parties: anti-hebbian | 62.30 ± 3.76 | 32.79 ± 0.79 | 20.25 $\pm$ 0.49 |
| victims: dynamic_rows, attacker: hebbian | 14.16 ± 0.76 | 22.66 ± 0.66 | 52.30 $\pm$ 0.78 |
| victims: dynamic_rows, attacker: random walk | 14.34 ± 0.75 | 22.69 ± 0.66 | 52.02 $\pm$ 0.76 |
| victims: dynamic_rows, attacker: anti-hebbian | 14.07 ± 0.77 | 17.41 ± 0.53 | 52.33 $\pm$ 0.77 |
| victims: dynamic_rows, attacker: dynamic_rows | 13.52 ± 0.73 | 29.59 ± 0.78 | 52.12 $\pm$ 0.77 |
| victims: dynamic_matrix, attacker: hebbian | 14.37 ± 0.75 | 23.26 ± 0.69 | 53.20 $\pm$ 0.82 |
| victims: dynamic_matrix, attacker: random walk | 14.04 ± 0.73 | 22.36 ± 0.66 | 53.11 $\pm$ 0.83 |
| victims: dynamic_matrix, attacker: anti-hebbian | 14.24 ± 0.81 | 17.14 ± 0.55 | 53.95 $\pm$ 0.81 |
| victims: dynamic_matrix, attacker: dynamic_matrix | 14.27 ± 0.76 | 28.11 ± 0.81 | 53.41 $\pm$ 0.82 |
| victims: SEL-PUB, attacker: SEL-PUB | 13.84 ± 0.74 | 29.45 ± 0.84 | 52.66 $\pm$ 0.77 |
| victims: SEL-KEY, attacker: hebbian | 13.91 ± 0.79 | 23.41 ± 0.68 | 53.89 $\pm$ 0.81 |
| victims: SEL-KEY, attacker: random walk | 13.11 ± 0.71 | 22.09 ± 0.65 | 54.36 $\pm$ 0.83 |
| victims: SEL-KEY, attacker: anti-hebbian | 13.51 ± 0.75 | 16.59 ± 0.54 | 54.73 $\pm$ 0.80 |
| victims: SEL-KEY, attacker: random rule | 13.75 ± 0.77 | 22.81 ± 0.64 | 53.92 $\pm$ 0.81 |
| victims: SEL-STATE-$sigma$, attacker: hebbian | 16.93 ± 0.95 | 20.18 ± 0.62 | 46.12 $\pm$ 0.92 |
| victims: SEL-STATE-$sigma$, attacker: random walk | 17.97 ± 0.99 | 27.77 ± 0.74 | 46.04 $\pm$ 0.95 |
| victims: SEL-STATE-$sigma$, attacker: anti-hebbian | 18.03 ± 1.00 | 20.07 ± 0.60 | 46.30 $\pm$ 0.90 |
| victims: SEL-STATE-$sigma$, attacker: SEL-STATE-$sigma$ | 17.87 ± 1.04 | 26.56 ± 0.71 | 46.63 $\pm$ 0.92 |

**Table 2.** Scenario 1--K = 5, N = 4, L = 2, M = 2, QBER = 3, R = 1000.

| Update Rules | Victims' Updates | Attacker's Overlap (%) | Boundary (%) |
|---|---|---|---|
| all parties: hebbian | 7.50 ± 0.43 | 29.70 ± 0.82 | 65.53 $\pm$ 0.62 |
| all parties: random walk | 10.07 ± 0.60 | 30.49 ± 0.89 | 53.15 $\pm$ 0.88 |
| all parties: anti-hebbian | 16.14 ± 0.86 | 30.38 ± 0.83 | 36.15 $\pm$ 0.56 |
| victims: dynamic_rows, attacker: hebbian | 9.68 ± 0.53 | 22.07 ± 0.68 | 54.02 $\pm$ 0.87 |
| victims: dynamic_rows, attacker: random walk | 9.89 ± 0.56 | 29.89 ± 0.83 | 53.70 $\pm$ 0.88 |
| victims: dynamic_rows, attacker: anti-hebbian | 9.70 ± 0.53 | 21.34 ± 0.66 | 53.80 $\pm$ 0.87 |
| victims: dynamic_rows, attacker: dynamic_rows | 10.06 ± 0.58 | 30.65 ± 0.90 | 53.61 $\pm$ 0.88 |
| victims: dynamic_matrix, attacker: hebbian | 10.17 ± 0.54 | 21.51 ± 0.68 | 53.20 $\pm$ 0.89 |
| victims: dynamic_matrix, attacker: random walk | 9.47 ± 0.52 | 30.13 ± 0.86 | 53.49 $\pm$ 0.83 |
| victims: dynamic_matrix, attacker: anti-hebbian | 9.99 ± 0.54 | 21.94 ± 0.69 | 53.15 $\pm$ 0.92 |
| victims: dynamic_matrix, attacker: dynamic_matrix | 10.28 ± 0.59 | 31.01 ± 0.85 | 53.18 $\pm$ 0.89 |
| victims: SEL-PUB, attacker: SEL-PUB | 8.83 ± 0.47 | 31.45 ± 0.88 | 58.59 $\pm$ 0.75 |
| victims: SEL-KEY, attacker: hebbian | 8.27 ± 0.45 | 25.05 ± 0.75 | 60.10 $\pm$ 0.81 |
| victims: SEL-KEY, attacker: random walk | 8.84 ± 0.49 | 23.40 ± 0.81 | 59.70 $\pm$ 0.78 |
| victims: SEL-KEY, attacker: anti-hebbian | 8.49 ± 0.49 | 18.28 ± 0.59 | 60.04 $\pm$ 0.80 |
| victims: SEL-KEY, attacker: random rule | 8.79 ± 0.50 | 24.31 ± 0.69 | 60.15 $\pm$ 0.78 |
| victims: SEL-STATE-$sigma$, attacker: hebbian | 9.29 ± 0.55 | 21.76 ± 0.68 | 53.60 $\pm$ 0.87 |
| victims: SEL-STATE-$sigma$, attacker: random walk | 9.92 ± 0.57 | 30.27 ± 0.85 | 54.82 $\pm$ 0.88 |
| victims: SEL-STATE-$sigma$, attacker: anti-hebbian | 10.21 ± 0.56 | 21.07 ± 0.66 | 54.21 $\pm$ 0.91 |
| victims: SEL-STATE-$sigma$, attacker: SEL-STATE-$sigma$ | 9.84 ± 0.55 | 28.41 ± 0.78 | 54.05 $\pm$ 0.88 |

**Table 3.** Scenario 1--K = 9, N = 4, L = 4, M = 1, QBER = 7, R = 1000.

| Update Rules | Victims' Updates | Attacker's Overlap (%) | Boundary (%) |
|---|---|---|---|
| all parties: hebbian | 487.42 ± 41.57 | 25.36 ± 0.51 | 57.27 $\pm$ 0.34 |
| all parties: random walk | 335.95 ± 10.20 | 19.32 ± 0.46 | 29.67 $\pm$ 0.70 |
| all parties: anti-hebbian | n/a | 30.83 ± 0.54 | 0.08 $\pm$ 0.03 |
| victims: dynamic_rows, attacker: hebbian | 138.91 ± 3.28 | 19.63 ± 0.46 | 53.83 $\pm$ 0.48 |
| victims: dynamic_rows, attacker: random walk | 138.41 ± 3.47 | 12.30 ± 0.39 | 54.19 $\pm$ 0.47 |
| victims: dynamic_rows, attacker: anti-hebbian | 139.16 ± 3.45 | 4.27 ± 0.20 | 54.20 $\pm$ 0.48 |
| victims: dynamic_rows, attacker: dynamic_rows | 136.21 ± 3.21 | 39.62 ± 0.78 | 54.27 $\pm$ 0.48 |
| victims: dynamic_matrix, attacker: hebbian | 256.07 ± 10.07 | 18.00 ± 0.46 | 44.21 $\pm$ 0.66 |
| victims: dynamic_matrix, attacker: random walk | 249.75 ± 9.58 | 13.76 ± 0.42 | 44.32 $\pm$ 0.67 |
| victims: dynamic_matrix, attacker: anti-hebbian | 250.81 ± 9.89 | 6.44 ± 0.25 | 44.49 $\pm$ 0.65 |
| victims: dynamic_matrix, attacker: dynamic_matrix | 253.01 ± 9.85 | 24.90 ± 0.55 | 44.55 $\pm$ 0.63 |
| victims: SEL-PUB, attacker: SEL-PUB | 141.88 ± 3.34 | 40.33 ± 0.78 | 54.12 $\pm$ 0.48 |
| victims: SEL-KEY, attacker: hebbian | 290.72 ± 13.06 | 18.39 ± 0.47 | 44.29 $\pm$ 0.65 |
| victims: SEL-KEY, attacker: random walk | 284.05 ± 12.74 | 13.60 ± 0.40 | 44.33 $\pm$ 0.67 |
| victims: SEL-KEY, attacker: anti-hebbian | 280.06 ± 12.19 | 6.56 ± 0.25 | 44.29 $\pm$ 0.68 |
| victims: SEL-KEY, attacker: random rule | 286.55 ± 13.29 | 16.56 ± 0.45 | 44.52 $\pm$ 0.68 |
| victims: SEL-STATE-$sigma$, attacker: hebbian | 6649.53 ± 404.92 | 12.87 ± 0.40 | 29.76 $\pm$ 0.77 |
| victims: SEL-STATE-$sigma$, attacker: random walk | 6405.03 ± 398.25 | 16.78 ± 0.42 | 29.19 $\pm$ 0.77 |
| victims: SEL-STATE-$sigma$, attacker: anti-hebbian | 6631.56 ± 413.84 | 9.46 ± 0.32 | 29.36 $\pm$ 0.74 |
| victims: SEL-STATE-$sigma$, attacker: SEL-STATE-$sigma$ | 6247.18 ± 412.37 | 16.41 ± 0.41 | 29.41 $\pm$ 0.74 |

**Table 4.** Scenario 1--K = 9, N = 4, L = 4, M = 4, QBER = 7, R = 1000.

| Update Rules | Victims' Updates | Attacker's Overlap (%) | Boundary (%) |
|---|---|---|---|
| all parties: hebbian | 65.95 ± 3.57 | 31.04 ± 0.62 | 63.09 $\pm$ 0.38 |
| all parties: random walk | 55.18 ± 1.71 | 26.66 ± 0.65 | 45.89 $\pm$ 0.74 |
| all parties: anti-hebbian | 118.16 ± 3.05 | 20.17 ± 0.55 | 23.71 $\pm$ 0.35 |
| victims: dynamic_rows, attacker: hebbian | 54.44 ± 1.66 | 16.86 ± 0.50 | 46.10 $\pm$ 0.77 |
| victims: dynamic_rows, attacker: random walk | 55.55 ± 1.75 | 26.90 ± 0.65 | 46.60 $\pm$ 0.77 |
| victims: dynamic_rows, attacker: anti-hebbian | 53.91 ± 1.71 | 12.56 ± 0.40 | 45.72 $\pm$ 0.75 |
| victims: dynamic_rows, attacker: dynamic_rows | 53.98 ± 1.67 | 27.31 ± 0.67 | 46.48 $\pm$ 0.74 |
| victims: dynamic_matrix, attacker: hebbian | 53.70 ± 1.67 | 17.03 ± 0.51 | 46.34 $\pm$ 0.76 |
| victims: dynamic_matrix, attacker: random walk | 54.37 ± 1.69 | 26.97 ± 0.65 | 45.66 $\pm$ 0.76 |
| victims: dynamic_matrix, attacker: anti-hebbian | 53.92 ± 1.61 | 12.28 ± 0.41 | 45.61 $\pm$ 0.78 |
| victims: dynamic_matrix, attacker: dynamic_matrix | 56.86 ± 1.79 | 26.62 ± 0.69 | 45.84 $\pm$ 0.73 |
| victims: SEL-PUB, attacker: SEL-PUB | 47.35 ± 1.52 | 34.05 ± 0.71 | 54.31 $\pm$ 0.52 |
| victims: SEL-KEY, attacker: hebbian | 51.43 ± 1.95 | 22.08 ± 0.57 | 54.51 $\pm$ 0.66 |
| victims: SEL-KEY, attacker: random walk | 52.19 ± 2.07 | 19.77 ± 0.59 | 54.55 $\pm$ 0.67 |
| victims: SEL-KEY, attacker: anti-hebbian | 52.16 ± 1.98 | 10.58 ± 0.35 | 54.27 $\pm$ 0.68 |
| victims: SEL-KEY, attacker: random rule | 51.95 ± 1.92 | 21.39 ± 0.58 | 55.44 $\pm$ 0.65 |
| victims: SEL-STATE-$sigma$, attacker: hebbian | 193.59 ± 13.89 | 18.80 ± 0.54 | 48.65 $\pm$ 0.79 |
| victims: SEL-STATE-$sigma$, attacker: random walk | 187.32 ± 13.42 | 23.80 ± 0.61 | 49.10 $\pm$ 0.76 |
| victims: SEL-STATE-$sigma$, attacker: anti-hebbian | 194.86 ± 15.02 | 11.96 ± 0.38 | 48.88 $\pm$ 0.75 |
| victims: SEL-STATE-$sigma$, attacker: SEL-STATE-$sigma$ | 183.47 ± 13.70 | 23.24 ± 0.59 | 48.71 $\pm$ 0.75 |

**Table 5.** Scenario 2--K = 5, N = 13, L = 2, M = 1, QBER = 3, R = 1000.

| Update Rules | Victims' Updates | Attacker's Overlap (%) | Boundary (%) |
|---|---|---|---|
| all parties: hebbian | 42.52 ± 2.24 | 29.92 ± 0.51 | 53.54 $\pm$ 0.27 |
| all parties: random walk | 59.12 ± 2.59 | 29.60 ± 0.47 | 41.78 $\pm$ 0.51 |
| all parties: anti-hebbian | 127.39 ± 6.47 | 30.76 ± 0.45 | 28.16 $\pm$ 0.25 |
| victims: dynamic_rows, attacker: hebbian | 46.10 ± 1.95 | 24.13 ± 0.44 | 49.56 $\pm$ 0.36 |
| victims: dynamic_rows, attacker: random walk | 45.64 ± 1.92 | 21.97 ± 0.41 | 49.23 $\pm$ 0.37 |
| victims: dynamic_rows, attacker: anti-hebbian | 45.44 ± 1.89 | 16.89 ± 0.31 | 49.41 $\pm$ 0.37 |
| victims: dynamic_rows, attacker: dynamic_rows | 44.79 ± 1.95 | 31.51 ± 0.52 | 49.46 $\pm$ 0.35 |
| victims: dynamic_matrix, attacker: hebbian | 48.93 ± 2.18 | 23.98 ± 0.45 | 48.70 $\pm$ 0.44 |
| victims: dynamic_matrix, attacker: random walk | 47.80 ± 2.24 | 22.67 ± 0.44 | 48.94 $\pm$ 0.44 |
| victims: dynamic_matrix, attacker: anti-hebbian | 47.71 ± 2.26 | 16.76 ± 0.33 | 48.36 $\pm$ 0.46 |
| victims: dynamic_matrix, attacker: dynamic_matrix | 48.28 ± 2.00 | 29.96 ± 0.51 | 48.33 $\pm$ 0.46 |
| victims: SEL-PUB, attacker: SEL-PUB | 46.24 ± 1.95 | 32.04 ± 0.56 | 49.13 $\pm$ 0.35 |
| victims: SEL-KEY, attacker: hebbian | 45.98 ± 2.21 | 23.51 ± 0.46 | 48.31 $\pm$ 0.44 |
| victims: SEL-KEY, attacker: random walk | 47.77 ± 2.05 | 22.91 ± 0.44 | 47.92 $\pm$ 0.45 |
| victims: SEL-KEY, attacker: anti-hebbian | 49.88 ± 2.43 | 17.26 ± 0.33 | 47.65 $\pm$ 0.44 |
| victims: SEL-KEY, attacker: random rule | 48.60 ± 2.26 | 23.50 ± 0.41 | 48.03 $\pm$ 0.46 |
| victims: SEL-STATE-$sigma$, attacker: hebbian | 105.73 ± 12.59 | 19.99 ± 0.38 | 42.87 $\pm$ 0.52 |
| victims: SEL-STATE-$sigma$, attacker: random walk | 105.58 ± 11.16 | 28.28 ± 0.45 | 42.83 $\pm$ 0.50 |
| victims: SEL-STATE-$sigma$, attacker: anti-hebbian | 108.45 ± 10.65 | 20.12 ± 0.37 | 42.68 $\pm$ 0.52 |
| victims: SEL-STATE-$sigma$, attacker: SEL-STATE-$sigma$ | 121.33 ± 12.07 | 27.32 ± 0.45 | 43.14 $\pm$ 0.50 |

**Table 6.** Scenario 2--K = 5, N = 13, L = 2, M = 2, QBER = 3, R = 1000.

| Update Rules | Victims' Updates | Attacker's Overlap (%) | Boundary (%) |
|---|---|---|---|
| all parties: hebbian | 23.06 ± 1.11 | 33.06 ± 0.62 | 59.83 $\pm$ 0.27 |
| all parties: random walk | 25.78 ± 1.06 | 33.19 ± 0.68 | 51.72 $\pm$ 0.50 |
| all parties: anti-hebbian | 32.55 ± 1.28 | 31.94 ± 0.60 | 41.69 $\pm$ 0.29 |
| victims: dynamic_rows, attacker: hebbian | 25.05 ± 1.07 | 21.58 ± 0.48 | 51.23 $\pm$ 0.49 |
| victims: dynamic_rows, attacker: random walk | 25.95 ± 1.06 | 32.06 ± 0.64 | 51.84 $\pm$ 0.50 |
| victims: dynamic_rows, attacker: anti-hebbian | 25.64 ± 1.00 | 22.08 ± 0.48 | 51.75 $\pm$ 0.48 |
| victims: dynamic_rows, attacker: dynamic_rows | 25.97 ± 1.09 | 33.33 ± 0.65 | 51.64 $\pm$ 0.49 |
| victims: dynamic_matrix, attacker: hebbian | 25.90 ± 1.13 | 21.58 ± 0.48 | 51.80 $\pm$ 0.50 |
| victims: dynamic_matrix, attacker: random walk | 26.91 ± 1.19 | 32.71 ± 0.63 | 51.60 $\pm$ 0.49 |
| victims: dynamic_matrix, attacker: anti-hebbian | 25.89 ± 1.10 | 21.54 ± 0.47 | 51.39 $\pm$ 0.49 |
| victims: dynamic_matrix, attacker: dynamic_matrix | 24.87 ± 1.01 | 33.07 ± 0.68 | 51.84 $\pm$ 0.51 |
| victims: SEL-PUB, attacker: SEL-PUB | 24.80 ± 1.08 | 34.09 ± 0.66 | 56.62 $\pm$ 0.37 |
| victims: SEL-KEY, attacker: hebbian | 24.74 ± 1.15 | 26.42 ± 0.57 | 56.21 $\pm$ 0.44 |
| victims: SEL-KEY, attacker: random walk | 23.72 ± 0.98 | 25.20 ± 0.56 | 56.09 $\pm$ 0.45 |
| victims: SEL-KEY, attacker: anti-hebbian | 24.56 ± 1.14 | 18.30 ± 0.39 | 56.27 $\pm$ 0.44 |
| victims: SEL-KEY, attacker: random rule | 23.21 ± 1.04 | 26.29 ± 0.53 | 56.01 $\pm$ 0.45 |
| victims: SEL-STATE-$sigma$, attacker: hebbian | 32.19 ± 2.11 | 22.65 ± 0.50 | 52.22 $\pm$ 0.50 |
| victims: SEL-STATE-$sigma$, attacker: random walk | 31.52 ± 2.21 | 31.20 ± 0.60 | 52.15 $\pm$ 0.49 |
| victims: SEL-STATE-$sigma$, attacker: anti-hebbian | 32.46 ± 2.18 | 20.82 ± 0.42 | 52.45 $\pm$ 0.50 |
| victims: SEL-STATE-$sigma$, attacker: SEL-STATE-$sigma$ | 34.67 ± 2.50 | 30.97 ± 0.66 | 51.92 $\pm$ 0.48 |

**Table 7.** Scenario 2--K = 5, N = 34, L = 4, M = 1, QBER = 7, R = 1000.

| Update Rules | Victims' Updates | Attacker's Overlap (%) | Boundary (%) |
|---|---|---|---|
| all parties: hebbian | 939.03 ± 70.91 | 18.80 ± 0.26 | 34.10 $\pm$ 0.17 |
| all parties: random walk | 2466.70 ± 140.90 | 17.39 ± 0.24 | 23.19 $\pm$ 0.27 |
| all parties: anti-hebbian | 12146.56 ± 316.31 | 17.45 ± 0.20 | 11.54 $\pm$ 0.12 |
| victims: dynamic_rows, attacker: hebbian | 666.78 ± 28.15 | 14.14 ± 0.21 | 29.73 $\pm$ 0.20 |
| victims: dynamic_rows, attacker: random walk | 651.91 ± 25.85 | 12.83 ± 0.19 | 29.77 $\pm$ 0.21 |
| victims: dynamic_rows, attacker: anti-hebbian | 644.53 ± 25.28 | 9.22 ± 0.14 | 29.81 $\pm$ 0.20 |
| victims: dynamic_rows, attacker: dynamic_rows | 634.71 ± 25.32 | 20.81 ± 0.28 | 29.82 $\pm$ 0.20 |
| victims: dynamic_matrix, attacker: hebbian | 1042.41 ± 57.18 | 14.02 ± 0.23 | 28.78 $\pm$ 0.25 |
| victims: dynamic_matrix, attacker: random walk | 1036.21 ± 60.31 | 13.16 ± 0.21 | 28.95 $\pm$ 0.25 |
| victims: dynamic_matrix, attacker: anti-hebbian | 1053.86 ± 63.26 | 9.20 ± 0.14 | 29.01 $\pm$ 0.25 |
| victims: dynamic_matrix, attacker: dynamic_matrix | 1023.99 ± 57.18 | 18.42 ± 0.26 | 28.61 $\pm$ 0.25 |
| victims: SEL-PUB, attacker: SEL-PUB | 631.18 ± 25.40 | 20.64 ± 0.28 | 29.85 $\pm$ 0.21 |
| victims: SEL-KEY, attacker: hebbian | 1193.64 ± 73.36 | 13.93 ± 0.21 | 28.50 $\pm$ 0.25 |
| victims: SEL-KEY, attacker: random walk | 1149.50 ± 69.24 | 13.27 ± 0.20 | 28.68 $\pm$ 0.26 |
| victims: SEL-KEY, attacker: anti-hebbian | 1203.71 ± 73.54 | 9.39 ± 0.15 | 28.72 $\pm$ 0.25 |
| victims: SEL-KEY, attacker: random rule | 1166.51 ± 72.09 | 13.70 ± 0.20 | 28.83 $\pm$ 0.26 |
| victims: SEL-STATE-$sigma$, attacker: hebbian | 6173.27 ± 423.38 | 11.48 ± 0.18 | 23.49 $\pm$ 0.28 |
| victims: SEL-STATE-$sigma$, attacker: random walk | 6177.79 ± 388.68 | 15.90 ± 0.22 | 23.52 $\pm$ 0.27 |
| victims: SEL-STATE-$sigma$, attacker: anti-hebbian | 6699.19 ± 439.91 | 10.78 ± 0.16 | 23.57 $\pm$ 0.27 |
| victims: SEL-STATE-$sigma$, attacker: SEL-STATE-$sigma$ | 6350.57 ± 404.74 | 15.30 ± 0.21 | 23.34 $\pm$ 0.28 |

**Table 8.** Scenario 2--K = 5, N = 34, L = 4, M = 4, QBER = 7, R = 1000.

| Update Rules | Victims' Updates | Attacker's Overlap (%) | Boundary (%) |
|---|---|---|---|
| all parties: hebbian | 69.99 ± 2.56 | 25.95 ± 0.51 | 47.81 $\pm$ 0.18 |
| all parties: random walk | 75.08 ± 2.43 | 23.41 ± 0.47 | 41.52 $\pm$ 0.30 |
| all parties: anti-hebbian | 95.09 ± 2.92 | 21.58 ± 0.42 | 34.62 $\pm$ 0.17 |
| victims: dynamic_rows, attacker: hebbian | 77.68 ± 2.65 | 14.72 ± 0.33 | 41.51 $\pm$ 0.30 |
| victims: dynamic_rows, attacker: random walk | 77.61 ± 2.45 | 23.50 ± 0.48 | 41.42 $\pm$ 0.30 |
| victims: dynamic_rows, attacker: anti-hebbian | 76.77 ± 2.47 | 13.51 ± 0.28 | 41.55 $\pm$ 0.31 |
| victims: dynamic_rows, attacker: dynamic_rows | 75.02 ± 2.46 | 24.09 ± 0.49 | 41.66 $\pm$ 0.31 |
| victims: dynamic_matrix, attacker: hebbian | 74.90 ± 2.34 | 14.57 ± 0.32 | 41.51 $\pm$ 0.30 |
| victims: dynamic_matrix, attacker: random walk | 76.37 ± 2.49 | 23.98 ± 0.48 | 41.47 $\pm$ 0.31 |
| victims: dynamic_matrix, attacker: anti-hebbian | 77.58 ± 2.54 | 13.21 ± 0.27 | 41.58 $\pm$ 0.31 |
| victims: dynamic_matrix, attacker: dynamic_matrix | 79.84 ± 2.63 | 23.83 ± 0.49 | 41.73 $\pm$ 0.31 |
| victims: SEL-PUB, attacker: SEL-PUB | 71.66 ± 2.41 | 24.95 ± 0.50 | 44.48 $\pm$ 0.24 |
| victims: SEL-KEY, attacker: hebbian | 71.63 ± 2.37 | 18.86 ± 0.40 | 44.79 $\pm$ 0.26 |
| victims: SEL-KEY, attacker: random walk | 70.96 ± 2.43 | 17.96 ± 0.41 | 44.89 $\pm$ 0.26 |
| victims: SEL-KEY, attacker: anti-hebbian | 72.63 ± 2.52 | 11.00 ± 0.22 | 44.65 $\pm$ 0.27 |
| victims: SEL-KEY, attacker: random rule | 73.73 ± 2.63 | 18.28 ± 0.35 | 44.44 $\pm$ 0.28 |
| victims: SEL-STATE-$sigma$, attacker: hebbian | 129.85 ± 7.85 | 15.43 ± 0.33 | 42.22 $\pm$ 0.31 |
| victims: SEL-STATE-$sigma$, attacker: random walk | 126.62 ± 7.09 | 22.36 ± 0.45 | 42.03 $\pm$ 0.30 |
| victims: SEL-STATE-$sigma$, attacker: anti-hebbian | 130.28 ± 7.93 | 13.11 ± 0.27 | 41.85 $\pm$ 0.31 |
| victims: SEL-STATE-$sigma$, attacker: SEL-STATE-$sigma$ | 136.34 ± 8.21 | 21.26 ± 0.44 | 41.72 $\pm$ 0.31 |

