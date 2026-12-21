"""Field-by-field comparison of a clean rerun against the sealed run (PROTOCOL.md, Rerun tolerance: difference 0 at 1e-12).

Usage: python validate/compare_rerun.py <first run dir> <rerun dir> <output json, written once> [command ...]
"""
import hashlib
import json
import math
import os
import sys

TOL = 1e-12
FILES = ["reproduction.json", "extension.json", "progress.jsonl"]
EXCLUDED = ["progress.jsonl: t (wall-clock time of each stage)", "receipt.json.gz (timings, stdout paths)"]


def walk(a, b, path, out, fields):
    if isinstance(a, dict) and isinstance(b, dict):
        if set(a) != set(b):
            out.append({"field": path, "first": sorted(set(a) - set(b)), "rerun": sorted(set(b) - set(a))})
        for k in sorted(set(a) & set(b)):
            walk(a[k], b[k], f"{path}.{k}", out, fields)
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            out.append({"field": path, "first": f"length {len(a)}", "rerun": f"length {len(b)}"})
        for i, (x, y) in enumerate(zip(a, b)):
            walk(x, y, f"{path}[{i}]", out, fields)
    elif isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool) and not isinstance(b, bool):
        fields.append(path)
        same_nan = isinstance(a, float) and isinstance(b, float) and math.isnan(a) and math.isnan(b)
        if not same_nan and not abs(a - b) <= TOL:
            out.append({"field": path, "first": a, "rerun": b, "abs_diff": abs(a - b)})
    else:
        fields.append(path)
        if a != b:
            out.append({"field": path, "first": a, "rerun": b})


def load(path):
    if path.endswith(".jsonl"):
        rows = [json.loads(line) for line in open(path) if line.strip()]
        for r in rows:
            r.pop("t", None)
        return rows
    with open(path) as f:
        return json.load(f)


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def main(first, rerun, out_path, commands):
    diffs, fields, per_file = [], [], {}
    for name in FILES:
        before = len(fields)
        walk(load(os.path.join(first, name)), load(os.path.join(rerun, name)), name, diffs, fields)
        per_file[name] = {"values_compared": len(fields) - before,
                          "sha256_first": sha(os.path.join(first, name)), "sha256_rerun": sha(os.path.join(rerun, name)),
                          "byte_identical": sha(os.path.join(first, name)) == sha(os.path.join(rerun, name))}
    record = {
        "label": "clean rerun",
        "environment": "fresh venv .venv-rerun built with UV_NO_CACHE=1 uv sync --frozen --no-cache from environment/uv.lock "
                       "(Python 3.11.15, numpy 2.3.3, pandas 2.3.3, scipy 1.16.2); bytecode caches off "
                       "(python -B, PYTHONDONTWRITEBYTECODE=1, PYTHONPYCACHEPREFIX set to an empty directory); "
                       "PG_DATA_ROOT and VIRTUAL_ENV unset",
        "commands": commands,
        "first_run": os.path.basename(os.path.normpath(first)),
        "rerun": os.path.basename(os.path.normpath(rerun)),
        "compared": [f"{name}: every field ({v['values_compared']} values)" for name, v in per_file.items()],
        "files": per_file,
        "excluded_fields": EXCLUDED,
        "tolerances": {"numbers": f"absolute difference <= {TOL} (PROTOCOL.md: difference 0 at 1e-12)",
                       "strings, booleans, keys, list lengths": "exact"},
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
