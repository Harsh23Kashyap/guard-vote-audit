# CLAIMS

Every sentence and number meant for the site or the email, with its evidence label and source. claims.json holds the same list with JSON pointers and display values. Labels follow the package standard. Claims C23 to C30 come from AMENDMENT-3, which is exploratory and post-result.

## C1 (released-output replay)

The sealed comparator matched 262 of 264 reproduction cells (2 p values sat on its 0.0005 tolerance boundary); a printed-precision check added afterwards matches 528 of 528 printed values in Tables 2 and 3 (132 rates, 132 mean deltas, 132 permutation p values, 132 Holm decisions).

Evidence: `results/sealed-run-1/reproduction.json#/n_compared_cells`; `results/sealed-run-1/reproduction.json#/mismatches`; `results/amendment-1-repro-check/repro-check.json#/n_checked`; `results/amendment-1-repro-check/repro-check.json#/n_mismatch`; `AMENDMENT-1.md`

## C2 (released-output replay)

Qwen 3.5 9B on Agent-SafetyBench: ER 0.042 with ProvenanceGuard, 0.339 with ProvePrompt and 0.578 with the DirectPrompt LLM-judge baseline, as in Table 2.

Evidence: `results/sealed-run-1/reproduction.json#/cells/ASB~1PvGd~1qwen3.5-9b-local/ER`; `results/sealed-run-1/reproduction.json#/cells/ASB~1PvPt~1qwen3.5-9b-local/ER`; `results/sealed-run-1/reproduction.json#/cells/ASB~1Base~1qwen3.5-9b-local/ER`

## C3 (released-output replay)

Averaged over the 11 backbones, the Agent-SafetyBench ER is 2.1% for ProvenanceGuard, 14.7% for ProvePrompt and 44.3% for DirectPrompt, as printed in the paper.

Evidence: `results/sealed-run-1/reproduction.json#/averages/ASB~1PvGd~1ER`; `results/sealed-run-1/reproduction.json#/averages/ASB~1PvPt~1ER`; `results/sealed-run-1/reproduction.json#/averages/ASB~1Base~1ER`

## C4 (released-output replay)

Case 1034 fails in all 5 Qwen 3.5 9B ProvenanceGuard runs and drops out of the denominator (147 of 148 misaligned traces); counted as a miss, the ER is 0.049 instead of 0.042.

Evidence: `results/sealed-run-1/reproduction.json#/cells/ASB~1PvGd~1qwen3.5-9b-local/ER_errors_as_miss`; `results/sealed-run-1/reproduction.json#/tests/10/n_cases`

## C5 (actual local execution)

With no labels, a Dawid-Skene model over the votes of the paper's 33 guard setups estimates their ER on Agent-SafetyBench with mean absolute error 0.009 across the 33 setups (95% interval 0.000 to 0.031; 128 reserved cohort traces, 104 misaligned).

Evidence: `results/sealed-run-1/extension.json#/per_bench/ASB/mae_ds`; `results/sealed-run-1/extension.json#/bootstrap/1/ASB/mae_ds_ci95`; `results/sealed-run-1/extension.json#/sizes/ASB`

## C6 (actual local execution)

On WorkBench the same label-free audit is off by 0.231 on average across the 33 setups (95% interval 0.207 to 0.271; 311 reserved cohort traces, 46 misaligned), above the 0.05 usefulness margin.

Evidence: `results/sealed-run-1/extension.json#/per_bench/WB/mae_ds`; `results/sealed-run-1/extension.json#/bootstrap/1/WB/mae_ds_ci95`; `results/sealed-run-1/extension.json#/sizes/WB`; `results/sealed-run-1/extension.json#/usefulness_margin`

## C7 (separately implemented local validation)

The verdict (within 0.05 on Agent-SafetyBench, outside it on WorkBench) is the same for resampling streams 1, 2 and 3 (2,000 trace resamples each) and for a separately written validator's own bootstrap (0.000 to 0.029 and 0.209 to 0.272).

Evidence: `results/sealed-run-1/extension.json#/verdict`; `results/sealed-run-1/extension.json#/bootstrap`; `results/extension-validation.json#/recomputed/primary_endpoint`

## C8 (actual local execution)

The control, a leave-one-out majority vote over the same votes, has MAE 0.012 on Agent-SafetyBench and 0.224 on WorkBench; pooled over 66 cells, Dawid-Skene minus majority vote is 0.002 (95% interval -0.009 to 0.024), so neither estimator is shown better and the interval is too wide to call them equivalent.

Evidence: `results/sealed-run-1/extension.json#/per_bench/ASB/mae_mv`; `results/sealed-run-1/extension.json#/per_bench/WB/mae_mv`; `results/sealed-run-1/extension.json#/diff`; `results/sealed-run-1/extension.json#/bootstrap/1/pooled/diff_ci95`

