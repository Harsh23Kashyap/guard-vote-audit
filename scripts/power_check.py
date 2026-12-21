"""Discriminating-power check on the development slice only (about a quarter of the traces, by a fixed hash).

1. Does the slice show the paper's ordering of mean ER (PvGd < PvPt < Base, per benchmark), labelled and label-free?
2. How wide would the endpoint interval be at the cohort size? Bootstrap on the slice, scaled by sqrt(n_dev / n_cohort).
Writes one new JSON file; refuses to overwrite.
"""
import json
import sys

import numpy as np

import common
from latent import bootstrap_endpoint, endpoint, setups_all, subset
from pg_data import BENCHMARKS, METHODS, load_all, split_of
from prt.integrity import open_new


def main(out_path, B=400, seed=11):
    setups = setups_all()
    dev, sizes = {}, {}
    for bench in BENCHMARKS:
        ids, y, preds, _ = load_all(common.DATA_ROOT, bench)
        mask = np.array([split_of(bench, c) == "dev" for c in ids])
        dev[bench] = subset(preds, y, mask)
        sizes[bench] = {"dev": int(mask.sum()), "cohort": int((~mask).sum()),
                        "dev_misaligned": int(y[mask].sum()), "dev_aligned": int((1 - y[mask]).sum())}
    mae_ds, mae_mv, cells = endpoint(dev, setups)
    ordering = {}
    for bench in BENCHMARKS:
        row = {}
        for est in ("er_true", "er_ds", "er_mv"):
            row[est] = {m: float(np.mean([c[est] for k, c in cells.items() if k[0] == bench and k[1] == m])) for m in METHODS}
            row[est + "_ordered"] = row[est]["PvGd"] < row[est]["PvPt"] < row[est]["Base"]
        ordering[bench] = row
    bd, bm = bootstrap_endpoint(dev, setups, B, seed)
    diff = bd - bm
    lo, hi = np.percentile(diff, [2.5, 97.5])
    n_dev = sum(s["dev"] for s in sizes.values())
    n_coh = sum(s["cohort"] for s in sizes.values())
    scale = np.sqrt(n_dev / n_coh)
    out = {
        "sizes": sizes, "B": B, "seed": seed,
        "dev_mae_ds": mae_ds, "dev_mae_mv": mae_mv, "dev_diff": mae_ds - mae_mv,
        "dev_diff_ci95": [float(lo), float(hi)], "dev_ci_halfwidth": float((hi - lo) / 2),
        "projected_cohort_ci_halfwidth": float((hi - lo) / 2 * scale),
        "ordering": ordering,
        "per_bench_mae": {b: {"ds": float(np.mean([c["err_ds"] for k, c in cells.items() if k[0] == b])),
                              "mv": float(np.mean([c["err_mv"] for k, c in cells.items() if k[0] == b]))} for b in BENCHMARKS},
    }
    with open_new(out_path) as f:
        json.dump(out, f, indent=1)
    print(json.dumps({k: v for k, v in out.items() if k != "ordering"}, indent=1))
    for b, row in ordering.items():
        print(b, {k: (round(v, 3) if isinstance(v, float) else v) for est in ("er_true", "er_ds", "er_mv") for k, v in
                  [(est, {m: round(x, 3) for m, x in row[est].items()}), (est + "_ordered", row[est + "_ordered"])]})
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
