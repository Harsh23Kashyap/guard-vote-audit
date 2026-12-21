# Data and licenses

## Inputs (not shipped in this folder)

- Per-trace results and labels: Zenodo record 21848587 (concept DOI 10.5281/zenodo.19342590), file ProvenanceGuard.zip, 81,389,426 bytes, sha256 cecf71715a0437a1eb7bfdb6512c29885285d411b0239082600439b723a0044d, Creative Commons Attribution 4.0. Credit: She, Liang, Kang, "Safeguarding LLM Agents from Misalignment through Provenance Analysis", ASE 2026, arXiv:2607.01236. The 334 files the runner reads are listed with their hashes in environment/inputs.sha256.
- ProvenanceGuard code: https://github.com/cmu-soda/ProvenanceGuard at commit 3ad7141db44096e1440718618bdb24fa46c003ff, Apache License 2.0. Used only for an optional byte-for-byte cross-check of the released CSVs; no file from it is copied here. The Agent-SafetyBench and WorkBench material in that repository is MIT licensed.

## Outputs in this folder

- results/: numbers computed from the CC BY 4.0 data above. They are derived data; reuse them with the same attribution.
- website/public/data.json and website/dist/: a projection of results/sealed-run-1, results/amendment-2-boot10k and results/amendment-3, credited on the page.

## Our code and text

- MIT License (LICENSE), for src/, scripts/, tests/, validate/, environment/ and the website source.

## Python dependencies (environment/uv.lock)

- numpy 2.3.3, pandas 2.3.3 and scipy 1.16.2 (BSD 3-Clause), pytest 8.4.2 (MIT), on Python 3.11.

## Website

- Fonts, icons and the scroll moment code: see THIRD_PARTY_NOTICES.md (SIL Open Font License 1.1, ISC, MIT).
- Build tools Vite (MIT) and TypeScript (Apache License 2.0) are not shipped.
