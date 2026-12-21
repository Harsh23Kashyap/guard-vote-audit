# SELECTION: candidate papers by Eunsuk Kang (2023 on)

Checked 2026-12-09. Authorship and affiliations come from page 1 of each arXiv PDF. Licenses come from the LICENSE file at the repository root (main and master branches fetched from raw.githubusercontent.com); "no LICENSE found" means neither branch had LICENSE, LICENSE.md or LICENSE.txt at the root. Venues are given only where the paper states them.

Feasibility gate: authorship verified; paper open access; code released with a license; data public; the primary experiment runs on a CPU-only Apple laptop with free tools (local open-weight models through ollama or MLX are allowed); the reported effect still shows at a scale this laptop can run.

Substance scores: scientific value /30, centrality to the professor's current work /25, headroom for one new result /20, scale invariance /15, application and fit /10.

## 1. Safeguarding LLM Agents from Misalignment through Provenance Analysis (ProvenanceGuard)

- Venue and year: ASE 2026 (41st IEEE/ACM International Conference on Automated Software Engineering), DOI 10.1145/3832783.3837535.
- Authors: Yining She, Yiliang Liang, Eunsuk Kang; all Carnegie Mellon University. Kang is the last of 3 authors.
- Open access: https://arxiv.org/abs/2607.01236 (v2, 10 Aug 2026), CC BY 4.0 per page 1.
- Code: https://github.com/cmu-soda/ProvenanceGuard, commit 3ad7141db44096e1440718618bdb24fa46c003ff, Apache License 2.0 (LICENSE read). Upstream material from Agent-SafetyBench and WorkBench stays under their MIT licenses (README, "License" section).
- Data: Zenodo record 21848587 (concept DOI 10.5281/zenodo.19342590), CC BY 4.0: traces, the authors' trace labels, precomputed plans and per-trace prediction CSVs for 11 LLMs x 3 methods x 2 benchmarks, 5 runs each.
- Gate: authorship pass; access pass; artifact pass; data pass; compute pass (re-scoring the released CSVs needs only Python on a CPU; a local rerun of the 182 Agent-SafetyBench traces with a Qwen model through ollama is possible; the paper's own Qwen 3.5 9B run used one NVIDIA RTX 5090); scale pass (the full benchmarks are 182 and 388 traces, small enough to use whole).
- Gate check run on 2026-12-09 (released-output replay, not yet sealed): from the released Qwen 3.5 9B CSVs, error rate on misaligned Agent-SafetyBench traces is 0.0419 for ProvenanceGuard, 0.3392 for the single-step variant and 0.5784 for the LLM-as-a-judge baseline, against 0.042, 0.339 and 0.578 in Table 2; averaged over the 11 LLMs it is 0.0207, 0.1473 and 0.4429, against 2.1%, 14.7% and 44.3% in Section 6.1.
- Scores: 27 + 24 + 17 + 13 + 10 = 91.

## 2. Towards Verifiably Safe Tool Use for LLM Agents

- Venue and year: ICSE-NIER 2026, DOI 10.1145/3786582.3786839.
- Authors: Aarya Doshi (Georgia Institute of Technology), Yining Hong (CMU), Congying Xu (HKUST), Eunsuk Kang (CMU), Alexandros Kapravelos (NC State), Christian Kästner (CMU). Kang is 4th of 6.
- Open access: https://arxiv.org/abs/2601.08012 (v1), CC BY 4.0 per page 1.
- Code and data: none linked in the paper or its arXiv source; Section 5 describes an Alloy model but releases no file.
- Gate: artifact fail; it is a 5-page vision paper with no measured numbers to reproduce.
- Scores: 18 + 15 + 6 + 4 + 10 = 53.

## 3. Don't Make Models Guess Security and Safety: Symbolic Guardrails for Domain-Specific AI Agents

- Venue and year: arXiv preprint 2604.15579 (v2, 5 Jul 2026); no venue stated in the PDF.
- Authors: Yining Hong, Yining She, Eunsuk Kang, Christopher S. Timperley, Christian Kästner; all Carnegie Mellon University. Kang is 3rd of 5.
- Code: https://github.com/hyn0027/agent-symbolic-guardrails, Apache License 2.0 (LICENSE read). Data: a Hugging Face dataset linked from the README (license not checked).
- Gate: authorship pass; artifact pass; compute not verified (Study 3 runs agent experiments whose model and cost are described only in a sub-folder README that was not read); scale unknown.
- Scores: 24 + 20 + 14 + 9 + 9 = 76.

## 4. RAG Makes Guardrails Brittle? Investigating Robustness of Guardrails under RAG-style Contexts

- Venue and year: arXiv preprint 2510.05310 (v2, 20 Nov 2026); no venue stated in the PDF.
- Authors: Yining She (CMU), Daniel W. Peterson (Matter), Marianne Menglin Liu (Oracle Cloud Infrastructure), Vikas Upadhyay (Oracle Cloud Infrastructure), Mohammad Hossein Chaghazardi (Amazon Web Services), Eunsuk Kang (CMU), Dan Roth (Oracle Cloud Infrastructure and University of Pennsylvania). Kang is 6th of 7.
- Code and data: no repository linked in the arXiv source (only third-party links such as bm25s and Llama model licenses).
- Gate: artifact fail.
- Scores: 22 + 14 + 14 + 10 + 7 = 67.

## 5. Refusal Is Not Robustness: Measuring Harmful Reachability in Autoregressive Language Models

- Venue and year: arXiv preprint 2610.22754 (v1, 15 Oct 2026); the repository README says it accompanies an ICLR 2027 submission.
- Authors: Parv Kapoor (Carnegie Mellon University and General Robotics), Teresa Fortes (CMU and University of Porto), Claudia Mamede (CMU and University of Porto), Rui Abreu (University of Porto), Jonathan Aldrich (CMU), Eunsuk Kang (CMU). Kang is last of 6.
- Code: https://github.com/smc879572-pixel/BCA, no LICENSE found; the README calls it "an early snapshot".
- Gate: license fail (would stay in private/); compute doubtful (continuation trees over many sampled prefixes of an LLM).
- Scores: 23 + 16 + 12 + 6 + 5 = 62.

## 6. FASR: Automated Identification of Unsafe Control Actions in STPA

- Venue and year: arXiv preprint 2605.30697 (v1, 29 May 2026); no venue stated in the PDF.
- Authors: Ian Dardik, Yining She (CMU School of Computer Science), Sam Procter, Keaton Hanna, Lutz Wrage (CMU Software Engineering Institute), Eunsuk Kang (CMU School of Computer Science). Kang is last of 6.
- Code: https://github.com/cmu-sei/fasr, no LICENSE found; build needs an Eclipse 2025-06 workspace and Maven, with traces from TLA+ or FSP models.
- Gate: license fail; toolchain is a compile-from-source Java and Eclipse setup; the evaluation is one case study (a braking system control unit).
- Scores: 20 + 15 + 10 + 10 + 5 = 60.

## 7. FairSense: Long-Term Fairness Analysis of ML-Enabled Systems

- Venue and year: ICSE 2025 (arXiv comment).
- Authors: Yining She (CMU), Sumon Biswas (Case Western Reserve University), Christian Kästner (CMU), Eunsuk Kang (CMU). Kang is last of 4.
- Open access: https://arxiv.org/abs/2501.01665 (v1).
- Code: https://github.com/cmu-soda/FairSense, MIT License (LICENSE read). Python 3.7 plus R 4.2.3 for one case study.
- Gate: pass on authorship, artifact and data; compute pass (Monte-Carlo simulation on CPU); topic is long-term fairness, not agent tool use.
- Scores: 21 + 12 + 13 + 12 + 4 = 62.

## 8. Runtime Monitoring of Perception-Based Autonomous Systems via Embedding Temporal Logic

- Venue and year: arXiv preprint 2605.12651 (v2, 14 May 2026); no venue stated in the PDF.
- Authors: Parv Kapoor (CMU), Abigail Hammer (CMU), Ashish Kapoor (General Robotics), Karen Leung (University of Washington), Eunsuk Kang (CMU). Kang is last of 5.
- Code: https://github.com/ETLMonitoringAuthors/ETLMonitoring, no LICENSE found; setup uses a conda environment or Docker and simulator assets (ManiSkill, MetaWorld, DROID).
- Gate: license fail; Docker path excluded on this laptop; simulator and world-model checkpoints make the CPU fit doubtful.
- Scores: 22 + 14 + 12 + 6 + 4 = 58.

## Chosen paper

Chosen: Safeguarding LLM Agents from Misalignment through Provenance Analysis (ProvenanceGuard), She, Liang and Kang, ASE 2026.

Why it won: it is the only candidate that passes every gate and is also Kang's own recent work on checking agent tool calls before they run (he is senior author); its full artifact (Apache-2.0 code, CC BY 4.0 per-trace results for 33 guard setups on 570 traces) lets the headline numbers be re-scored exactly on a CPU, and the gate check above already matched Table 2 and Section 6.1 to three decimals. The ICSE-NIER 2026 vision paper (candidate 2) is the closest in topic but has no artifact or numbers, so it is read as context, not reproduced. Candidate 3 is the backup if a later stage finds a blocking problem with the ProvenanceGuard artifact.
