# tests

`PYTHONPATH=../../toolkit .venv/bin/python -B -m pytest -q -p no:cacheprovider tests` from the package folder. 15 tests: the scoring rules and Holm correction against hand computation, Dawid-Skene on simulated raters, and the runner's seal, overwrite and synthetic end-to-end checks. 2 tests skip when the released data is not unpacked.
