# AMENDMENT-1: reproduction comparator ties at the 0.0005 boundary

Written 2026-12-09 after sealed-run-1 finished. Sealed files are unchanged; sealed-run-1 is kept as it ran.

## What happened

sealed-run-1 reported 2 reproduction mismatches out of 264 compared cells (132 rates and 132 tests, each test checked on its delta, p value and Holm decision) (results/sealed-run-1/reproduction.json, "mismatches"):

- IR, Agent-SafetyBench, PvGd vs PvPt, Gemini 3 Flash: our p = 0.1785, printed 0.178.
- IR, Agent-SafetyBench, PvPt vs Base, Claude Haiku 4.5: our p = 0.0545, printed 0.054.

## Cause

The sealed comparator accepts a p value when |ours minus printed| <= 0.0005. Both values sit exactly on that boundary, and in binary floating point the difference is a hair above 0.0005, so the test fails. Python's f"{x:.3f}" prints 0.1785 as 0.178 and 0.0545 as 0.054 (the stored doubles are just below the half), which is what the released tables show. The deltas (0.0765 and 0.0892) and the Holm decisions (not significant) agree with the printed cells.

## Correction

A separate check, scripts/amendment1_repro_check.py, reads sealed-run-1's reproduction.json and compares every value at the printed precision: our value formatted with f"{x:.3f}" must equal the printed cell, and a printed "<0.001" needs ours below 0.001. It refits nothing. Output in a new directory, results/amendment-1-repro-check/ (repro-check.json and a gzip receipt).

Result: 528 of 528 values match (132 rates, 132 deltas, 132 p values, 132 Holm decisions), 0 mismatches.

## Effect on the extension

None. The extension uses the same per-trace predictions and labels; the comparator only affects the reproduction report. The primary endpoint, intervals and verdict in results/sealed-run-1/extension.json stand as run.
