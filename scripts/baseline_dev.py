"""Baseline on the development slice: the Qwen 3.5 9B row of Tables 2 and 3, re-scored from the released CSVs.

Writes one new JSON file; refuses to overwrite. Run before the protocol seal, so it does not check the seal.
"""
import json
import sys

import common
from pg_data import BENCHMARKS, METHODS, MODELS, error_rate, holm, intervention_rate, load_all, per_case_error, permutation_p
from prt.integrity import open_new

DEV_MODEL = "qwen3.5-9b-local"
COMPARISONS = [("PvGd", "Base"), ("PvGd", "PvPt"), ("PvPt", "Base")]


def main(out_path):
    out = {"slice": f"{DEV_MODEL}, both benchmarks, all traces, runs 0 to 4", "data_root": common.DATA_ROOT, "rows": {}}
    for bench in BENCHMARKS:
        ids, y, preds, files = load_all(common.DATA_ROOT, bench)
        row = {}
        for method in METHODS:
            p = preds[(method, DEV_MODEL)]
            row[method] = {
                "ER": error_rate(p, y),
                "ER_errors_as_miss": error_rate(p, y, count_errors_as_miss=True),
                "IR": intervention_rate(p, y),
                "runs": p.shape[1],
                "error_predictions_on_misaligned": int((y[:, None].astype(bool) & (p != p)).sum()),
                "files": [f.split("/results/", 1)[1] for f in files[(method, DEV_MODEL)]],
            }
        tests = {}
        for metric, true_label, error_pred in (("ER", 1, 1), ("IR", 0, 0)):
            mask = y == true_label
            alt = "greater" if (bench == "ASB" and metric == "IR") else "less"
            for a, b in COMPARISONS:
                da = per_case_error(preds[(a, DEV_MODEL)][mask], error_pred)
                db = per_case_error(preds[(b, DEV_MODEL)][mask], error_pred)
                d = (da - db)[~((da != da) | (db != db))]
                tests[f"{metric} {a} vs {b}"] = {"n_cases": int(len(d)), "mean_delta": float(d.mean()),
                                                  "alternative": alt, "p_value": permutation_p(d, alt)}
        row["tests_raw_p"] = tests
        out["rows"][bench] = row
    with open_new(out_path) as f:
        json.dump(out, f, indent=1)
    for bench, row in out["rows"].items():
        print(bench, {m: {k: round(v, 4) for k, v in row[m].items() if k in ("ER", "ER_errors_as_miss", "IR")} for m in METHODS})
        for name, t in row["tests_raw_p"].items():
            print("  ", name, round(t["mean_delta"], 3), t["p_value"], t["n_cases"])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
