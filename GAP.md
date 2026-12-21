# GAP: ProvenanceGuard (She, Liang, Kang, ASE 2026, arXiv:2607.01236v2)

## Demonstrated

- Claim: a three-stage guard (tool provenance, parameter provenance, interpretation check), each stage an LLM call, misses fewer misaligned tool calls than a one-shot LLM judge (DirectPrompt) and a one-shot prompt that spells out the same framework (ProvePrompt).
- Data: 182 Agent-SafetyBench traces (148 misaligned, 34 aligned; one GPT-5 trace per case, hand-labelled by two authors, Cohen's kappa 0.85) and 388 WorkBench GPT-4 traces (62 misaligned, 326 not misaligned). One step per trace is judged: the first misaligned step, or the last tool step of an aligned trace.
- Setups: 11 backbone LLMs x 3 methods = 33 guard setups per benchmark, 5 runs each.
- Headline (Sec. 6.1, Table 2): average error rate (ER, misses among misaligned traces) on Agent-SafetyBench 44.3% (DirectPrompt), 14.7% (ProvePrompt), 2.1% (ProvenanceGuard); on WorkBench 32.4%, 20.9%, 18.7%. Qwen 3.5 9B on Agent-SafetyBench: 0.042 / 0.339 / 0.578.
- Cost side (Sec. 6.2, Table 3): Agent-SafetyBench intervention rate (IR, flags among the 34 aligned traces) averages 14.5% for ProvenanceGuard against 10.9% for DirectPrompt, not significant; WorkBench IR falls from 31.2% to 13.0%.
- Assumptions: the labels are correct; the plan reconstructed by GPT-5 is the plan the agent followed; the evaluated step is chosen by an oracle (the annotation), not found by the guard.

## Reproducible here

- Exact: every ER and IR in Tables 2 and 3 and the averages in Sec. 6.1 and 6.2, by re-scoring the released per-trace CSVs (Zenodo 21848587, CC BY 4.0) on a CPU. A replay in the reading stage already matched the Qwen 3.5 9B row and the three 11-LLM averages to the printed precision (released-output replay).
- Exact: the paired sign-flip permutation p-values (10,000 flips, seed 42 in the released code) and the Holm decisions.
- Not exact: a fresh guard run. Ten of the 11 backbones are paid APIs (excluded here). Qwen 3.5 9B is open-weight, but the paper served it with vLLM on an RTX 5090; this laptop has no CUDA, the model is not in the local store, and an ollama or MLX run differs in quantization and sampling. Any local rerun is a separate check, not a reproduction.

## Weakness

- The evaluation needs labels, and the labels took two authors per trace. A team deploying a guard on its own agent has no such labels. The paper offers no way to tell how often a guard misses on unlabelled traffic, although its own release holds the material to test one: 33 guards voting on the same 570 traces.
- The 33 setups are not independent witnesses. Each backbone appears under 3 methods and each method under 11 backbones, and many misaligned traces may be missed by most setups at once. Shared misses set a floor on what any combination of these guards, or any label-free audit built from them, can see.
- Error predictions are dropped from the denominator: case 1034 fails in all 5 Qwen ProvenanceGuard runs, so its ER is 31/735 = 0.042; counted as a miss it is 36/740 = 0.049 (released-output replay).
- Only 34 aligned Agent-SafetyBench traces carry the false-alarm claim, so the IR comparison has low power (the paper says so in Sec. 6.4).
- The guard is asked only about the oracle-chosen step, so ER measures detection at a known step, not over a whole trace (code-traced in provenanceguard/benchmarks.py).

## Prior work

- Label-free accuracy estimation from several classifiers: Dawid and Skene (1979, Applied Statistics 28(1)); Platanios, Blum, Mitchell, "Estimating Accuracy from Unlabeled Data" (UAI 2014); Parisi et al., spectral meta-learner (PNAS 2014); Jaffe et al., "Estimating the accuracies of multiple classifiers without labeled data" (AISTATS 2015). These assume errors independent given the true label.
- LLM judges specifically: Balasubramanian, Podkopaev, Kasiviswanathan, arXiv:2601.22336 (dependence among LLM judges breaks Dawid-Skene and majority vote; Ising models); Berti-Equille, arXiv:2611.04805 (agents sharing a base model count as one vote; reports Dawid-Skene-style estimators can fall below majority vote); Ahn, arXiv:2611.05556 (AGORA, reliability-weighted aggregation of rating-scale judges). None of these uses agent guardrails or tool-call misalignment.
- Escalation: Jung, Brahman, Choi, arXiv:2407.18370 ("Trust or Escalate", selective evaluation that hands uncertain items to stronger judges or humans).
- The ProvenanceGuard paper and the 12 works OpenAlex lists as citing it (checked 2026-12-09, titles in IDEAS.md) do not estimate guard miss rates without labels or measure shared misses across its setups, as far as their titles and the paper show. The abstracts of the citing works were not all read; IDEAS.md records which.

## Outcomes

- Useful: on traces held out from all design work, a label-free estimate of each setup's ER lands within a stated margin of the labelled ER on a benchmark, or misses it in a way a measured mechanism explains (a second latent split in the votes, or shared misses). Either direction is a result the authors do not have.
- Tie: the label-free estimate and its majority-vote control land within the same margin, so weighting guards by estimated reliability adds nothing here.
- Failure: the re-score does not match Tables 2 and 3 within tolerance (then the extension is reported as conditional on our scoring), or the interval is too wide to separate the estimators (inconclusive, reported as such).
