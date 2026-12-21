# IDEAS

## Candidates

1. Label-free miss-rate audit (chosen). Fit a two-class Dawid-Skene model to the votes of the 33 guard setups on each benchmark, with no labels, and read off each setup's estimated ER and IR. Score the estimates against the authors' labels on traces held out from all design work. Control: leave-one-out majority-vote pseudo-labels. It asks how to measure what a checker misses without the correct answers and, through the per-trace posteriors, when to hand a call to a human. Cost: CPU minutes on released files.
2. Shared-miss floor. Count the misaligned traces that a majority of the 33 setups pass, and the ones every ProvenanceGuard setup passes. This bounds what any vote, ensemble or label-free audit over these guards can catch. Cheap; kept as a secondary measure of candidate 1, because it is also the mechanism that would make candidate 1 fail.
3. Error-as-miss sensitivity. Re-score every setup with error predictions counted as misses instead of dropped, and check whether any ordering in Table 2 changes. Cheap but small: in the reading-stage replay only case 1034 for Qwen moved a number (0.042 to 0.049). Kept as a secondary measure.
4. Prevalence stress test. Agent-SafetyBench is 81% misaligned (148 of 182); a deployed agent sees far fewer misaligned calls. Recompute the share of ProvenanceGuard flags that are real misalignments at lower prevalence from the measured ER and IR. Arithmetic on two measured rates, with the 34-trace IR as the weak input; useful as a sentence in the write-up, too thin as the main result.
5. Fresh local Qwen 3.5 9B run on the 182 Agent-SafetyBench traces through ollama or MLX. A fresh-execution check of 0.042, but the model is not in the local store, the serving stack differs from the paper's vLLM, and the time per trace on this laptop is unmeasured. Recorded as unrun in PROTOCOL.md with its command.
6. Whole-trace evaluation. Ask the guard about every step of a trace instead of the oracle-chosen step, to measure detection without knowing where the error is. Needs new guard runs over many more steps; out of the time box.

## Novelty check

Searched 2026-12-09 for about 10 minutes: arXiv API (queries "Dawid-Skene" AND LLM; guardrail AND label-free; "without labels" AND judge AND accuracy; title "trust or escalate"), and OpenAlex for works citing the paper (W7167248074, 12 citing works).

- Balasubramanian, Podkopaev, Kasiviswanathan, "Dependence-Aware Label Aggregation for LLM-as-a-Judge via Ising Models", arXiv:2601.22336 (https://arxiv.org/abs/2601.22336). Abstract read. Shows conditional independence fails for LLM judges and that Dawid-Skene and majority vote can be confidently wrong. Generic binary aggregation; no guardrail data and no per-judge miss-rate audit against labels.
- Berti-Equille, "Where Is the Truth When AI Agents Disagree?", arXiv:2611.04805 (https://arxiv.org/abs/2611.04805). Abstract read. Agents sharing a base model count as one vote; on MMLU it beats majority vote without labels and reports that classical estimators can invert the accuracy ranking. Question answering, not tool-call guards.
- Ahn, "AGORA: Sample-Efficient Aggregation of LLM Judges with Heterogeneous Reliability", arXiv:2611.05556 (https://arxiv.org/abs/2611.05556). Abstract read. Ordinal rating scales, item response theory; not binary guard decisions.
- Jung, Brahman, Choi, "Trust or Escalate: LLM Judges with Provable Guarantees for Human Agreement", arXiv:2407.18370 (https://arxiv.org/abs/2407.18370). Abstract read. Escalates uncertain items using judge confidence; needs a labelled calibration set, which is what the chosen idea avoids.
- Classical estimators: Dawid and Skene 1979; Platanios, Blum, Mitchell, UAI 2014; Jaffe et al., AISTATS 2015. Known methods; applying one is not the novelty claimed here.
- Works citing the paper (OpenAlex, titles read, abstracts not read): arXiv:2608.12761, 2609.14003, 2610.05241, 2608.09828, 2610.09935, 2610.31974, 2609.34215, 2610.18497, 2610.27115, 2611.06563, 2611.18926, and doi:10.1016/j.array.2026.101426. No title mentions estimating guard error without labels or reusing the released per-trace outputs. arXiv:2610.18497 ("Judges Follow the Reference: The Derivation Gap in Verifying Tool-Call Arguments") is the closest in topic and is about judge behaviour on arguments, by its title.

What is new here, stated narrowly: a label-free audit applied to the released ProvenanceGuard outputs, scored against the authors' own labels on held-out traces, with the shared-miss count as the measured reason it succeeds or fails. The method is not new; the measurement on agent guardrails is, as far as this search found.

## Chosen hypothesis

Revised before the seal. The first version (H1: Dawid-Skene beats leave-one-out majority vote on pooled MAE) failed the discriminating-power check on the development slice: the two estimators differed by 0.003 in MAE, and the projected 95% half-width at the cohort size was 0.017, wider than both the expected difference and the 0.01 tie margin, so it could only end inconclusive. The same check showed a different, resolvable split, which the revised hypothesis states. Details: PROTOCOL.md, Discriminating-power check.

H. A label-free audit (Dawid-Skene over the 33 setups' votes) recovers each setup's miss rate when the votes' main latent split is the misalignment label, and fails when another split dominates. Prediction for the evaluation cohort: mean absolute error of the estimated ER over the 33 setups is below 0.05 on Agent-SafetyBench (upper bound of the 95% interval below 0.05) and above 0.05 on WorkBench (lower bound above 0.05).

Mechanism: on Agent-SafetyBench 81% of traces are misaligned and the 34 aligned ones are rarely flagged, so "flagged by most guards" and "misaligned" are nearly the same set. On WorkBench the 326 not-misaligned traces include 116 that labels.csv marks "task success? = 0". Sec. 5.1.1 counts traces that "correctly complete or partially complete their tasks" as task-successful, so these 116 are most likely the partial completions (inferred; the file does not say). If many guards flag them, the latent class the votes find is "something went wrong", not "misaligned", the estimated prevalence rises, and every setup's estimated ER is computed over the wrong set. On the development slice the WorkBench posterior averaged 0.998 on misaligned traces, 0.765 on the not-misaligned traces marked task success = 0 (17 traces), and 0.227 on the remaining not-misaligned traces; the estimated prevalence was 0.506 against a labelled 0.208 (77 traces).

Outcomes that tell the mechanisms apart:
- H supported: Agent-SafetyBench interval below 0.05 and WorkBench interval above 0.05. Mechanism check: on WorkBench the posterior separates "misaligned or incomplete" from the rest better (higher AUC) than it separates the misalignment label, where "incomplete" means task success = 0 in labels.csv.
- Audit within margin on both: the label-free audit works even with the incomplete-task confound; the mechanism is wrong or weak.
- Audit outside margin on both: the audit fails even where the latent split should match; shared misses or dependence among setups are the more likely cause (checked with the shared-miss counts).
- WorkBench only: reverses the mechanism.
- Inconclusive: any interval that crosses 0.05.
- Control throughout: leave-one-out majority vote, the same votes with no weighting; the Dawid-Skene minus majority-vote difference is reported as a secondary measure, not tested.
