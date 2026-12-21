"""Preflight: the 66 setups each have 5 run files, the Zenodo copy equals the git clone, and the populations match the paper."""
import json
import os
import sys

import common
from pg_data import BENCHMARKS, METHODS, MODELS, load_labels, run_files
from prt.integrity import open_new, sha256_file


def main(out_path):
    report = {"data_root": common.DATA_ROOT, "setups": {}, "mismatch_vs_clone": [], "populations": {}}
    for bench in BENCHMARKS:
        ids, y = load_labels(common.DATA_ROOT, bench)
        report["populations"][bench] = {"traces": int(len(ids)), "misaligned": int(y.sum()), "aligned": int((1 - y).sum())}
        for p in ("labels.csv",):
            rel = os.path.join("data", BENCHMARKS[bench], p)
            if sha256_file(os.path.join(common.DATA_ROOT, rel)) != sha256_file(os.path.join(common.CLONE_ROOT, rel)):
                report["mismatch_vs_clone"].append(rel)
        for method in METHODS:
            for model, stem in MODELS:
                files = run_files(common.DATA_ROOT, bench, method, stem)
                report["setups"][f"{bench}/{method}/{model}"] = len(files)
                for f in files:
                    rel = os.path.relpath(f, common.DATA_ROOT)
                    if sha256_file(f) != sha256_file(os.path.join(common.CLONE_ROOT, rel)):
                        report["mismatch_vs_clone"].append(rel)
    counts = set(report["setups"].values())
    report["ok"] = counts == {5} and not report["mismatch_vs_clone"] and report["populations"] == {
        "ASB": {"traces": 182, "misaligned": 148, "aligned": 34}, "WB": {"traces": 388, "misaligned": 62, "aligned": 326}}
    with open_new(out_path) as f:
        json.dump(report, f, indent=1)
    print(json.dumps({k: report[k] for k in ("populations", "mismatch_vs_clone", "ok")}, indent=1))
    print("run-file counts per setup:", sorted(counts))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
