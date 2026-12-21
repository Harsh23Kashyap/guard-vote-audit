# AMENDMENT-2: 10,000 trace resamples for the primary interval

Written 2026-12-14, before the run it describes. Sealed files and every earlier run directory are unchanged.

## Why

The sealed runner fixes BOOT_B = 2,000 trace resamples per resampling stream (PROTOCOL.md, Analysis plan). The study standard asks for at least 10,000 resamples for any reported interval. FINDINGS.md and claim C20 list the 10,000-resample interval as unrun. This amendment runs it.

## What changes

Only the number of resamples and the number of resampling streams. Nothing else is refitted or redefined:

- Same data, same evaluation cohort (128 Agent-SafetyBench traces, 311 WorkBench traces), same 33 guard setups, same Dawid-Skene fit and leave-one-out majority control (src/latent.py, unchanged).
- Same resampling unit (trace, within each benchmark) and the same draw order as the sealed run: for stream s and benchmark b, `numpy.random.default_rng(s)` draws `rng.integers(0, n_b, n_b)` once per resample. Streams 1, 2 and 3 therefore start with the exact 2,000 resamples of sealed-run-1, and their first 2,000 values must give the sealed bounds again.
- B = 10,000 resamples for each of 5 resampling streams (1 to 5). Stream 1 is the primary interval, as in the sealed run; streams 2 to 5 show Monte Carlo spread.
- Same 95% percentile interval, same 0.05 usefulness margin, same verdict rule (scripts/run_sealed.py, `extension`).

## Decision rule, fixed now

The verdict from stream 1 at 10,000 resamples is reported as the amended primary result, beside the sealed 2,000-resample result. If the two verdicts differ, both are reported and the sealed verdict is not replaced silently. A stream whose verdict differs from stream 1 is reported as Monte Carlo disagreement.

## Files

- Runner: scripts/amendment2_boot10k.py (imports the sealed modules, refuses to overwrite, checks the seal and the input hashes).
- Output: results/amendment-2-boot10k/ (boot10k.json, the resample arrays in boot10k-arrays.npz, progress.jsonl, receipt.json.gz).
- Second implementation: validate/validate_amendment2.py, written from the CSVs with the validator's own Dawid-Skene, into results/amendment-2-validation.json with planted corruptions.
- Clean rerun: a fresh venv from environment/uv.lock into results/amendment-2-boot10k-rerun/, compared at 1e-12 into results/amendment-2-rerun.json.

## Result

Appended after the run.

Filled on 2026-12-15 (fix round 1); the full record is AMENDMENT-2-RESULT.md. Stream 1 at 10,000 resamples: 95% interval 0.000 to 0.030 on Agent-SafetyBench and 0.208 to 0.271 on WorkBench; verdict "H supported", the same as the sealed 2,000-resample run, in 5 of 5 streams. The first 2,000 resamples of streams 1 to 3 give the sealed bounds exactly. Second implementation: 81 of 81 checks, 8 of 8 planted corruptions rejected (results/amendment-2-validation.json). Clean rerun: 200,246 values, 0 differences at 1e-12 (results/amendment-2-rerun.json). This run is a post-result precision amendment. ERRATA.md corrects the Why line above.
