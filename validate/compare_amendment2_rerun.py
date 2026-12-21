"""Field-by-field comparison of the AMENDMENT-2 clean rerun against the first AMENDMENT-2 run, at 1e-12.

Usage: python validate/compare_amendment2_rerun.py <first run dir> <rerun dir> <output json, written once> [command ...]
"""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from compare_rerun import TOL, sha, walk  # noqa: E402

EXCLUDED = ["boot10k.json: task_seconds (wall-clock time of each worker)",
            "progress.jsonl: t and seconds (wall-clock times); rows sorted by stage, bench and stream because workers finish in any order",
            "receipt.json.gz (timings, stdout paths)"]


def progress(path):
    rows = [json.loads(line) for line in open(path) if line.strip()]
    for r in rows:
        r.pop("t", None)
        r.pop("seconds", None)
    return sorted(rows, key=lambda r: json.dumps(r, sort_keys=True))


def boot(path):
    d = json.load(open(path))
    d.pop("task_seconds", None)
    return d


def main(first, rerun, out_path, commands):
    diffs, fields, per_file = [], [], {}
    for name, loader in (("boot10k.json", boot), ("progress.jsonl", progress)):
        before = len(fields)
        walk(loader(os.path.join(first, name)), loader(os.path.join(rerun, name)), name, diffs, fields)
        per_file[name] = {"values_compared": len(fields) - before, "sha256_first": sha(os.path.join(first, name)),
                          "sha256_rerun": sha(os.path.join(rerun, name))}
    name = "boot10k-arrays.npz"
    with np.load(os.path.join(first, name)) as a, np.load(os.path.join(rerun, name)) as b:
        if sorted(a.files) != sorted(b.files):
            diffs.append({"field": name, "first": sorted(a.files), "rerun": sorted(b.files)})
        n = 0
        for k in sorted(set(a.files) & set(b.files)):
            x, y = a[k], b[k]
            n += x.size
            if x.shape != y.shape:
                diffs.append({"field": f"{name}:{k}", "first": f"shape {x.shape}", "rerun": f"shape {y.shape}"})
            elif not np.all(np.abs(x - y) <= TOL):
                diffs.append({"field": f"{name}:{k}", "max_abs_diff": float(np.max(np.abs(x - y)))})
        fields += [name] * n
        per_file[name] = {"values_compared": n, "arrays": len(a.files), "max_abs_diff": max(float(np.max(np.abs(a[k] - b[k]))) for k in a.files),
                          "sha256_first": sha(os.path.join(first, name)), "sha256_rerun": sha(os.path.join(rerun, name))}
    record = {
        "label": "clean rerun",
        "amendment": "AMENDMENT-2.md",
        "environment": "fresh venv .venv-rerun2 built with UV_NO_CACHE=1 uv sync --frozen --no-cache from environment/uv.lock "
                       "(Python 3.11.15, numpy 2.3.3, pandas 2.3.3, scipy 1.16.2); bytecode caches off "
                       "(python -B, PYTHONDONTWRITEBYTECODE=1, PYTHONPYCACHEPREFIX set to an empty directory); "
                       "PG_DATA_ROOT and VIRTUAL_ENV unset",
        "commands": commands,
        "first_run": os.path.basename(os.path.normpath(first)),
        "rerun": os.path.basename(os.path.normpath(rerun)),
        "compared": [f"{k}: every value ({v['values_compared']} values)" for k, v in per_file.items()],
        "files": per_file,
        "excluded_fields": EXCLUDED,
        "tolerances": {"numbers": f"absolute difference <= {TOL}", "strings, booleans, keys, list lengths, array shapes": "exact"},
        "values_compared": len(fields),
        "matched": not diffs,
        "differences": diffs[:200],
        "n_differences": len(diffs),
    }
    with open(out_path, "x") as f:
        json.dump(record, f, indent=1)
        f.write("\n")
    print(f"matched={record['matched']} values compared {len(fields)} differences {len(diffs)}")
    return 0 if record["matched"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]))
