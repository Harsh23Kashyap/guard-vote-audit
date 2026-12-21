# Errata for sealed and first-record files

Written 2026-12-15 (fix round 1). The files below are hash-sealed or are first records, so they stay as written; this list gives the corrected reading. FINDINGS.md and CLAIMS.md use the corrected wording.

## PROTOCOL.md (sealed, results/freeze.json)

- Hypothesis, "recovers each setup's error rate on Agent-SafetyBench": the registered endpoint is MAE_DS, a mean over the 33 setups (PROTOCOL.md, Primary endpoint). Read it as "mean absolute error below 0.05 across the 33 setups". Per-setup spread: results/posthoc-per-setup-error.json (largest single-setup error 0.019 on Agent-SafetyBench, 0.709 on WorkBench).
- Analysis plan, "Seeds 1, 2 and 3 ... (more than the minimum of one)": these are resampling streams of the trace bootstrap, Monte Carlo replicates over the paper's same 5 runs per setup. They are not generation seeds, and the bar of more seeds than the paper is unmet.
- The protocol is hash-sealed locally; it was not registered with an outside registry.

## GAP.md (first record)

- Outcomes, "on traces held out from all design work": the evaluation cohort is a reserved split with prior aggregate exposure. Labelled ER and IR averages over all 570 traces, cohort included, were seen during reproduction, and the margin and hypothesis were set after the 131-trace development slice was seen.

## AMENDMENT-2.md (hashed by results/amendment-2-validation.json, sha256 20a28484b24d68b84c3a06565c15c51b19ab56db59061378dd7b8b82be63d8c0 before this round)

- Why, "FINDINGS.md and claim C20 list the 10,000-resample interval as unrun": true when written on 14 Dec, before the run; since that run, FINDINGS.md and C20 report the interval (0.000 to 0.030 and 0.208 to 0.271).
- The 10,000-resample run is a post-result precision amendment: it was written after the sealed result was seen and before it ran.
- Result: filled in this round, as the amendment reserves that section for after the run. Only lines below the Result heading were added, so the hash in results/amendment-2-validation.json now differs from the file; the sha256 above is the text that record checked.

## AMENDMENT-3-RESULT.md

- "Not yet checked by a second implementation or a clean rerun": true when written. Both have since run (results/amendment-3-validation.json: 124 of 124 checks, 9 of 9 planted corruptions rejected; results/amendment-3-rerun.json: 821,229 values, 0 differences). A dated note was appended to that file.

## AMENDMENT-1.md

- Unchanged. A reviewer read its cause as inconsistent ("just below the half" against "a hair above 0.0005"); the review's own recomputation in IEEE doubles found that both statements hold at once, so no correction is made.
