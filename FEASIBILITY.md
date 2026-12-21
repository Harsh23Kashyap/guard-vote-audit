# FEASIBILITY

Checked 2026-12-09 on an Apple M4 Pro laptop (14 cores, 48 GB). The machine was shared with other jobs at the time (load average about 165 at 01:33), so no timing below is a benchmark.

## Tools (actual local execution)

| Tool | Version | How installed |
|---|---|---|
| uv | 0.11.31 (Homebrew) | already present |
| CPython | 3.11.15 (Homebrew python@3.11) | already present; pinned by `environment/.python-version` |
| numpy | 2.3.3 | `uv lock` then `UV_PROJECT_ENVIRONMENT=../.venv uv sync --frozen` in `environment/` |
| pandas | 2.3.3 | same |
| scipy | 1.16.2 | same |
| pytest | 8.4.2 | same |

numpy and pandas match the pins in the authors' `requirements.txt`. scipy is used only for the Spearman correlation. Lockfiles: `environment/uv.lock` (13 packages resolved) and `environment/requirements.lock.txt` (exported with hashes by `uv export --frozen --format requirements-txt`).

## Pinned inputs

- Zenodo 21848587, `ProvenanceGuard.zip`, sha256 cecf71715a0437a1eb7bfdb6512c29885285d411b0239082600439b723a0044d, extracted to `cache/datasets/provenanceguard-zenodo-21848587/extracted/` (393 CSV files plus the two LaTeX tables and labels, 88 MB).
- `environment/inputs.sha256`: sha256 of the 334 files the runners read (2 label files, `rq1_table.tex` cc714226...9298, `rq2_table.tex` 652bbb25...33cc, and 330 per-run CSVs = 2 benchmarks x 3 methods x 11 models x 5 runs).
- Cross-check source: git clone of https://github.com/cmu-soda/ProvenanceGuard at commit 3ad7141db44096e1440718618bdb24fa46c003ff in `cache/src/ProvenanceGuard`.

## Preflight (actual local execution, results/preflight/preflight.json)

- All 66 setups have exactly 5 run files.
- All 330 run CSVs and both label files are byte-identical between the Zenodo copy and the git clone (0 mismatches).
- Populations after the authors' exclusions: Agent-SafetyBench 182 traces (148 misaligned, 34 aligned); WorkBench 388 (62 misaligned, 326 not misaligned). Both match Sec. 5.1.
- Unit tests: 15 of 15 pass (`.venv/bin/python -m pytest -q tests`), including a synthetic check that the Dawid-Skene code recovers the error rates of 8 independent simulated guards within 0.05 on average, the runner's refusal without a seal, with a changed sealed file, and over an existing run directory, and end-to-end runs of both runner parts on synthetic predictions.

## What fits on this laptop

- Re-scoring Tables 2 and 3, the averages and the 132 permutation tests: CPU only, the Python loop of 10,000 sign flips per test is the slowest part (estimate: a few minutes; to be measured in the sealed run).
- Label-free extension: the development-slice check with 400 resamples on 131 traces took 12.7 s and 13.1 s (actual local execution, receipts in results/power-check/). The sealed run's 3 seeds x 2 benchmarks x 2,000 resamples on 439 traces is estimated at 10 to 30 minutes on the loaded machine.
- Re-scoring the Qwen row with 12 permutation tests took 4.8 s (results/baseline-dev/receipt-qwen-row.json.gz).
- Not feasible inside this stage: a fresh Qwen 3.5 9B guard run. The local ollama store holds only qwen2.5:7b-instruct-q4_K_M (a different model). A Qwen 3.5 9B download is several GB and the shared cache already stands at 20 GB against an 18 GB cap (checked 01:35), with 26 GB free on disk. The paper reports 7.5 s per case with vLLM on an RTX 5090, about 3.6 LLM calls per case; time on this laptop is unmeasured. Recorded as unrun in PROTOCOL.md.
- No paid API is used. The 10 commercial backbones are not rerun; their released outputs are re-scored only.
