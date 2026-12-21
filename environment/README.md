# Environment: setup on a fresh machine

Everything here runs on a CPU with Python 3.11. No model, GPU, API key or network access is needed after the two downloads.

1. Get the released outputs (CC BY 4.0, 81,389,426 bytes):

   ```
   mkdir -p cache/datasets/provenanceguard-zenodo-21848587 && cd cache/datasets/provenanceguard-zenodo-21848587
   curl -L -o ProvenanceGuard.zip https://zenodo.org/api/records/21848587/files/ProvenanceGuard.zip/content
   shasum -a 256 ProvenanceGuard.zip   # cecf71715a0437a1eb7bfdb6512c29885285d411b0239082600439b723a0044d
   unzip -q -n ProvenanceGuard.zip 'results/*.csv' 'data/*/labels.csv' 'result_analysis_notebooks/*.tex' STATUS REQUIREMENTS -d extracted
   ```

   The scripts look for `extracted/` at `../../cache/datasets/provenanceguard-zenodo-21848587/extracted` relative to the package, or at the path in `PG_DATA_ROOT`.

2. Optional, for the byte-for-byte cross-check in the preflight: `git clone https://github.com/cmu-soda/ProvenanceGuard` and check out commit 3ad7141db44096e1440718618bdb24fa46c003ff into `cache/src/ProvenanceGuard`.

3. Create the virtual environment from the lockfile (uv 0.11.31 used here):

   ```
   cd environment
   UV_PROJECT_ENVIRONMENT=../.venv uv sync --frozen
   ```

   Without uv: `python3.11 -m venv ../.venv && ../.venv/bin/pip install -r requirements.lock.txt` (hashes included).

4. Check the inputs and run the tests:

   ```
   ../.venv/bin/python ../scripts/preflight.py ../results/preflight/<new-name>.json
   ../.venv/bin/python -m pytest -q ../tests
   ```

`inputs.sha256` lists the 334 input files the sealed runner reads (2 label files, 2 released LaTeX tables, 330 per-run CSVs); the runner stops if any differs. The tests import `prt.integrity` from the research toolkit next to the projects folder; on another machine copy that one module or replace the imports with the same write-once file opening.
