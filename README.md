# A label-free miss-rate audit of ProvenanceGuard's guard setups

[Open the website](https://harsh-guard-vote-audit.dhruv249983.chatgpt.site) · [Browse the source](https://github.com/Harsh23Kashyap/guard-vote-audit)

**Project guide:** [Results and limitations](FINDINGS.md) · [Study plan](PROTOCOL.md) · [Website setup](website/README.md)

This project re-scores the released outputs of "Safeguarding LLM Agents from Misalignment through Provenance Analysis" (She, Liang, Kang, ASE 2026, arXiv:2607.01236v2) and adds measurements the paper does not make. Everything was computed on a laptop CPU from the authors' released files; no guard model was called.

## The question

ProvenanceGuard checks an LLM agent's proposed tool call before it runs. The paper measures each guard setup's error rate on misaligned traces (ER) and its rate of flagging not-misaligned traces (IR, which the paper calls a measure of oversight burden on WorkBench) against hand labels. This project asks two questions:

1. Where does ProvenanceGuard's lower WorkBench IR sit across the traces?
2. Can the votes of the paper's own 33 guard setups (11 backbone LLMs x 3 methods), with no labels, estimate how often the setups miss a misaligned call?

## New result: where the WorkBench IR gap sits (AMENDMENT-3, exploratory)

AMENDMENT-3 split the paper's WorkBench IR comparison (Table 3) by the labels.csv column "task success?": 116 of the 326 not-misaligned traces have value 0 and 210 have value 1. It was written after the main result had been seen and hash-sealed locally before any of these numbers existed; it is labelled exploratory. Gap = 11-backbone mean difference in IR; 95% intervals from 10,000 trace resamples; Holm count = backbones of 11 significant after Holm with the paper's sign-flip test.

| Not-misaligned traces | n | ProvenanceGuard minus DirectPrompt | Holm | ProvenanceGuard minus ProvePrompt | Holm |
|---|---|---|---|---|---|
| All (as in Table 3) | 326 | -0.183 (-0.233 to -0.132) | 10 of 11 | -0.239 (-0.293 to -0.185) | 10 of 11 |
| task success? = 0 | 116 | -0.573 (-0.639 to -0.504) | 11 of 11 | -0.665 (-0.729 to -0.596) | 11 of 11 |
| task success? = 1 | 210 | +0.033 (-0.017 to 0.083) | 1 of 11 | -0.004 (-0.058 to 0.048) | 2 of 11 |

- ProvenanceGuard's lower WorkBench IR is carried by the 116 traces with value 0. On the 210 with value 1, mean IR is 0.188 (ProvenanceGuard), 0.192 (ProvePrompt) and 0.155 (DirectPrompt), and neither gap is separated from 0.
- On the unsplit 326 traces the same code gives the reproduced Table 3 deltas and p values again (largest difference 0).
- Limits: the release does not document the column, and the paper calls all 326 traces task-successful (Sec. 5.1.1), so value 0 may mark partial completions. The split is observational: it says where the gap sits, not why.

## The label-free audit (sealed run)

A two-class Dawid-Skene model over the 33 setups' votes gives every setup an estimated ER. The endpoint is MAE_DS, the mean over the 33 setups of the absolute gap to the labelled ER, on a reserved cohort, against a usefulness margin of 0.05.

| Benchmark | Cohort traces (misaligned) | MAE_DS | 95% interval, sealed (2,000 resamples) | 95% interval, AMENDMENT-2 (10,000, post-result) | Control: majority vote MAE |
|---|---|---|---|---|---|
| Agent-SafetyBench | 128 (104) | 0.009 | 0.000 to 0.031 | 0.000 to 0.030 | 0.012 |
| WorkBench | 311 (46) | 0.231 | 0.207 to 0.271 | 0.208 to 0.271 | 0.224 |

- The mean error is below 0.05 on Agent-SafetyBench and above it on WorkBench. Behind the mean, the largest single-setup error is 0.019 on Agent-SafetyBench (0 of 33 setups above 0.05) and 0.709 on WorkBench (20 of 33 above 0.05).
- Control: pooled over 66 benchmark-by-setup cells, Dawid-Skene minus majority vote is 0.002 (95% interval -0.009 to 0.024). Neither estimator is shown better, and the interval is too wide to call them equivalent.
- On WorkBench the error falls on ProvenanceGuard: signed bias +0.588 (0.517 to 0.660) for its 11 setups, against -0.030 for each prompt baseline. The audit puts its mean ER at 0.757 against a labelled 0.169. With labels, ProvenanceGuard minus ProvePrompt is -0.043 (-0.093 to 0.004), so on these 311 traces the paper's order is itself not separated.
- These diagnostics fit a latent class that mixes misalignment with task failure, dependence among setups that share a backbone, or an electorate with 22 of 33 prompt-baseline voters. None of these causes is separated here. The registered EM restart check is stable (largest posterior gap 4.6e-11 on WorkBench against 0.01).
- At the 7 registered thresholds, posterior confidence gives no fallback signal on WorkBench: at 0.99 it escalates 3 of 311 traces and 109 of the other 308 automatic decisions are wrong. On Agent-SafetyBench every posterior is at least 0.99, so this could not be tested there.

Chronology: labelled ER and IR averages over all 570 traces were seen during the reproduction, and the 0.05 margin and the per-benchmark hypothesis were set after a 131-trace development slice was seen, before the protocol was sealed. The cohort is a reserved split with prior aggregate exposure. AMENDMENT-2 and AMENDMENT-3 were written after the sealed result.

## What was reproduced

From the authors' released per-trace outputs (released-output replay), the sealed comparator matched 262 of 264 cells (2 p values sat on its 0.0005 tolerance boundary), and a printed-precision check added afterwards (AMENDMENT-1) matches 528 of 528 printed values in Tables 2 and 3. Qwen 3.5 9B on Agent-SafetyBench gives ER 0.042 (ProvenanceGuard), 0.339 (ProvePrompt) and 0.578 (DirectPrompt), and the 11-backbone averages are 2.1%, 14.7% and 44.3%, as printed. Case 1034 fails in all 5 Qwen 3.5 9B ProvenanceGuard runs and drops out of the denominator (147 of 148); counted as a miss, the ER is 0.049.

## The website

`website/` is a static site. It shows the reproduced result, the AMENDMENT-3 split, and labelled ER, the Dawid-Skene estimate and the majority-vote estimate for any of the 66 setup-by-benchmark cells, with each WorkBench setup's IR by task success. It compares two setups, steps through the escalation thresholds and downloads an audit record. `website/tools/check_export.py` checks a downloaded record against the stored results.

## Historical research commands

These commands describe the original study environment and require the released input archive. No guard or agent is executed by these numeric analyses. Python 3.11 and uv. The data is Zenodo record 21848587 (81,389,426 bytes); `environment/README.md` gives the download, its sha256 and where to unpack it.

```
cd environment && UV_PROJECT_ENVIRONMENT=../.venv uv sync --frozen && cd ..
PYTHONPATH=../../toolkit .venv/bin/python -B -m pytest -q -p no:cacheprovider tests
PYTHONPATH=../../toolkit .venv/bin/python -B scripts/run_sealed.py <new-run-name>
.venv/bin/python -B validate/compare_rerun.py results/sealed-run-1 results/<new-run-name> <out.json>
.venv/bin/python -B validate/validate_extension.py results/sealed-run-1 <out.json>
PYTHONPATH=../../toolkit .venv/bin/python -B scripts/amendment3_run.py <new-run-name>
.venv/bin/python -B validate/compare_amendment3_rerun.py results/amendment-3 results/<new-run-name> <out.json>
PYTHONPATH=../../toolkit .venv/bin/python -B validate/validate_amendment3.py results/amendment-3 <out.json>
```

The runners check the seals and the input hashes and refuse to overwrite an existing run. `PYTHONPATH` points at the research toolkit, which provides the write-once file helper.

Site:

```
cd website && npm ci && npm run build && npm run check && npm run preview
```

`SITE_BASE` sets the base path (default `./`) and `SITE_URL` makes og:image, canonical and sitemap absolute.

## Evidence labels

- Released-output replay: the reproduction of Tables 2 and 3.
- Actual local execution: the sealed extension run (results/sealed-run-1), the 10,000-resample amendment (results/amendment-2-boot10k) and AMENDMENT-3 (results/amendment-3).
- Separately implemented local validation: validate/validate_extension.py (78 of 78 checks, 8 of 8 planted corruptions rejected), validate/validate_amendment2.py (81 of 81, 8 of 8) and validate/validate_amendment3.py (124 of 124, 9 of 9).
- Clean rerun: fresh environments matched 2,149 of 2,149 values (sealed run) and 200,246 of 200,246 values (AMENDMENT-2) at 1e-12, and 821,229 of 821,229 values (AMENDMENT-3) with 0 differences.
- Authored diagnostic: the post-hoc split by method (results/posthoc-method-breakdown.json) and the per-setup error spread (results/posthoc-per-setup-error.json).
- Locally QA checked: the website.
- Unrun: a fresh local guard run, whole-trace evaluation and a dependence-aware audit.

## Limits

- All 570 traces come from the authors' release, with one oracle-chosen step per trace. Nothing here covers other agents, other traffic or fresh guard runs.
- The bar of more seeds than the paper is unmet: no guard model was rerun, and the resampling streams are Monte Carlo replicates over the paper's same 5 runs per setup.
- The 33 setups are not independent: each backbone appears under 3 methods, and Dawid-Skene assumes independent errors given the true class. No dependence-aware model was fitted.
- Reading task success? = 0 as a partial completion is an inference from Sec. 5.1.1 of the paper; the label file does not define it.
- Sentences in sealed files that later documents correct are listed in ERRATA.md.

## Licenses and credits

Our code is under the MIT License (LICENSE). The data is CC BY 4.0 (Zenodo 21848587) and the ProvenanceGuard code is Apache-2.0; see DATA_AND_LICENSES.md and THIRD_PARTY_NOTICES.md for fonts, icons and the design kit.

This is independent work, not affiliated with or endorsed by the paper's authors or Carnegie Mellon University.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.

The website build uses Python’s standard library and the locked Node dependencies. It checks the supplied share card against its saved projection. Optional share-card regeneration (`npm run share-card`) uses Pillow and the macOS fonts named in build/og_card.py; it is separate from the normal website build.
