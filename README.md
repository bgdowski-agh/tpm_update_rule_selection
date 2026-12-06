# tpm_update_rule_selection

Source codes and results of tests covered in "Update-Rule Selection in Tree Parity Machine Reconciliation: Secrecy, Baselines and Adversary Models" article

# What is here
- [source_codes](./source_codes) — the simulator, the sweep definitions and every analysis script used to produce Section 4 of the article
- [results_sheet](./results_sheet) — the raw per-configuration results and the generated tables and figures

The study covers 11 680 configurations over 259 parameter points, 11 680 000 reconciliations in total, across 2 sweeps. Every configuration records the random seed it was generated from (`seed` column), so any reported value can be reproduced exactly.

# How to run
Prerequisites:
- python3
- numpy

## Regenerate the tables and figures
1. Download all files from [source_codes](./source_codes) and [results_sheet](./results_sheet), keeping both folders side by side.
2. Run the analysis from inside `source_codes`:
   - `python3 paper1_tables.py` → `TABLES.md`, `TABLES.tex`, `TABLES.json`, and `FIGURES.tex`
   - `python3 metric_compare.py` → `METRIC.md`, `METRIC.json`
   - `python3 export_point_tables.py` → `parameter_point_tables/`

   All three read the CSVs in `results_sheet` and write their output back into it.

## Re-run the simulations
Re-running the sweeps takes considerably longer than re-running the analysis, and overwrites the published CSVs.

1. `python3 paper1_final.py main --count` prints the configuration and parameter-point count without running anything.
2. `python3 paper1_final.py main` writes `final_main.csv`; `python3 paper1_final.py delta` writes `final_delta.csv`.

A sweep appends to its CSV and skips configurations already present, so it can be interrupted and resumed. Because the seed is derived from the configuration rather than stored separately, a re-run reproduces each configuration bit for bit.

# Files

## source_codes
| file | role |
|---|---|
| [tpm.py](./source_codes/tpm.py) | tree parity machine simulator: update rules, selector families, attacker models, metrics |
| [sweep.py](./source_codes/sweep.py) | configuration expansion, seeding and the parallel sweep driver |
| [paper1.py](./source_codes/paper1.py) | the parameter grid: points, L and QBER values, iteration caps |
| [paper1_final.py](./source_codes/paper1_final.py) | the sweep definitions that produced the two published CSVs |
| [merge_batches.py](./source_codes/merge_batches.py) | combines two seed-offset batches of one sweep, pooling the confidence intervals |
| [report.py](./source_codes/report.py) | CSV loader and shared statistics helpers |
| [rescore.py](./source_codes/rescore.py) | best-adversary scoring and the baseline-versus-schedule tallies |
| [paper1_tables.py](./source_codes/paper1_tables.py) | every table in Section 4; also calls the two scripts below |
| [paper1_figures.py](./source_codes/paper1_figures.py) | the three result figures, as pgfplots source |
| [audit_claims.py](./source_codes/audit_claims.py) | re-checks the article's claims against the pooled results |
| [metric_compare.py](./source_codes/metric_compare.py) | recomputes Section 4 under the synchronization metric used in prior work |
| [export_point_tables.py](./source_codes/export_point_tables.py) | per-parameter-point tables, for every point in the grid |

## results_sheet
| file | contents |
|---|---|
| [final_main.csv](./results_sheet/final_main.csv) | raw per-configuration results, main grid |
| [final_delta.csv](./results_sheet/final_delta.csv) | raw per-configuration results, SEL-STATE-W margin sweep |
| [TABLES.md](./results_sheet/TABLES.md) | all generated tables, readable |
| [TABLES.tex](./results_sheet/TABLES.tex) | the same tables as LaTeX |
| [TABLES.json](./results_sheet/TABLES.json) | every reported value as a named tag |
| [FIGURES.tex](./results_sheet/FIGURES.tex) | the three result figures as pgfplots source |
| [METRIC.md](./results_sheet/METRIC.md) | the synchronization-metric comparison |
| [METRIC.json](./results_sheet/METRIC.json) | the same values as named tags |
| [parameter_point_tables](./results_sheet/parameter_point_tables) | one table per parameter point and attacker model, 518 in total, plus `all_points.csv` |

The two CSVs overlap: the sweeps were run incrementally, so some configurations appear in both. Every analysis script deduplicates before averaging, which is why the pooled total is 11 680 rather than the sum of the two file lengths.

# Related
The simulator is a rewrite of the implementation published with the predecessor article, "Enhancing Security of Error Correction in Quantum Key Distribution Using Tree Parity Machine Update Rule Randomization". The QBER initialiser, the weight encoding and the published `dynamic_rows` / `dynamic_matrix` selectors are reimplemented from that code, which is reproduced here as the `SEL-LEGACY` family.

[Predecessor work: dynamic_TPM_update](https://github.com/bgdowski-agh/dynamic_TPM_update)
