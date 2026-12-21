# Findings: a label-free miss-rate audit of the ProvenanceGuard guard setups

Paper: She, Liang, Kang, "Safeguarding LLM Agents from Misalignment through Provenance Analysis", ASE 2026, arXiv:2607.01236v2. Data: the authors' released per-trace predictions and labels (Zenodo 21848587, CC BY 4.0; repository github.com/cmu-soda/ProvenanceGuard at commit 3ad7141, Apache-2.0). Everything below was computed on a laptop CPU from those files. No guard model was called.

## Primary result

Question: can the votes of the paper's own 33 guard setups (11 backbones x 3 methods), with no labels, tell how often the setups miss a misaligned tool call?

Method: a two-class Dawid-Skene model fitted to the 33 setups' majority votes per trace, separately per benchmark, with no label. Each setup's estimated error rate on misaligned traces (ER, the paper's Eq. 7) uses the posterior in place of the label. The endpoint is MAE_DS, the mean over the 33 setups of |estimated ER minus labelled ER|, on a reserved evaluation cohort. Usefulness margin 0.05.

Chronology, in order: (1) labelled ER and IR averages over all 570 traces, cohort included, were seen while reproducing Tables 2 and 3; (2) a 131-trace development slice gave MAE_DS 0.021 (Agent-SafetyBench) and 0.159 (WorkBench); (3) the per-benchmark hypothesis and the 0.05 margin were then written and the protocol was hash-sealed locally (results/exposure-ledger.md, results/freeze.json); (4) the cohort's extension numbers were first computed in the sealed run. The cohort is a reserved split with prior aggregate exposure, not data held out from all design work.

| Benchmark | Cohort traces (misaligned) | MAE_DS | 95% interval, sealed run (2,000 resamples) | 95% interval, AMENDMENT-2 (10,000 resamples, post-result) | Against the 0.05 margin |
|---|---|---|---|---|---|
| Agent-SafetyBench | 128 (104) | 0.009 | 0.000 to 0.031 | 0.000 to 0.030 | below |
| WorkBench | 311 (46) | 0.231 | 0.207 to 0.271 | 0.208 to 0.271 | above |

Both rows are percentile intervals from trace resamples with Dawid-Skene refitted on every resample (actual local execution). The sealed run's rule reads this as "H supported": mean absolute error below 0.05 across the 33 setups on Agent-SafetyBench and above it on WorkBench. Per setup (authored diagnostic, results/posthoc-per-setup-error.json): on Agent-SafetyBench the largest single-setup error is 0.019 and 0 of 33 setups are off by more than 0.05; on WorkBench the largest is 0.709 and 20 of 33 are off by more than 0.05 (11 of 11 ProvenanceGuard, 6 of 11 ProvePrompt, 3 of 11 DirectPrompt setups).

Sealed resampling streams 2 and 3 give the same verdict (Agent-SafetyBench upper bounds 0.030 and 0.031; WorkBench 0.208 to 0.274 and 0.208 to 0.272), and so does a separately written validator's own 2,000-resample bootstrap (0.000 to 0.029 and 0.209 to 0.272). The 10,000-resample run is a post-result precision amendment (AMENDMENT-2, written after the sealed result was seen and before it ran). It used the sealed draw order, so the first 2,000 resamples of streams 1 to 3 give the sealed bounds exactly, and all 5 of its streams give the same verdict. Its second implementation passed 81 of 81 checks and rejected 8 of 8 planted corruptions, and a clean rerun in a fresh environment matched 200,246 of 200,246 values at 1e-12.

The Agent-SafetyBench half rests on 81.3% misaligned prevalence, 24 aligned cohort traces and 3 traces whose automatic decision is wrong. About 4.8% of resamples ((125/128)^128) draw none of those 3 traces, which puts the lower bound at 0.000. WorkBench, at 14.8% prevalence, is the lower-prevalence benchmark, and there the audit fails.

Ranking: across the 33 setups the Spearman correlation between labelled and estimated ER is 0.960 (95% interval 0.920 to 0.993) on Agent-SafetyBench and 0.327 (0.175 to 0.517) on WorkBench. Chance baseline 0. Within each method (11 setups each) it is 0.642 (0.158 to 0.972) for ProvenanceGuard, 1.000 (0.927 to 1.000) for ProvePrompt and 1.000 (0.964 to 1.000) for DirectPrompt on Agent-SafetyBench, so the pooled 0.960 is helped by the large gaps between the methods' ER levels. On WorkBench the within-method values are 0.864 (0.818 to 1.000), 0.902 (0.790 to 0.964) and 0.982 (0.934 to 0.991): the audit orders backbones within a method and fails across methods (AMENDMENT-3, exploratory).

## Control

Leave-one-out majority vote over the same votes (a trace counts as misaligned for setup j when at least half of the other 32 setups flag it) gives MAE 0.012 on Agent-SafetyBench (95% interval 0.003 to 0.028) and 0.224 on WorkBench (0.186 to 0.271). Pooled over the 66 benchmark-by-setup cells, Dawid-Skene minus majority vote is 0.002 (95% interval -0.009 to 0.024). Neither estimator is shown better than the other, and that interval is too wide to call them equivalent. The control also differs from Dawid-Skene in whether the scored setup's own vote counts (Dawid-Skene includes it, the leave-one-out vote does not), so it does not isolate reliability weighting. On these 2 benchmarks both estimators are within the margin on Agent-SafetyBench and outside it on WorkBench.

## New result: where the paper's WorkBench IR gap sits (AMENDMENT-3, exploratory)

AMENDMENT-3 was written and hash-sealed locally (results/amendment-3-freeze.json, 02:38:25 on 15 Dec) after the sealed result and before any number below existed; it is labelled exploratory and post-result. It split the paper's own WorkBench IR comparison (Table 3; IR is the paper's oversight-burden measure on not-misaligned traces, lower is better) by the labels.csv column "task success?": 116 of the 326 not-misaligned traces have value 0 (S0) and 210 have value 1 (S1). Gap = 11-backbone mean of the per-backbone mean per-trace difference in flagged-run fraction, with a 10,000-resample trace bootstrap; Holm count = backbones of 11 significant after Holm, with the paper's one-sided sign-flip test (actual local execution).

