# src

The two modules the runners and tests import.

- pg_data.py loads the released ProvenanceGuard labels and per-trace predictions and scores them as the paper does (ER, Eq. 7; IR, Eq. 8; the paired sign-flip permutation test and Holm correction).
- latent.py fits the two-class Dawid-Skene model to the 33 setups' votes and returns each setup's estimated ER, the leave-one-out majority-vote control and the per-trace posteriors.

Both are covered by the locally hash-sealed protocol (results/freeze.json); do not edit them, or the runner refuses to start.
