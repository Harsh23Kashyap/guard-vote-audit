"""Compare every field in dist/data.json back to claims.json and results/ (sealed run, AMENDMENT-2, AMENDMENT-3). Exit 1 on any difference."""
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import project_data as pd  # noqa: E402

DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def diff(a, b, path, out):
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            if k not in a or k not in b:
                out.append(f"{path}/{k}: present on one side only")
            else:
                diff(a[k], b[k], f"{path}/{k}", out)
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            out.append(f"{path}: length {len(a)} vs {len(b)}")
        for i, (x, y) in enumerate(zip(a, b)):
            diff(x, y, f"{path}/{i}", out)
    elif a != b:
        out.append(f"{path}: {a!r} vs {b!r}")


def main():
    shipped = json.load(open(DIST))
    pd.check_validations()
    expected = pd.project(pd.load(pd.EXTENSION), pd.load(pd.REPRODUCTION), pd.load("claims.json")["claims"], pd.load(pd.AMENDMENT), pd.load(pd.AMENDMENT3))
    expected["sources"] = pd.sources(sorted(f for f in os.listdir(os.path.join(pd.PKG, "results")) if f.endswith("-validation.json")))
    expected["data_sha256"] = hashlib.sha256(json.dumps({k: v for k, v in expected.items()}, sort_keys=True).encode()).hexdigest()
    problems = []
    diff(shipped, expected, "", problems)
    for p in problems[:40]:
        print("FAIL", p)
    n = sum(1 for _ in json.dumps(shipped))
    print(f"projection check {'FAIL' if problems else 'PASS'}: {len(problems)} differences, {len(expected['cells'])} cells, {n} bytes compared")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
