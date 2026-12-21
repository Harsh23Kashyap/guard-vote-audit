# validate

Second implementations and rerun comparisons. Each writes its output once and refuses to overwrite.

- validate_extension.py <run-dir> <out.json>: recomputes the sealed run from the released CSVs with its own code and bootstrap, and runs 8 planted corruptions that must be rejected.
- validate_amendment2.py: the same for the 10,000-resample amendment.
- compare_rerun.py <first> <rerun> <out.json>: field-by-field comparison at 1e-12.
- compare_amendment2_rerun.py: the same for the amendment.
- validate_amendment3.py <run-dir> <out.json>: the same for AMENDMENT-3 (stratified WorkBench IR, cohort intervals, ProvenanceGuard-only audit), with 9 planted corruptions.
- compare_amendment3_rerun.py: the same field-by-field comparison for the AMENDMENT-3 clean rerun.