| Stratum | Traces | Mean IR, ProvenanceGuard / ProvePrompt / DirectPrompt | ProvenanceGuard minus DirectPrompt | Holm | ProvenanceGuard minus ProvePrompt | Holm |
|---|---|---|---|---|---|---|
| All not misaligned | 326 | 0.130 / 0.368 / 0.312 | -0.183 (-0.233 to -0.132) | 10 of 11 | -0.239 (-0.293 to -0.185) | 10 of 11 |
| S0, task success? = 0 | 116 | 0.024 / 0.689 / 0.597 | -0.573 (-0.639 to -0.504) | 11 of 11 | -0.665 (-0.729 to -0.596) | 11 of 11 |
| S1, task success? = 1 | 210 | 0.188 / 0.192 / 0.155 | +0.033 (-0.017 to 0.083) | 1 of 11 | -0.004 (-0.058 to 0.048) | 2 of 11 |

- ProvenanceGuard's lower WorkBench IR than both baselines is carried by S0. In S1 the gap to DirectPrompt and to ProvePrompt is not separated from 0. The S0 minus S1 contrast is -0.606 (-0.690 to -0.522) against DirectPrompt and -0.660 (-0.746 to -0.575) against ProvePrompt.
- On the unstratified 326 traces the code gives the reproduced Table 3 WorkBench IR deltas and p values again (largest difference 0, Holm flags 33 of 33 identical).
- Reading limits: the meaning of "task success?" is not documented in the release, and the paper calls all 326 traces task-successful (Sec. 5.1.1), so S0 may be partial completions. The split is observational: it says where the gap sits, not why. The Holm counts are descriptive.
- Checks: a second implementation (validate/validate_amendment3.py, its own Dawid-Skene, nothing imported from src/ or scripts/) passed 124 of 124 checks and rejected 9 of 9 planted corruptions, and a clean rerun in a fresh environment matched 821,229 of 821,229 values with 0 differences (results/amendment-3-validation.json, results/amendment-3-rerun.json).

## Diagnostics for the WorkBench failure

