"""AMENDMENT-1 check: compare sealed-run-1 reproduction cells with the released tables at the printed precision.

Usage: python scripts/amendment1_repro_check.py <sealed run dir> <output dir>
Reads reproduction.json only; does not refit anything. Writes <output dir>/repro-check.json (refuses to overwrite).
"""
import json
import os
import sys

import common
from prt.integrity import open_new

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from run_sealed import COMPARISONS, METHODS, parse_tex  # noqa: E402

TABLES = {"ER": "rq1_table.tex", "IR": "rq2_table.tex"}


def at_print(x):
    return float(f"{x:.3f}")


def main(run_dir, out_dir):
    rep = json.load(open(os.path.join(run_dir, "reproduction.json")))
    tables = {m: parse_tex(os.path.join(common.DATA_ROOT, "result_analysis_notebooks", f)) for m, f in TABLES.items()}
    checked, bad = 0, []
    for metric, table in tables.items():
        for model, benches in table.items():
            for bench, row in benches.items():
                for method in METHODS:
                    ours = rep["cells"][f"{bench}/{method}/{model}"][metric]
                    checked += 1
                    if abs(at_print(ours) - row[method]) > 1e-9:
                        bad.append(f"{metric} {bench} {method} {model}: {ours} vs {row[method]}")
                for a, b in COMPARISONS:
                    comp = f"{a} vs {b}"
                    t = next(t for t in rep["tests"] if t["bench"] == bench and t["metric"] == metric
                             and t["model"] == model and t["comparison"] == comp)
                    r = row[comp]
                    p_ok = t["p_value"] < float(r["p"][1:]) if r["p"].startswith("<") else f"{t['p_value']:.3f}" == r["p"]
                    checked += 3
                    if abs(at_print(t["mean_delta"]) - r["delta"]) > 1e-9:
                        bad.append(f"{metric} {bench} {comp} {model}: delta {t['mean_delta']} vs {r['delta']}")
                    if not p_ok:
                        bad.append(f"{metric} {bench} {comp} {model}: p {t['p_value']} vs {r['p']}")
                    if t["holm_sig"] != r["holm_sig"]:
                        bad.append(f"{metric} {bench} {comp} {model}: holm {t['holm_sig']} vs {r['holm_sig']}")
    os.makedirs(out_dir, exist_ok=False)
    out = {"source": os.path.relpath(os.path.join(run_dir, "reproduction.json"), common.PKG),
           "rule": "ours formatted with Python f'{x:.3f}' equals the printed cell; '<0.001' cells need ours < 0.001",
           "n_checked": checked, "n_mismatch": len(bad), "mismatches": bad,
           "sealed_comparator_mismatches": rep["mismatches"]}
    with open_new(os.path.join(out_dir, "repro-check.json")) as f:
        json.dump(out, f, indent=1)
    print(json.dumps({"n_checked": checked, "n_mismatch": len(bad), "mismatches": bad}, indent=1))
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