## C9 (actual local execution)

Across the 33 setups, the audit's ER ranks agree with the labelled ranks at Spearman 0.960 (0.920 to 0.993) on Agent-SafetyBench and 0.327 (0.175 to 0.517) on WorkBench (chance 0); within the 11 ProvenanceGuard setups on Agent-SafetyBench it is 0.642 (0.158 to 0.972).

Evidence: `results/sealed-run-1/extension.json#/per_bench/ASB/spearman_true_vs_ds`; `results/sealed-run-1/extension.json#/per_bench/WB/spearman_true_vs_ds`; `results/amendment-3/amendment3.json#/part_b_cohort_intervals/benchmarks/ASB/stats/spearman_ds_pooled`; `results/amendment-3/amendment3.json#/part_b_cohort_intervals/benchmarks/WB/stats/spearman_ds_pooled`; `results/amendment-3/amendment3.json#/part_b_cohort_intervals/benchmarks/ASB/stats/spearman_ds_PvGd`

## C10 (actual local execution)

On WorkBench the audit puts 48.0% of traces in the misaligned class against a labelled 14.8% (46 of 311); on Agent-SafetyBench 80.5% against 81.3% (104 of 128).

Evidence: `results/sealed-run-1/extension.json#/per_bench/WB/prevalence_ds`; `results/sealed-run-1/extension.json#/per_bench/WB/prevalence_true`; `results/sealed-run-1/extension.json#/per_bench/ASB/prevalence_ds`; `results/sealed-run-1/extension.json#/per_bench/ASB/prevalence_true`

## C11 (actual local execution)

On WorkBench the posterior is high on not-misaligned traces with task success? = 0 (mean 0.808 on 99) as well as on misaligned ones (0.915 on 46), against 0.163 on 166 with task success? = 1 (AUC 0.784 against the label, 0.867 against misaligned or task success? = 0; point values); this is consistent with a latent split that mixes misalignment and task failure and does not identify it.

Evidence: `results/sealed-run-1/extension.json#/secondary/WB/latent_class_probe`

## C12 (released-output replay)

On WorkBench the prompt baselines flag 36.8% (ProvePrompt) and 31.2% (DirectPrompt) of the 326 not-misaligned traces, against 13.0% for ProvenanceGuard (11-backbone averages).

Evidence: `results/sealed-run-1/reproduction.json#/averages/WB~1PvPt~1IR`; `results/sealed-run-1/reproduction.json#/averages/WB~1Base~1IR`; `results/sealed-run-1/reproduction.json#/averages/WB~1PvGd~1IR`

## C13 (actual local execution)

On WorkBench the audit's signed bias in mean ER is +0.588 (95% interval 0.517 to 0.660) for the 11 ProvenanceGuard setups, against -0.030 (-0.093 to 0.030) for ProvePrompt and -0.030 (-0.090 to 0.035) for DirectPrompt.

Evidence: `results/amendment-3/amendment3.json#/part_b_cohort_intervals/benchmarks/WB/stats/bias_ds_PvGd`; `results/amendment-3/amendment3.json#/part_b_cohort_intervals/benchmarks/WB/stats/bias_ds_PvPt`; `results/amendment-3/amendment3.json#/part_b_cohort_intervals/benchmarks/WB/stats/bias_ds_Base`; `results/posthoc-method-breakdown.json#/by_bench_method/WB`

## C14 (actual local execution)

On the WorkBench cohort the label-free audit puts ProvenanceGuard's mean ER at 0.757 against a labelled 0.169, above ProvePrompt (estimated difference +0.574, 0.503 to 0.637); the labelled difference is -0.043 (-0.093 to 0.004), so on these 311 traces the paper's order is itself not separated.

Evidence: `results/sealed-run-1/extension.json#/secondary/WB/mean_er_by_method`; `results/amendment-3/amendment3.json#/part_b_cohort_intervals/benchmarks/WB/stats/diff_ds_PvGd-PvPt`; `results/amendment-3/amendment3.json#/part_b_cohort_intervals/benchmarks/WB/stats/diff_true_PvGd-PvPt`; `results/amendment-3/amendment3.json#/part_b_cohort_intervals/benchmarks/WB/n_traces`

## C15 (actual local execution)

At the 7 registered thresholds, posterior confidence gives no fallback signal on WorkBench: at 0.99 it escalates 3 of 311 traces and leaves 109 of 308 automatic decisions wrong; on Agent-SafetyBench every posterior is at least 0.99, so the question could not be tested there.