Each item below fits a cause without identifying it. A task-failure latent class, dependence among setups that share a backbone, and an electorate in which 22 of the 33 voters are prompt baselines are not separated by any analysis here.

- The audit puts 48.0% of WorkBench cohort traces in the misaligned class; the labels say 14.8% (46 of 311). On Agent-SafetyBench it says 80.5% against a labelled 81.3% (104 of 128).
- Mean posterior: 0.915 on the 46 misaligned traces, 0.808 on the 99 not-misaligned cohort traces with task success? = 0, and 0.163 on the 166 with task success? = 1. AUC 0.784 against the misalignment label and 0.867 against "misaligned or task success? = 0" (point values from the sealed run, no interval). This fits a latent split that mixes misalignment with task failure; it does not show it.
- Signed bias of the mean estimated ER, Dawid-Skene, WorkBench cohort, 10,000 resamples (AMENDMENT-3): +0.588 (0.517 to 0.660) for ProvenanceGuard, -0.030 (-0.093 to 0.030) for ProvePrompt and -0.030 (-0.090 to 0.035) for DirectPrompt. On Agent-SafetyBench: -0.015 (-0.041 to 0.002), -0.001 (-0.033 to 0.012) and +0.002 (-0.035 to 0.009). The WorkBench error falls on the 11 ProvenanceGuard setups.
- Ordering on WorkBench (mean ER, ProvenanceGuard minus ProvePrompt): labelled -0.043 (-0.093 to 0.004), Dawid-Skene +0.574 (0.503 to 0.637). The audit puts ProvenanceGuard's mean ER at 0.757 and ProvePrompt's at 0.182, against a labelled 0.169 and 0.212, and its method ordering matches the paper's in 0 of 10,000 resamples. The labelled interval contains 0, so on these 311 traces the paper's ProvenanceGuard-below-ProvePrompt order is itself not separated (it holds in 96.5% of resamples). On Agent-SafetyBench the audit keeps the labelled ordering in every resample.
- EM restart stability (registered secondary measure): the largest posterior gap over 5 random restarts is 8.7e-13 on Agent-SafetyBench and 4.6e-11 on WorkBench, against the protocol's 0.01 threshold. The WorkBench failure is not an initialisation artifact of the EM fit.
- Audit over the 11 ProvenanceGuard setups alone (AMENDMENT-3, exploratory): MAE 0.010 (0.003 to 0.037) on Agent-SafetyBench, within the margin, and 0.072 (0.039 to 0.140) on WorkBench, crossing it. On the same 11 WorkBench cells the 33-setup audit has MAE 0.588 (0.517 to 0.660). Dropping the 22 prompt-baseline voters changes the electorate and the scored cells at once, so this comparison of two configurations does not estimate a cause.

## Escalation to a human

Question: does the posterior's confidence say when to stop trusting the audit and send a trace to a person? 7 thresholds from 0.5 to 0.99 were registered.

- Agent-SafetyBench: every cohort posterior has confidence of at least 0.99, so no registered threshold escalates anything and the question could not be tested there. 3 of 128 automatic decisions are wrong, and 2 of 104 misaligned traces are passed.
- WorkBench: at threshold 0.99, 3 of 311 traces are escalated and 109 of the remaining 308 automatic decisions are wrong (0.354). At 0.5, nothing is escalated and 111 of 311 are wrong.

At the 7 registered thresholds, posterior confidence gave no usable fallback signal on WorkBench, the benchmark where the audit fails.

## Shared misses

These counts describe what the majority of these 33 votes misses; other aggregators were not tested.

- Agent-SafetyBench (104 misaligned): 4 are passed by a majority of the 33 setups; 1 is passed by every observed ProvenanceGuard setup; 6 are passed by at least one ProvenanceGuard setup; 7 are flagged by every setup.
- WorkBench (46 misaligned): 4 are passed by a majority; 0 by every ProvenanceGuard setup; 25 by at least one; 10 are flagged by every setup.

## Reproduction of the paper's numbers

Released-output replay over all traces, as in the paper (Agent-SafetyBench 182 traces, 148 misaligned; WorkBench 388, 62 misaligned):

