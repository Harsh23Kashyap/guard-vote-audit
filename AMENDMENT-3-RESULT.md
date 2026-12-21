# AMENDMENT-3 result (exploratory, post-result)

Actual local execution, 2026-12-15, 02:38:32 to 02:39:09 IST (receipt 36.7 s), CPU only, through `prt heavy` with PRT_HEAVY_GB=2. Seals checked before the run: results/freeze.json PASS and results/amendment-3-freeze.json PASS (sealed 02:38:25, before any number below existed). Output: results/amendment-3/amendment3.json, amendment3-arrays.npz, progress.jsonl, receipt.json.gz; run record results/amendment-3-run.json. Everything here is exploratory and was planned after the sealed result was known (AMENDMENT-3.md, Why). Not yet checked by a second implementation or a clean rerun.

## Built-in checks

- The unstratified set (all 326 not-misaligned WorkBench traces) gives the sealed reproduction's 33 WorkBench IR deltas and permutation p values again: largest absolute difference 0, Holm flags identical in 33 of 33.
- The Part B resamples give the stored AMENDMENT-2 stream 1 MAE_DS and MAE_MV arrays again: largest absolute difference 0 on both benchmarks (10,000 of 10,000 values each).

## Part A: where the WorkBench IR gap sits

IR is the paper's oversight-burden measure on not-misaligned traces (lower is better). Gap = 11-backbone mean of the per-backbone mean per-trace difference in flagged-run fraction; 95% trace-bootstrap interval, 10,000 resamples. Holm count = backbones (of 11) significant after Holm, one-sided sign-flip test as in the paper.

| Stratum | Traces | Mean IR (Eq. 8) PvGd / PvPt / Base | PvGd minus Base | Holm | PvGd minus PvPt | Holm |
|---|---|---|---|---|---|---|
| All not misaligned | 326 | 0.130 / 0.368 / 0.312 | -0.183 (-0.233 to -0.132) | 10 of 11 | -0.239 (-0.293 to -0.185) | 10 of 11 |
| S0: task success? = 0 | 116 | 0.024 / 0.689 / 0.597 | -0.573 (-0.639 to -0.504) | 11 of 11 | -0.665 (-0.729 to -0.596) | 11 of 11 |
| S1: task success? = 1 | 210 | 0.188 / 0.192 / 0.155 | +0.033 (-0.017 to 0.083) | 1 of 11 | -0.004 (-0.058 to 0.048) | 2 of 11 |

- Stratum contrast (S0 gap minus S1 gap): PvGd minus Base -0.606 (-0.690 to -0.522); PvGd minus PvPt -0.660 (-0.746 to -0.575); PvPt minus Base +0.054 (0.028 to 0.079). By the rule fixed in AMENDMENT-3, the strata differ for all three comparisons.
- By the same rule, ProvenanceGuard's IR advantage over DirectPrompt and over ProvePrompt is carried by S0 (intervals exclude 0) and not separated from 0 in S1. PvPt minus Base is positive in both strata (S0 +0.092, 0.072 to 0.112; S1 +0.038, 0.023 to 0.055).
- Qwen 3.5 9B, PvGd minus PvPt: S0 -0.695 (116 traces, p 0: no sign flip of 10,000 was as extreme); S1 +0.003 (210 traces, p 0.526).
- Reading limits: the strata come from one labels.csv column whose meaning is not documented in the release; the paper calls all 326 traces task-successful, so S0 may be partial completions. The split is observational, so it says where the gap sits, not why. The Holm counts are descriptive (S0 is the smaller stratum, so its 11 of 11 is not explained by size).

## Part B: post-result intervals on the evaluation cohort (128 and 311 traces, 10,000 resamples, stream 1 draw order)

EM restart gap (registered secondary measure, from results/sealed-run-1/extension.json, recomputed equal): largest posterior gap over 5 random restarts 8.7e-13 on Agent-SafetyBench and 4.6e-11 on WorkBench, against the protocol's 0.01 threshold. The 5 random restarts reached the same posteriors as the main fit on both benchmarks.

Signed bias of the mean estimated ER per method (estimate minus labelled), Dawid-Skene; majority control in brackets:

