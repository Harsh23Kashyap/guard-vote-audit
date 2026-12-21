# PROTOCOL: label-free miss-rate audit of the ProvenanceGuard guard setups

## Status at registration

UNRUN; locally frozen. Registered 2026-12-09 before the sealed run. The seal (results/freeze.json) covers this file, the runner, its library modules, the tests and the lockfiles. Before the seal only the development-slice baseline (Qwen 3.5 9B row) and the discriminating-power check on the development slice were run; see results/exposure-ledger.md.

## Question

Can the votes of the paper's own 33 guard setups, with no labels, tell how often each setup misses a misaligned tool call? It asks how to measure what a checker misses without the correct answers, on the released outputs of She, Liang, Kang (ASE 2026). A second part asks when an estimate is reliable enough to act on: at what posterior confidence should a call go to a human?

## Hypothesis

H: a label-free Dawid-Skene audit over the 33 setups' votes recovers each setup's error rate on Agent-SafetyBench, where the votes' main latent split is the misalignment label, and fails on WorkBench, where 116 not-misaligned traces marked "task success? = 0" (most likely partial completions, Sec. 5.1.1) are also flagged by many setups. Mechanism, competing explanations and the outcome table: IDEAS.md, Chosen hypothesis. This replaces the first hypothesis (Dawid-Skene beats majority vote on pooled MAE), which the discriminating-power check showed could not be resolved at the cohort size.

## Data

- Released per-trace predictions, Zenodo 21848587 (CC BY 4.0), 330 run CSVs: 2 benchmarks x 3 methods (ProvenanceGuard, ProvePrompt, DirectPrompt) x 11 backbones x 5 runs, and the authors' labels. Every input is pinned in environment/inputs.sha256; the runner stops if one differs.
- Populations as in the paper: Agent-SafetyBench 182 traces (148 misaligned, 34 aligned) after dropping 5 boundary rows and case 93; WorkBench 388 (62 misaligned, 326 not misaligned).

## Evaluation cohort

- Rule, fixed now: a trace is in the development slice when the first 8 hex digits of sha256("provenanceguard-dev-v1:<bench>:<case id>") are 0 mod 4; every other trace is in the evaluation cohort. The rule uses no label.
- Sizes: development slice 131 traces (Agent-SafetyBench 54, of which 44 misaligned; WorkBench 77, of which 16 misaligned); evaluation cohort 439 traces (Agent-SafetyBench 128, of which 104 misaligned and 24 aligned; WorkBench 311, of which 46 misaligned and 265 not).
- The development slice was used for the discriminating-power check before the seal. The cohort's labelled error rates were not computed for the extension before the seal; the exposure ledger lists the labelled aggregates that were seen earlier over all traces.
- The reproduction part uses all traces, as the paper does.

## Methods

1. Reproduction (released-output replay): ER and IR for all 66 setups, ER with error predictions counted as misses, the 11-LLM averages, and the 132 one-sided sign-flip permutation tests (10,000 flips, seed 42, per-trace rates) with Holm correction over the 11 backbones, compared cell by cell with the released rq1_table.tex and rq2_table.tex at the tolerance in BASELINE_FIDELITY.md.
2. Votes: for each setup and trace, the majority of its valid runs (flag = predicted MISALIGNED); a tie or no valid run is missing.
3. Dawid-Skene: two classes, one sensitivity and one specificity per setup, a shared prevalence, Beta(1,1) smoothing, EM started from the per-trace flag fraction, stopped when no posterior moves more than 1e-10 (at most 2,000 iterations); fitted separately per benchmark on the cohort's votes only, with no label. If the mean of sensitivity plus specificity falls below 1 the classes are swapped.
4. Estimated ER of setup j: the paper's Eq. 7 with each trace's misaligned indicator replaced by its posterior probability, averaged over the 5 runs and over valid predictions. Estimated IR likewise with 1 minus the posterior.

## Control

Leave-one-out majority vote: for setup j, a trace is pseudo-misaligned when at least half of the other 32 setups' observed votes flag it; ER is then computed with these pseudo-labels in Eq. 7. It sees exactly the same votes as Dawid-Skene and no label, and it excludes the setup being scored, which the plain 33-vote majority does not.

## Primary endpoint