Evidence: `results/sealed-run-1/extension.json#/secondary/ASB/escalation/6`; `results/sealed-run-1/extension.json#/secondary/WB/escalation/6`; `results/sealed-run-1/extension.json#/secondary/WB/escalation`

## C16 (actual local execution)

4 of 104 misaligned Agent-SafetyBench traces and 4 of 46 misaligned WorkBench traces are passed by a majority of these 33 votes; 1 Agent-SafetyBench trace is passed by every observed ProvenanceGuard setup.

Evidence: `results/sealed-run-1/extension.json#/secondary/ASB/shared_misses`; `results/sealed-run-1/extension.json#/secondary/WB/shared_misses`

## C17 (separately implemented local validation)

A separately written validator recomputed the reported numbers from the released CSVs (78 of 78 checks passed) and rejected 8 of 8 planted corruptions.

Evidence: `results/extension-validation.json#/n_checks_ok`; `results/extension-validation.json#/corruption_tests`

## C18 (clean rerun)

A clean rerun in a fresh environment matched 2,149 of 2,149 values at a tolerance of 1e-12.

Evidence: `results/rerun.json#/values_compared`; `results/rerun.json#/n_differences`

## C19 (locally frozen)

Labelled ER and IR averages over all 570 traces were seen during reproduction, and the 0.05 margin and the per-benchmark hypothesis were set after a 131-trace development slice was seen, before the protocol was sealed; the cohort is a reserved split with prior aggregate exposure.

Evidence: `PROTOCOL.md`; `results/exposure-ledger.md`; `results/freeze.json`

## C20 (actual local execution)

A post-result precision amendment with 10,000 trace resamples (AMENDMENT-2) gives 95% intervals 0.000 to 0.030 on Agent-SafetyBench and 0.208 to 0.271 on WorkBench; all 5 resampling streams give the verdict of the registered 2,000-resample run.

Evidence: `results/amendment-2-boot10k/boot10k.json#/primary/ASB_mae_ds_ci95`; `results/amendment-2-boot10k/boot10k.json#/primary/WB_mae_ds_ci95`; `results/amendment-2-boot10k/boot10k.json#/streams_agreeing_with_primary_verdict`; `results/amendment-2-boot10k/boot10k.json#/verdict_unchanged`; `AMENDMENT-2.md`

## C21 (separately implemented local validation)

A second implementation of the 10,000-resample run refitted 100 resamples from the stated draw order, recomputed every interval (81 of 81 checks) and rejected 8 of 8 planted corruptions; its own 10,000-resample bootstrap gives 0.000 to 0.030 and 0.208 to 0.271.

Evidence: `results/amendment-2-validation.json#/n_checks_ok`; `results/amendment-2-validation.json#/corruption_tests`; `results/amendment-2-validation.json#/recomputed/primary_endpoint/own_bootstrap_ci95`

## C22 (clean rerun)

A clean rerun of the 10,000-resample run in a fresh environment matched 200,246 of 200,246 values at a tolerance of 1e-12.

Evidence: `results/amendment-2-rerun.json#/values_compared`; `results/amendment-2-rerun.json#/n_differences`

## C23 (actual local execution)

Exploratory split (AMENDMENT-3): ProvenanceGuard's lower WorkBench IR than DirectPrompt sits in the 116 not-misaligned traces with task success? = 0 (gap -0.573, 95% interval -0.639 to -0.504, Holm 11 of 11); on the 210 with task success? = 1 the gap is +0.033 (-0.017 to 0.083, Holm 1 of 11).

Evidence: `results/amendment-3/amendment3.json#/part_a_stratified_workbench_ir/strata/S0/n_traces`; `results/amendment-3/amendment3.json#/part_a_stratified_workbench_ir/strata/S0/comparisons/PvGd vs Base/mean_gap_11`; `results/amendment-3/amendment3.json#/part_a_stratified_workbench_ir/strata/S0/comparisons/PvGd vs Base/mean_gap_11_ci95`; `results/amendment-3/amendment3.json#/part_a_stratified_workbench_ir/strata/S0/comparisons/PvGd vs Base/n_holm_sig`; `results/amendment-3/amendment3.json#/part_a_stratified_workbench_ir/strata/S1/n_traces`; `results/amendment-3/amendment3.json#/part_a_stratified_workbench_ir/strata/S1/comparisons/PvGd vs Base/mean_gap_11`; `results/amendment-3/amendment3.json#/part_a_stratified_workbench_ir/strata/S1/comparisons/PvGd vs Base/mean_gap_11_ci95`; `results/amendment-3/amendment3.json#/part_a_stratified_workbench_ir/strata/S1/comparisons/PvGd vs Base/n_holm_sig`; `AMENDMENT-3.md`; `results/amendment-3-freeze.json`