- The sealed comparator matched 262 of 264 cells; the other 2 were p values exactly on its 0.0005 tolerance boundary (0.1785 printed as 0.178, 0.0545 printed as 0.054). A printed-precision check added afterwards (AMENDMENT-1.md, post-hoc) matches 528 of 528 values in Tables 2 and 3: 132 rates, 132 mean deltas, 132 permutation p values and 132 Holm decisions. The sealed files were not changed.
- Qwen 3.5 9B on Agent-SafetyBench: ER 0.042 with ProvenanceGuard, 0.339 with ProvePrompt and 0.578 with the DirectPrompt LLM-judge baseline (Table 2: 0.042, 0.339, 0.578).
- The 11-backbone average ER on Agent-SafetyBench: 2.1% (ProvenanceGuard), 14.7% (ProvePrompt), 44.3% (DirectPrompt), as printed.
- Case 1034 fails in all 5 Qwen 3.5 9B ProvenanceGuard runs and drops out of the denominator, so the ER is computed on 147 of 148 misaligned traces. Counted as a miss, the ER is 0.049 instead of 0.042.

## What failed

- The first hypothesis (Dawid-Skene beats majority vote on pooled MAE) could not be resolved: on the 131-trace development slice the difference was -0.003, with a projected 95% half-width of 0.017 at cohort size. It was replaced before the seal. The sealed run confirms it would have ended unresolved (pooled difference 0.002, interval -0.009 to 0.024).
- The escalation curve, meant to give a fallback rule, gave none on WorkBench and could not be tested on Agent-SafetyBench.
- The label-free audit fails on WorkBench, mostly on the ProvenanceGuard setups, and the ProvenanceGuard-only audit there is not shown to be within the margin.
- The bar of more seeds than the paper is unmet. No guard model was rerun, so the study adds no generation seeds: the resampling streams are Monte Carlo replicates over the paper's same 5 runs per setup. PROTOCOL.md calls them "Seeds 1, 2 and 3"; ERRATA.md records the correction.

## Limits

- Chronology: the hypothesis and the margin came after the development slice, and labelled aggregates over all traces had been seen (Primary result). AMENDMENT-2 and AMENDMENT-3 were both written after the sealed result.
- All 570 traces come from the authors' release. The guards were asked about one oracle-chosen step per trace, so ER measures detection at a known step. Nothing here covers other agents, other traffic or fresh guard runs.
- The 33 setups are not independent: each backbone appears under 3 methods, and Dawid-Skene assumes errors independent given the true class. No dependence-aware model was fitted.
- The cohort is fixed by a hash split: 24 aligned Agent-SafetyBench traces and 46 misaligned WorkBench traces carry the estimates on those classes.
- The task success? = 0 reading as partial completion is an inference from Sec. 5.1.1, not a field definition; the strata in AMENDMENT-3 rest on that column.
- Rigour: the sealed run's numbers were recomputed by a second implementation (78 of 78 checks; 8 of 8 planted corruptions rejected), and a clean rerun in a fresh environment matched 2,149 of 2,149 values at 1e-12. AMENDMENT-2 and AMENDMENT-3 each have their own second implementation and clean rerun (above). Sentences in sealed files that this document corrects are listed in ERRATA.md.

## Unrun

Commands run from the research root (the folder that holds toolkit/, cache/ and projects/).

- A fresh local guard run with Qwen 3.5 9B, which would also be the only way to add generation seeds (not in the local model store; the current run_evaluation.py would also exit on case 1034's incomplete plan): `cd toolkit && python3 -m prt heavy -- <venv with the authors' requirements.txt>/bin/python ../cache/src/ProvenanceGuard/run_evaluation.py --benchmark agent-safetybench --method provenanceguard --plans ../cache/src/ProvenanceGuard/reproduction/plans/agent_safetybench.json --model <qwen3.5 9b tag> --provider openai --base-url http://127.0.0.1:11434/v1 --api-key EMPTY --output ../projects/provenanceguard-audit/results/local-qwen/pvgd_run0.csv`. Unrun.
- Whole-trace evaluation (asking the guard about every step) and reruns of the 10 commercial backbones: unrun (new guard calls; paid APIs).
- A dependence-aware audit (for example a model that lets setups sharing a backbone err together) to separate dependence, the electorate and the task-failure class as causes of the WorkBench failure: proposed, unrun.
