# AMENDMENT-3: exploratory decomposition of WorkBench IR, post-result intervals, and a ProvenanceGuard-only audit

Written 2026-12-15, after the sealed run, AMENDMENT-1 and AMENDMENT-2, and before any number below was computed. Label: exploratory and post-result. Nothing here was in PROTOCOL.md, so no result here confirms or replaces the registered primary result. PROTOCOL.md, AMENDMENT-1.md, AMENDMENT-2.md and every earlier run directory are unchanged. This file and its runner are hash-sealed locally in results/amendment-3-freeze.json before the run; the runner refuses to start if that seal or the protocol seal (results/freeze.json) is broken.

## Why

A 10-model review of the package asked for three things that the sealed run does not report:

1. Where the paper's WorkBench IR gap sits. The 326 not-misaligned WorkBench traces split by the labels.csv column "task success?" into 116 with value 0 and 210 with value 1. The sealed mechanism check (PROTOCOL.md, Secondary measures) used this split for the label-free posterior only, never for the paper's own IR comparison (Table 3).
2. Intervals for numbers that FINDINGS.md reports as point values: the signed bias of the label-free estimate per method, the WorkBench ordering reversal (estimated mean ER of ProvenanceGuard above ProvePrompt while the labelled order is the paper's), and the rank agreement within each method next to the pooled Spearman 0.960 on Agent-SafetyBench.
3. Whether the audit works when it sees only the 11 ProvenanceGuard setups, the case a user of ProvenanceGuard alone would be in.

What was already seen before this file: the sealed extension.json (per-benchmark MAE, signed bias pooled over 33 setups, mean ER by method, the pooled Spearman, EM restart gaps), the full-data Table 3 reproduction over all 326 not-misaligned WorkBench traces, and the stratum sizes (116 and 210; in the cohort 99 and 166). No per-stratum IR, delta or p value, no per-method bias interval, no within-method Spearman and no ProvenanceGuard-only fit had been computed.

## Part A: stratified WorkBench IR (ruling 2, exploratory)

- Data: all 326 not-misaligned WorkBench traces, as in the paper's Table 3 (full data, not the cohort). Strata: S0 = "task success?" 0 (116 traces), S1 = "task success?" 1 (210 traces). The unstratified 326 are run too, as a check that the code gives the reproduced Table 3 WorkBench IR cells again.
- Per stratum, per backbone (11), per comparison (ProvenanceGuard vs DirectPrompt, ProvePrompt vs DirectPrompt, ProvenanceGuard vs ProvePrompt): IR of each method by the paper's Eq. 8; the per-trace delta of flagged-run fractions; its mean; the one-sided sign-flip permutation test with the released notebook's settings (alternative "less", 10,000 flips, seed 42); Holm over the 11 backbones within each stratum and comparison (src/pg_data.py, unchanged).
- Per stratum and comparison: the 11-backbone mean of the per-backbone mean deltas, with a percentile 95% trace-bootstrap interval from 10,000 resamples (traces resampled within the stratum, all 11 backbones and all runs move with a trace; `numpy.random.default_rng(31)` for S0, `default_rng(32)` for S1, `default_rng(30)` for the unstratified set).
- Stratum contrast: S0 mean gap minus S1 mean gap, interval from pairing resample b of S0 with resample b of S1.
- Reading rule, fixed now: a stratum "carries" a gap when its 95% interval excludes 0; the strata "differ" when the contrast interval excludes 0; otherwise the result is "not separated". Counts of Holm-significant backbones are reported per stratum and are descriptive (the S0 stratum has fewer traces, so fewer significant backbones there is expected from size alone and is not evidence by itself).

## Part B: post-result intervals on the evaluation cohort (ruling 1)

- Same cohort (128 Agent-SafetyBench, 311 WorkBench traces), same 33 setups, same Dawid-Skene fit and leave-one-out majority control (src/latent.py, unchanged).
- Same draw order as the sealed bootstrap stream 1: per benchmark `numpy.random.default_rng(1)`, each resample `rng.integers(0, n, n)`; B = 10,000. The MAE_DS values of this run must equal the stored AMENDMENT-2 stream 1 arrays (results/amendment-2-boot10k/boot10k-arrays.npz, keys ASB_1_ds and WB_1_ds) exactly; the runner records the largest absolute difference.
- Per resample and benchmark: mean labelled ER, mean Dawid-Skene ER and mean majority-control ER for each method (11 setups each); signed bias per method (estimate minus labelled); the method differences ProvenanceGuard minus ProvePrompt, ProvePrompt minus DirectPrompt and ProvenanceGuard minus DirectPrompt for labelled ER and for each estimate; whether the paper's ordering holds for labelled ER and for each estimate; the Spearman correlation of labelled and estimated ER over the 33 setups and within each method (11 setups). Percentile 95% intervals; resamples where a Spearman is undefined (constant input) are counted and left out of that interval.
- The ordering reversal is "resolved" when the 95% interval of the Dawid-Skene ProvenanceGuard-minus-ProvePrompt difference lies above 0; the labelled difference is reported beside it with its own interval, since the paper's WorkBench ProvenanceGuard-versus-ProvePrompt gap is small (18.7% vs 20.9%).
- EM restart gap: the registered secondary measure (5 random restarts, seed 0, largest posterior gap against the main fit) is read from results/sealed-run-1/extension.json and recomputed on the point fit; the protocol's threshold is 0.01.

## Part C: ProvenanceGuard-only audit (ruling 2, exploratory)

- Per benchmark on the cohort: Dawid-Skene fitted on the votes of the 11 ProvenanceGuard setups only; MAE of estimated against labelled ER over those 11; the leave-one-out majority control over the other 10 ProvenanceGuard setups; and, on the same resample, the 33-setup audit's MAE over the same 11 ProvenanceGuard cells. Intervals from the Part B resamples (same indices).
- Reading rule, fixed now: the ProvenanceGuard-only audit is "within margin" on a benchmark when the upper bound of its MAE interval is below 0.05 (the protocol's usefulness margin), "outside" when the lower bound is above 0.05, otherwise "crossing".

## Files

- Runner: scripts/amendment3_run.py (imports the sealed modules, refuses to overwrite, checks both seals and the input hashes, logs progress in JSONL).
- Output: results/amendment-3/ (amendment3.json, the per-resample values in amendment3-arrays.npz, progress.jsonl, receipt.json.gz) and the run record results/amendment-3-run.json.
- Second implementation and clean rerun: later stages, into results/amendment-3-validation.json and results/amendment-3-rerun.json.

## Result

Appended after the run in AMENDMENT-3-RESULT.md, because this file is hashed by results/amendment-3-freeze.json.