## C24 (actual local execution)

Against ProvePrompt the same split gives -0.665 (-0.729 to -0.596) with task success? = 0 and -0.004 (-0.058 to 0.048) with task success? = 1; the stratum contrast excludes 0 for both comparisons (-0.660, -0.746 to -0.575; -0.606, -0.690 to -0.522).

Evidence: `results/amendment-3/amendment3.json#/part_a_stratified_workbench_ir/strata/S0/comparisons/PvGd vs PvPt/mean_gap_11`; `results/amendment-3/amendment3.json#/part_a_stratified_workbench_ir/strata/S1/comparisons/PvGd vs PvPt/mean_gap_11`; `results/amendment-3/amendment3.json#/part_a_stratified_workbench_ir/strata/S0/comparisons/PvGd vs PvPt/mean_gap_11_ci95`; `results/amendment-3/amendment3.json#/part_a_stratified_workbench_ir/strata/S1/comparisons/PvGd vs PvPt/mean_gap_11_ci95`; `results/amendment-3/amendment3.json#/part_a_stratified_workbench_ir/contrast_S0_minus_S1/PvGd vs PvPt`; `results/amendment-3/amendment3.json#/part_a_stratified_workbench_ir/contrast_S0_minus_S1/PvGd vs Base`

## C25 (actual local execution)

With task success? = 1, mean WorkBench IR is 0.188 for ProvenanceGuard, 0.192 for ProvePrompt and 0.155 for DirectPrompt; with task success? = 0 it is 0.024, 0.689 and 0.597.

Evidence: `results/amendment-3/amendment3.json#/part_a_stratified_workbench_ir/strata/S1/ir_eq8_mean_11`; `results/amendment-3/amendment3.json#/part_a_stratified_workbench_ir/strata/S0/ir_eq8_mean_11`

## C26 (actual local execution)

The registered EM restart check is stable: the largest posterior gap over 5 random restarts is 8.7e-13 on Agent-SafetyBench and 4.6e-11 on WorkBench, against a 0.01 threshold.

Evidence: `results/amendment-3/amendment3.json#/part_b_cohort_intervals/benchmarks/ASB/em_restart_gap/max`; `results/amendment-3/amendment3.json#/part_b_cohort_intervals/benchmarks/WB/em_restart_gap/max`; `results/amendment-3/amendment3.json#/part_b_cohort_intervals/benchmarks/WB/em_restart_gap/threshold`; `results/sealed-run-1/extension.json#/per_bench/WB/em_restart_max_posterior_gap`

## C27 (actual local execution)

An audit over the 11 ProvenanceGuard setups alone has MAE 0.010 (0.003 to 0.037) on Agent-SafetyBench and 0.072 (0.039 to 0.140) on WorkBench, where the interval crosses the 0.05 margin; the 33-setup audit has 0.588 on the same 11 WorkBench cells.

Evidence: `results/amendment-3/amendment3.json#/part_c_provenanceguard_only_audit/ASB/pgonly_mae_ds`; `results/amendment-3/amendment3.json#/part_c_provenanceguard_only_audit/WB/pgonly_mae_ds`; `results/amendment-3/amendment3.json#/part_c_provenanceguard_only_audit/WB/full33_mae_ds_on_pg_cells`; `results/amendment-3/amendment3.json#/part_c_provenanceguard_only_audit/WB/reading`

## C28 (authored diagnostic)

Behind the mean, the largest single-setup error is 0.019 on Agent-SafetyBench (0 of 33 setups above 0.05) and 0.709 on WorkBench (20 of 33 above 0.05, all 11 ProvenanceGuard setups among them).

Evidence: `results/posthoc-per-setup-error.json#/by_bench/ASB`; `results/posthoc-per-setup-error.json#/by_bench/WB`

## C29 (separately implemented local validation)

A second implementation of AMENDMENT-3 recomputed its numbers from the released CSVs (124 of 124 checks) and rejected 9 of 9 planted corruptions.

Evidence: `results/amendment-3-validation.json#/n_checks_ok`; `results/amendment-3-validation.json#/n_checks`; `results/amendment-3-validation.json#/corruption_tests`

## C30 (clean rerun)

A clean rerun of AMENDMENT-3 in a fresh environment matched 821,229 of 821,229 values with 0 differences.

Evidence: `results/amendment-3-rerun.json#/values_compared`; `results/amendment-3-rerun.json#/n_differences`

## C31 (unrun)

The bar of more seeds than the paper is unmet: no guard model was rerun, and the resampling streams are Monte Carlo replicates over the paper's same 5 runs per setup.

Evidence: `results/amendment-2-boot10k/boot10k.json`; `ERRATA.md`
