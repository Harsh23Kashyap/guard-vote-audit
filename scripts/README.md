# scripts

Runners, run from the package folder with the toolkit on `PYTHONPATH=../../toolkit`.

- run_sealed.py <run-name>: the sealed run (reproduction of Tables 2 and 3 plus the extension) into results/<run-name>. It checks the seal and the input hashes and refuses to overwrite.
- amendment2_boot10k.py: the 10,000-resample bootstrap of AMENDMENT-2.
- amendment1_repro_check.py: the printed-precision comparison of AMENDMENT-1.
- amendment3_run.py <run-name>: AMENDMENT-3 (exploratory): WorkBench IR split by task success?, cohort bias and ordering intervals, EM restart readout, the ProvenanceGuard-only audit. It checks both seals and refuses to overwrite.
- baseline_dev.py, power_check.py, power_check2.py: development-slice checks made before the seal.
- preflight.py <out.json>: file counts, the Zenodo copy against the git clone, and the populations.
- posthoc_method_breakdown.py: the post-hoc split of MAE_DS by method (authored diagnostic).
- posthoc_per_setup_error.py <extension.json> <out.json>: the largest single-setup error and the count above 0.05 per benchmark (authored diagnostic).
- receipt.py: runs one command and keeps a gzip receipt.
- common.py: shared paths; the data root is `../../cache/datasets/provenanceguard-zenodo-21848587/extracted` or `PG_DATA_ROOT`.