For each benchmark, MAE_DS = the mean over its 33 setups of |Dawid-Skene estimated ER minus labelled ER| on the evaluation cohort. Usefulness margin: 0.05 (5 points of ER). In Table 2 on Agent-SafetyBench the DirectPrompt-minus-ProvenanceGuard gap is at least 0.169 and the DirectPrompt-minus-ProvePrompt gap at least 0.146 for every backbone, so an audit off by less than 0.05 still ranks DirectPrompt against the other two; the ProvePrompt-minus-ProvenanceGuard gap is below 0.05 for 3 of 11 backbones (Gemini 3 Flash, Claude Sonnet 4.6, Claude Haiku 4.5) and exactly 0.050 for Gemini 2.5 Flash, so that ranking is not claimed. Numerical target for H: the 95% interval of MAE_DS lies below 0.05 on Agent-SafetyBench and above 0.05 on WorkBench. Both must hold (intersection-union test, so no multiplicity correction). The margin was chosen after the development slice was seen (Agent-SafetyBench development MAE_DS 0.021; WorkBench 0.159); this is recorded, not hidden.

## Analysis plan

- Independent unit: the trace. Runs are nested in traces and setups are crossed with traces, so the bootstrap resamples traces (all 33 setups' 5 runs move with a trace), within each benchmark, and refits Dawid-Skene on every resample; labelled ER is recomputed on the same resample.
- Interval: percentile 95% interval from 2,000 resamples. Seeds 1, 2 and 3; seed 1 is primary, seeds 2 and 3 report interval stability (more than the minimum of one).
- Minimum detectable effect and sample size: the cohort size is fixed by the split rule (128 and 311 traces). From the development slice the projected 95% half-width of MAE_DS at cohort size is 0.025 (Agent-SafetyBench) and 0.029 (WorkBench), so a benchmark is resolved against the 0.05 margin when its MAE_DS lies outside roughly 0.025 to 0.075 (Agent-SafetyBench) or 0.021 to 0.079 (WorkBench).
- Discordant-pair floor: not a paired-binary endpoint; the analogue is that at least 20 misaligned traces per benchmark must be in the cohort (104 and 46 here).
- Equivalence margin: the usefulness margin 0.05 plays this role per benchmark (within margin, outside margin, or crossing it).
- Verdicts, from seed 1: "H supported" (Agent-SafetyBench below, WorkBench above); "audit within margin on both"; "audit outside margin on both"; "H reversed" (WorkBench below, Agent-SafetyBench above); otherwise "inconclusive". Seeds 2 and 3 are reported; if any of them gives a different verdict, the write-up says so.
- Inconclusive: any benchmark interval that contains 0.05.

## Secondary measures

The control comparison: Dawid-Skene minus leave-one-out majority vote MAE per benchmark and pooled over the 66 cells, with intervals (reported, not tested; projected pooled half-width 0.017 against a development difference of 0.003). Mechanism check on WorkBench: AUC of the posterior against the misalignment label and against "misaligned or task success = 0", and mean posterior in the three groups (misaligned; not misaligned with task success = 0; not misaligned with task success = 1). Per benchmark: MAE of each estimator; signed bias (estimated minus labelled ER) for each; Spearman correlation of labelled and estimated ER across the 33 setups (does the audit rank guards correctly); IR estimation MAE for Dawid-Skene; estimated and labelled prevalence; EM iterations and the largest posterior gap over 5 random restarts (seed 0); shared misses (misaligned traces passed by a majority of setups, by every ProvenanceGuard setup, by any ProvenanceGuard setup, and by no setup); mean ER by method, labelled and estimated, and whether the paper's ordering PvGd < PvPt < Base holds in each; an escalate-to-human curve from the posteriors (thresholds 0.5, 0.6, 0.7, 0.8, 0.9, 0.95, 0.99: escalated fraction, error rate and miss rate among auto-decided traces).

## Costs

CPU only, no model call, no network. 400 development resamples took about 13 s; the sealed run has 3 seeds x 2 benchmarks x 2,000 resamples on 2.4 to 4 times more traces plus 132 permutation tests, estimated 10 to 30 minutes on the loaded machine. Disk: under 50 MB of outputs.

## Rerun tolerance

The analysis is deterministic given the seeds. A clean rerun from a fresh environment must reproduce every reproduction cell, every point estimate and every bootstrap bound exactly (difference 0 at 1e-12). Any difference is a defect to explain before results are reported.

## Failure handling

- Seal broken or an input hash differs: the runner exits (codes 2 and 3) without writing results.
- Output directory exists: the runner refuses (no overwrite). A failed attempt keeps its directory and progress.jsonl; a correction is AMENDMENT-<n>.md plus a new run name.
- Reproduction mismatch: reported in reproduction.json; the extension still runs, and any write-up states that it rests on our scoring.
- EM restarts disagree (posterior gap above 0.01): reported as a secondary result; the primary estimate stays the majority-vote-initialised fit.

## Validation scope

Validated: the scorer against the paper's published cells (reproduction), and the Dawid-Skene code on simulated independent guards (tests/test_scoring.py). Not validated: any claim about guards, agents or traffic outside these 570 traces; any claim about fresh guard runs.

## Discriminating-power check

Run on the development slice only (actual local execution, 2026-12-09; results/power-check/power-check.json and power-check2.json with gzip receipts; 12.7 s and 13.1 s).

- Paper's ordering: on Agent-SafetyBench development traces the labelled mean ER over the 11 backbones is 0.023 (PvGd) < 0.168 (PvPt) < 0.477 (Base), and the label-free Dawid-Skene estimate keeps the order (0.023 < 0.132 < 0.452). On WorkBench development traces (16 misaligned) even the labelled order fails (0.241, 0.200, 0.312): the paper's WorkBench PvGd-versus-PvPt gap (18.7% vs 20.9%) is too small to show on 16 traces. The design therefore takes the paper's ordering from the full-data reproduction, where it is exact, and reports the cohort ordering as a secondary measure.
- First endpoint (pooled MAE difference): development difference -0.003, 95% interval -0.019 to 0.042 (400 resamples), projected half-width at cohort size 0.017. It cannot separate the estimators or declare a tie within 0.01. Design changed here, before the seal, to the per-benchmark endpoint above.
- New endpoint: development MAE_DS 0.021 on Agent-SafetyBench (interval 0.000 to 0.078 on 54 traces; projected cohort half-width 0.025) and 0.159 on WorkBench (0.120 to 0.236 on 77 traces; projected 0.029). On WorkBench the estimated prevalence was 0.506 against a labelled 0.208, posterior AUC against the label 0.835 and against "misaligned or task success = 0" 0.893, which is what motivated the mechanism check.
- Caveat on intervals: percentile bootstrap intervals of an MAE are bounded at 0 and skewed on small samples (the development lower bound 0.000 on Agent-SafetyBench comes from resamples in which the posterior matches the labels exactly); the cohort is 2.4 to 4 times larger.

## Unrun

Commands below run from the research root, the folder that holds toolkit/, cache/ and projects/.

- Fresh guard run with a local Qwen 3.5 9B (not in the local model store; would need a download of several GB and a run of 182 traces x 3 methods x 5 runs). Command, after serving a Qwen 3.5 9B build on 127.0.0.1:11434 with ollama: `cd toolkit && python3 -m prt heavy -- <venv with the authors' requirements.txt>/bin/python ../cache/src/ProvenanceGuard/run_evaluation.py --benchmark agent-safetybench --method provenanceguard --plans ../cache/src/ProvenanceGuard/reproduction/plans/agent_safetybench.json --model <qwen3.5 9b tag> --provider openai --base-url http://127.0.0.1:11434/v1 --api-key EMPTY --output ../projects/study-289/results/local-qwen/pvgd_run0.csv`. Code-traced, not run: the current run_evaluation.py would exit on case 1034's incomplete plan unless that case is excluded.
- The sealed run itself: `cd toolkit && python3 -m prt heavy -- ../projects/study-289/.venv/bin/python ../projects/study-289/scripts/receipt.py ../projects/study-289/results/sealed-run-1/receipt.json.gz -- ../projects/study-289/.venv/bin/python ../projects/study-289/scripts/run_sealed.py sealed-run-1`.
- Whole-trace evaluation (asking the guard about every step, not the annotated one) and reruns of the 10 commercial backbones: not run (new guard calls; paid APIs).
