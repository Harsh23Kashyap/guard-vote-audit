# Exposure ledger

What labelled outcomes were seen before the protocol seal, and by which step. The extension's evaluation cohort is the set of traces with `split_of(bench, case_id) == "cohort"` (src/pg_data.py; sha256 of "provenanceguard-dev-v1:<bench>:<case id>", first 8 hex digits mod 4 not 0).

| When | Step | Data touched | Labelled outcomes seen | Touches the extension endpoint? |
|---|---|---|---|---|
| 2026-12-09, reading stage | Gate-check replay of released outputs | Agent-SafetyBench, all 182 traces, all 33 setups | Qwen 3.5 9B ER for the 3 methods; the 11-LLM average ER for the 3 methods; case 1034 error predictions | Indirectly: labelled ER averages over all traces (cohort included) were seen; no label-free estimate was computed |
| 2026-12-09, this stage | Preflight | Both benchmarks | Population counts only (148/34, 62/326) | No |
| 2026-12-09, this stage | Development-slice baseline (results/baseline-dev/) | Qwen 3.5 9B setups, both benchmarks, all traces | ER, IR, deltas and permutation p values for the Qwen row | Indirectly: 6 of the 66 labelled cells (Qwen) on all traces |
| 2026-12-09, this stage | Discriminating-power check (results/power-check/power-check.json) | Development slice only (131 of 570 traces), all 66 setups | Labelled and estimated ER on development traces; pooled MAE difference | Development traces only; cohort traces not scored |
| 2026-12-09, this stage | Second check after the design change (results/power-check/power-check2.json) | Development slice only | Per-benchmark MAE_DS and intervals; WorkBench posterior by label and by the "task success?" column | Development traces only |

Fixed before any extension number was seen: the two estimators (Dawid-Skene on per-setup majority votes; leave-one-out majority vote), the split rule and salt, and the bootstrap. Changed after the development check, before the seal, with the reason in PROTOCOL.md (Discriminating-power check): the primary endpoint (from the pooled MAE difference to per-benchmark MAE_DS against 0.05), the hypothesis, and the added WorkBench mechanism check. The 0.05 margin was set after the development MAE values were seen.