| Benchmark | PvGd | PvPt | Base |
|---|---|---|---|
| Agent-SafetyBench | -0.015 (-0.041 to 0.002) [MV -0.015, -0.041 to 0.003] | -0.001 (-0.033 to 0.012) [MV -0.010, -0.029 to 0.007] | +0.002 (-0.035 to 0.009) [MV -0.009, -0.028 to 0.004] |
| WorkBench | +0.588 (0.517 to 0.660) [MV +0.495, 0.412 to 0.578] | -0.030 (-0.093 to 0.030) [MV -0.083, -0.147 to -0.028] | -0.030 (-0.090 to 0.035) [MV -0.095, -0.157 to -0.036] |

The WorkBench audit error is concentrated in the 11 ProvenanceGuard setups; for ProvePrompt and DirectPrompt the Dawid-Skene bias interval contains 0.

Ordering on WorkBench (mean ER, PvGd minus PvPt): labelled -0.043 (-0.093 to 0.004); Dawid-Skene +0.574 (0.503 to 0.637); majority control +0.534 (0.449 to 0.619). The reversal is resolved by the rule in AMENDMENT-3 (the Dawid-Skene interval lies above 0). The labelled interval contains 0, so on the 311 cohort traces the paper's PvGd-below-PvPt order is itself not separated (it holds in 96.5% of resamples). The Dawid-Skene ordering differs from the labelled ordering in 96.5% of resamples on WorkBench and in 0% on Agent-SafetyBench.

Rank agreement (Spearman of labelled and estimated ER; chance baseline 0):

| Benchmark | Pooled, 33 setups | PvGd, 11 | PvPt, 11 | Base, 11 |
|---|---|---|---|---|
| Agent-SafetyBench, DS | 0.960 (0.920 to 0.993) | 0.642 (0.158 to 0.972) | 1.000 (0.927 to 1.000) | 1.000 (0.964 to 1.000) |
| WorkBench, DS | 0.327 (0.175 to 0.517) | 0.864 (0.818 to 1.000) | 0.902 (0.790 to 0.964) | 0.982 (0.934 to 0.991) |

On Agent-SafetyBench the pooled 0.960 is helped by the large gaps between methods; within ProvenanceGuard the 11 setups' ER values are close together (labelled mean 0.020) and the interval is wide. On WorkBench the within-method rank agreement is high while the pooled one is low: the audit orders backbones within a method and fails across methods. No resample gave an undefined Spearman.

## Part C: audit over the 11 ProvenanceGuard setups alone

| Benchmark | MAE, DS on 11 PvGd setups | MV control (10 others) | 33-setup audit on the same 11 cells | PvGd-only minus 33-setup | Reading |
|---|---|---|---|---|---|
| Agent-SafetyBench | 0.010 (0.003 to 0.037) | 0.011 (0.005 to 0.034) | 0.015 (0.000 to 0.041) | -0.005 (-0.009 to 0.010) | within margin |
| WorkBench | 0.072 (0.039 to 0.140) | 0.078 (0.043 to 0.127) | 0.588 (0.517 to 0.660) | -0.516 (-0.568 to -0.441) | crossing |

On WorkBench, dropping the 22 prompt-baseline setups cuts the audit's error on ProvenanceGuard cells from 0.588 to 0.072, but the interval still crosses the 0.05 margin, so the ProvenanceGuard-only audit is not shown to be within margin there.

## What this does not show

- No part tests the registered hypothesis again; the sealed verdict and its AMENDMENT-2 interval stand as reported.
- Part A is a stratification of released outputs on 326 traces of one benchmark. It does not separate partial completion from any other property that the "task success?" = 0 traces share.
- Part C changes the electorate and the evaluated cells at once; the 0.516 drop is a comparison of two configurations on the same resamples, not an estimate of a cause.

## Checks after the run (appended 2026-12-15)

The sentence "Not yet checked by a second implementation or a clean rerun" above was true when written. Since then: second implementation validate/validate_amendment3.py, 124 of 124 checks, 9 of 9 planted corruptions rejected (results/amendment-3-validation.json); clean rerun in a fresh environment, 821,229 values compared, 0 differences (results/amendment-3-rerun.json).
