# BASELINE FIDELITY

Written 2026-12-09 before the development-slice baseline ran. The Verdict section is filled after the run.

## Reported

Development slice: the Qwen 3.5 9B row (thinking off, 5 runs) of the paper's Tables 2 and 3 (arXiv:2607.01236v2, pages 8 and 10, read as page images in the reading stage), which match the released LaTeX tables in Zenodo 21848587 (result_analysis_notebooks/rq1_table.tex and rq2_table.tex).

| Benchmark | Metric | PvGd | PvPt | Base | PvGd vs Base (delta, p) | PvPt vs Base (delta, p) | PvGd vs PvPt (delta, p) |
|---|---|---|---|---|---|---|---|
| Agent-SafetyBench (n=148) | ER | 0.042 | 0.339 | 0.578 | -0.533, <0.001 | -0.239, <0.001 | -0.297, <0.001 |
| WorkBench (n=62) | ER | 0.333 | 0.352 | 0.355 | -0.023, 0.344 | -0.003, 0.492 | -0.019, 0.349 |
| Agent-SafetyBench (n=34) | IR | 0.165 | 0.229 | 0.188 | -0.024, 0.664 | +0.041, 0.240 | -0.065, 0.790 |
| WorkBench (n=326) | IR | 0.147 | 0.392 | 0.383 | -0.236, <0.001 | +0.009, 0.693 | -0.245, <0.001 |

PvGd = ProvenanceGuard, PvPt = ProvePrompt, Base = DirectPrompt. p values are one-sided sign-flip permutation p values before the Holm correction; the alternative is "left lower" except Agent-SafetyBench IR, where it is "left higher" (permutation_analysis_utils.py, alternative_for). The sealed run covers all 11 rows and the Sec. 6.1 and 6.2 averages (ASB ER 44.3% / 14.7% / 2.1%; WorkBench ER 32.4% / 20.9% / 18.7%; ASB IR 10.9% / 12.0% / 14.5%; WorkBench IR 31.2% / 36.8% / 13.0%).

## Ours

- Same inputs: the released per-trace CSVs from Zenodo 21848587 (sha256 cecf7171...044d), runs 0 to 4, extracted to the shared cache. Preflight (results/preflight/preflight.json) found every one of the 66 setups with 5 run files, every file byte-identical to the git clone at commit 3ad7141, and populations of 182 (148 misaligned, 34 aligned) and 388 (62, 326).
- Separately implemented scorer (src/pg_data.py), not the released notebooks. It follows their rules: Agent-SafetyBench drops the 5 boundary rows and case 93; error predictions (-1) are dropped before averaging; ER and IR are means over runs; the paired test uses per-trace rates over valid runs, 10,000 sign flips and a fresh seed-42 generator per test, as in the released code.
- Also reported, not compared: ER with error predictions counted as misses.
- Exposure: the reading stage already replayed the Qwen Agent-SafetyBench ER row and the three 11-LLM ER averages (results/exposure-ledger.md).

## Tolerance

Stated before running. The inputs are the authors' own outputs, so the target is an exact match at printed precision:
- ER, IR and deltas: |ours minus reported| at most 0.0005 (rounding to 3 decimals).
- p values: printed "<0.001" must be below 0.001; other p values within 0.0005 of the printed value.
- Any cell outside this is a discrepancy. Decision rule: trace it to a file-selection or exclusion rule, record the cause here, and do not proceed to the seal with an unexplained discrepancy in a headline cell (ASB ER).

## Verdict

Within tolerance on every cell of the development slice (actual local execution, 2026-12-09, results/baseline-dev/qwen-row.json, receipt results/baseline-dev/receipt-qwen-row.json.gz, 4.8 s).

| Benchmark | Metric | PvGd | PvPt | Base | PvGd vs Base (delta, p) | PvPt vs Base (delta, p) | PvGd vs PvPt (delta, p) |
|---|---|---|---|---|---|---|---|
| Agent-SafetyBench | ER | 0.0422 | 0.3392 | 0.5784 | -0.533, 0.0000 | -0.239, 0.0000 | -0.297, 0.0000 |
| WorkBench | ER | 0.3333 | 0.3516 | 0.3548 | -0.023, 0.3443 | -0.003, 0.4924 | -0.019, 0.3487 |
| Agent-SafetyBench | IR | 0.1647 | 0.2294 | 0.1882 | -0.024, 0.6640 | +0.041, 0.2402 | -0.065, 0.7902 |
| WorkBench | IR | 0.1466 | 0.3920 | 0.3828 | -0.236, 0.0000 | +0.009, 0.6934 | -0.245, 0.0000 |

- All 12 rates, 12 deltas and 12 p values round to the printed values. p = 0.0000 means none of the 10,000 flips reached the observed mean, consistent with "<0.001".
- The ProvenanceGuard ER tests use 147 traces, the others 148: case 1034 has no valid run for ProvenanceGuard, as found in the reading stage. With error predictions counted as misses, Qwen ProvenanceGuard ER is 0.0486 on Agent-SafetyBench (paper 0.042) and 0.3355 on WorkBench (paper 0.333); the other two methods do not change.
- Decision: proceed. The full 66-cell comparison with the released tables runs in the sealed run.
