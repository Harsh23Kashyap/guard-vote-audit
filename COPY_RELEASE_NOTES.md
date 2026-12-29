# Website wording clarification

## Reading the historical planning files

GAP.md and IDEAS.md retain the original planning hypotheses. Their phrases about traces held out from all design work, recovering each setup, a floor on any vote/ensemble, or a tie showing no added value are superseded by FINDINGS.md and ERRATA.md. Labelled aggregates over all570traces were seen before the reserved-cohort extension. The primary endpoint is mean absolute error across33setups, not a guarantee for each setup. Shared misses describe saved vote patterns and the tested majority rule; they do not bound every possible aggregator. The estimator comparison resolved neither superiority nor equivalence. The WorkBench diagnostics do not isolate dependence, task completion or voter composition as a cause. No historical planning claim should be read as a new result.


The website now distinguishes a missing/error guard prediction from a recorded miss for case1034. The scorer drops invalid predictions before averaging; treating the excluded case as a miss gives the already reported0.049 rather than0.042. No prediction or rate was changed.

The limitations now state Dawid–Skene’s conditional-independence assumption precisely: errors are independent given the true class. Shared backbones may share errors; this study did not fit a dependence-aware model. The proposed local guard run is an example of how new generations could be added, not the sole possible route. It remains unrun.

Only website/index.html and its built counterpart changed. All173 other previously tracked files, including compiled JavaScript/CSS, public data, scientific source, results, claims, seals and MANIFEST.sha256, were retained byte for byte. MANIFEST.sha256 is a historical inventory; RELEASE_FILES.sha256 inventories the current tracked release, excluding itself.

Checks: direct Vite build, TypeScript and deterministic saved-data projection. The scoped browser report records desktop/phone selections and real export checks. No model inference, Dawid–Skene fit, bootstrap or new experiment was run. Full manual screen-reader, visual, accessibility and performance review remains open.
