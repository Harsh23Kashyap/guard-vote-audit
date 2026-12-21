# SUBSTANCE

## What an expert learns

On WorkBench, ProvenanceGuard's lower IR than the DirectPrompt baseline sits in the 116 not-misaligned traces whose labels.csv row has task success? = 0 (gap -0.573, 95% interval -0.639 to -0.504) and is not separated from 0 on the 210 with task success? = 1 (+0.033, -0.017 to 0.083); beside that exploratory split, the registered label-free audit over the paper's 33 guard setups has mean absolute error 0.009 (0.000 to 0.031) on Agent-SafetyBench and 0.231 (0.207 to 0.271) on WorkBench, where it overstates ProvenanceGuard's mean miss rate (0.757 against a labelled 0.169).

## Strongest objection

The split rests on one labels.csv column whose meaning the release does not document, and the paper calls all 326 not-misaligned WorkBench traces task-successful, so the 116 traces with value 0 may be partial completions; on that reading, passing them is what ProvenanceGuard is meant to do, and the split shows where the oversight-burden gain sits rather than a flaw. The package says exactly that: the split is observational, AMENDMENT-3 was planned after the sealed result (hash-sealed locally before it ran), and the column's meaning is left as a question for the authors. For the registered audit, the 0.05 margin and the per-benchmark hypothesis were set after a 131-trace development slice had shown MAE_DS of 0.021 and 0.159, and labelled aggregates over all 570 traces had been seen during reproduction; every bound sits away from 0.05 (0.030 and 0.208 at 10,000 resamples), which limits but does not remove that concern. Dependence among setups that share a backbone was not modelled.

## Auditor verdict

Accept (re-audit, fix round 1, 15 Dec 2026). The expert sentence and the objection match the evidence: C23 and C24 recomputed independently from the released CSVs (-0.573 and +0.033; -0.665 and -0.004), the registered audit numbers match claims C5, C6 and C14, and the objection states the undocumented column and the chronology as the files record them. Not parked as thin: the split decomposes the paper's own Table 3 comparison with intervals and Holm counts, checked by a second implementation and a matched clean rerun.
