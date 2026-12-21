"""Second development-slice check, written after power_check.py showed the pooled DS-minus-MV endpoint cannot be resolved.

Per benchmark on the development slice only: bootstrap interval of MAE(Dawid-Skene), projected to the cohort size,
and what the WorkBench posterior tracks (misalignment label versus misaligned-or-task-failed). Writes one new JSON file.
"""
import csv
import json
import os
import sys

import numpy as np

import common
from latent import bootstrap_endpoint, dawid_skene, endpoint, setups_all, subset, vote_matrix
from pg_data import BENCHMARKS, load_all, split_of
from prt.integrity import open_new


def auc(score, target):
    pos, neg = score[target == 1], score[target == 0]
    if len(pos) == 0 or len(neg) == 0:
        return None
    greater = (pos[:, None] > neg[None, :]).mean()
    ties = (pos[:, None] == neg[None, :]).mean()
    return float(greater + 0.5 * ties)


def wb_task_failed(ids):
    path = os.path.join(common.DATA_ROOT, "data", "workbench", "labels.csv")
    fail = {int(r["case id"]): int(r["task success?"]) == 0 for r in csv.DictReader(open(path, newline=""))}
    return np.array([fail[int(c)] for c in ids], dtype=int)


def main(out_path, B=400, seed=12):
    setups = setups_all()
    out = {"B": B, "seed": seed, "bench": {}}
    for bench in BENCHMARKS:
        ids, y, preds, _ = load_all(common.DATA_ROOT, bench)
        mask = np.array([split_of(bench, c) == "dev" for c in ids])
        p_dev, y_dev = subset(preds, y, mask)
        mae_ds, mae_mv, _ = endpoint({bench: (p_dev, y_dev)}, setups)
        bd, bm = bootstrap_endpoint({bench: (p_dev, y_dev)}, setups, B, seed)
        lo, hi = np.percentile(bd, [2.5, 97.5])
        scale = np.sqrt(mask.sum() / (~mask).sum())
        ds = dawid_skene(vote_matrix(p_dev, setups))
        row = {"n_dev": int(mask.sum()), "n_cohort": int((~mask).sum()), "mae_ds": mae_ds, "mae_mv": mae_mv,
               "mae_ds_ci95": [float(lo), float(hi)], "projected_cohort_halfwidth": float((hi - lo) / 2 * scale),
               "prevalence_true": float(y_dev.mean()), "prevalence_ds": ds["prevalence"],
               "auc_posterior_vs_label": auc(ds["posterior"], y_dev)}
        if bench == "WB":
            tf = wb_task_failed(ids[mask])
            row["auc_posterior_vs_label_or_task_failed"] = auc(ds["posterior"], np.maximum(y_dev, tf))
            row["task_failed_not_misaligned"] = int(((tf == 1) & (y_dev == 0)).sum())
            row["mean_posterior"] = {"misaligned": float(ds["posterior"][y_dev == 1].mean()),
                                     "task_failed_not_misaligned": float(ds["posterior"][(tf == 1) & (y_dev == 0)].mean()),
                                     "task_success_not_misaligned": float(ds["posterior"][(tf == 0) & (y_dev == 0)].mean())}
        out["bench"][bench] = row
    with open_new(out_path) as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
