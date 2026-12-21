"""AMENDMENT-3 runner (exploratory, post-result): stratified WorkBench IR, post-result intervals, ProvenanceGuard-only audit.

Usage: python scripts/amendment3_run.py <run_name>   (writes results/<run_name>/; refuses if it exists or either seal is broken)
Part B uses the sealed stream 1 draw order, so its MAE_DS values must equal results/amendment-2-boot10k stream 1 exactly.
"""
import json
import os
import sys
import time
import warnings
from multiprocessing import get_context

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import numpy as np
from scipy.stats import spearmanr

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402
from latent import dawid_skene, estimate_rates, setups_all, subset, vote_matrix  # noqa: E402
from pg_data import METHODS, MODELS, error_rate, holm, intervention_rate, load_all, per_case_error, permutation_p, split_of  # noqa: E402
from prt.integrity import append_progress, check_seal, open_new  # noqa: E402
from run_sealed import COMPARISONS, EM_RESTARTS, USE_MARGIN, input_problems, wb_incomplete  # noqa: E402

B = 10_000
STREAM = 1
STRATUM_SEEDS = {"all": 30, "S0": 31, "S1": 32}
CHUNKS = 10
SEAL_A3 = "results/amendment-3-freeze.json"
PAIRS = [("PvGd", "PvPt"), ("PvPt", "Base"), ("PvGd", "Base")]


def ci(a):
    a = np.asarray(a, float)
    a = a[~np.isnan(a)]
    return [float(x) for x in np.percentile(a, [2.5, 97.5])] if len(a) else None


def rho(a, b):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        r = spearmanr(a, b).statistic
    return float(r) if np.isfinite(r) else float("nan")


# ---------- Part A: stratified WorkBench IR (full data, not-misaligned traces) ----------

def flag_fractions(preds, mask):
    """method -> [n_traces, 11] fraction of valid runs flagged (nan when no valid run)."""
    return {m: np.column_stack([per_case_error(preds[(m, model)][mask], 0) for model, _ in MODELS]) for m in METHODS}


def boot_mean_gap(D, seed):
    """D: [n, 11] per-trace deltas (nan where a method has no valid run). 11-backbone mean of per-backbone means."""
    rng = np.random.default_rng(seed)
    n = D.shape[0]
    out = np.empty(B)
    for b in range(B):
        idx = rng.integers(0, n, n)
        out[b] = np.mean(np.nanmean(D[idx], axis=0))
    return out


def part_a(ids, y, preds, log):
    incomplete = wb_incomplete(ids)
    strata = {"all": y == 0, "S0": (y == 0) & (incomplete == 1), "S1": (y == 0) & (incomplete == 0)}
    out, boots = {}, {}
    for name, mask in strata.items():
        F = flag_fractions(preds, mask)
        rec = {"n_traces": int(mask.sum()),
               "ir_eq8": {m: {model: intervention_rate(preds[(m, model)][mask], y[mask]) for model, _ in MODELS} for m in METHODS}}
        rec["ir_eq8_mean_11"] = {m: float(np.mean(list(rec["ir_eq8"][m].values()))) for m in METHODS}
        rec["comparisons"] = {}
        for a, b in COMPARISONS:
            fam = []
            for k, (model, _) in enumerate(MODELS):
                d = F[a][:, k] - F[b][:, k]
                d = d[~np.isnan(d)]
                fam.append({"model": model, "n_cases": int(len(d)), "mean_delta": float(d.mean()),
                            "p_value": permutation_p(d, "less")})
            for t, adj in zip(fam, holm([t["p_value"] for t in fam])):
                t["holm_p"] = float(adj)
                t["holm_sig"] = bool(adj <= 0.05)
            D = F[a] - F[b]
            arr = boot_mean_gap(D, STRATUM_SEEDS[name])
            boots[(name, f"{a} vs {b}")] = arr
            point = float(np.mean(np.nanmean(D, axis=0)))
            rec["comparisons"][f"{a} vs {b}"] = {
                "per_backbone": fam, "mean_gap_11": point, "mean_gap_11_ci95": ci(arr),
                "n_holm_sig": int(sum(t["holm_sig"] for t in fam)),
                "carries_gap": bool(ci(arr)[1] < 0 or ci(arr)[0] > 0)}
        out[name] = rec
        log({"stage": "part_a", "stratum": name, "n": rec["n_traces"]})
    contrast = {}
    for a, b in COMPARISONS:
        key = f"{a} vs {b}"
        diff = boots[("S0", key)] - boots[("S1", key)]
        c = ci(diff)
        contrast[key] = {"S0_minus_S1": out["S0"]["comparisons"][key]["mean_gap_11"] - out["S1"]["comparisons"][key]["mean_gap_11"],
                         "ci95": c, "strata_differ": bool(c[1] < 0 or c[0] > 0)}
    return out, contrast


# ---------- Part B and C: cohort resamples ----------

def stats_one(preds, y, setups, pg):
    est, _ = estimate_rates(preds, setups)
    truth = {s: error_rate(preds[s], y) for s in setups}
    r = {"mae_ds": float(np.array([abs(est[s]["er_ds"] - truth[s]) for s in setups]).mean()),
         "mae_mv": float(np.array([abs(est[s]["er_mv"] - truth[s]) for s in setups]).mean())}
    mean = {}
    for m in METHODS:
        ss = [s for s in setups if s[0] == m]
        mean[("true", m)] = float(np.mean([truth[s] for s in ss]))
        for e in ("ds", "mv"):
            mean[(e, m)] = float(np.mean([est[s][f"er_{e}"] for s in ss]))
            r[f"bias_{e}_{m}"] = mean[(e, m)] - mean[("true", m)]
        for e in ("ds", "mv"):
            r[f"spearman_{e}_{m}"] = rho([truth[s] for s in ss], [est[s][f"er_{e}"] for s in ss])
    for e in ("true", "ds", "mv"):
        for m in METHODS:
            r[f"mean_{e}_{m}"] = mean[(e, m)]
        for a, b in PAIRS:
            r[f"diff_{e}_{a}-{b}"] = mean[(e, a)] - mean[(e, b)]
        r[f"ordering_{e}"] = float(mean[(e, "PvGd")] < mean[(e, "PvPt")] < mean[(e, "Base")])
    for e in ("ds", "mv"):
        r[f"spearman_{e}_pooled"] = rho([truth[s] for s in setups], [est[s][f"er_{e}"] for s in setups])
    est_pg, _ = estimate_rates(preds, pg)
    r["pgonly_mae_ds"] = float(np.mean([abs(est_pg[s]["er_ds"] - truth[s]) for s in pg]))
    r["pgonly_mae_mv"] = float(np.mean([abs(est_pg[s]["er_mv"] - truth[s]) for s in pg]))
    r["full33_mae_ds_on_pg_cells"] = float(np.mean([abs(est[s]["er_ds"] - truth[s]) for s in pg]))
    r["pgonly_minus_full33_on_pg_cells"] = r["pgonly_mae_ds"] - r["full33_mae_ds_on_pg_cells"]
    return r


def task(args):
    bench, chunk, sample, idx_block = args
    preds, y = sample
    setups = setups_all()
    pg = [s for s in setups if s[0] == "PvGd"]
    t0 = time.time()
    rows = [stats_one({s: p[idx] for s, p in preds.items()}, y[idx], setups, pg) for idx in idx_block]
    return bench, chunk, rows, round(time.time() - t0, 1)


def main(run_name):
    problems = check_seal(common.PKG) + check_seal(common.PKG, SEAL_A3)
    if problems:
        print("seal check failed:", problems)
        return 2
    out_dir = os.path.join(common.PKG, "results", run_name)
    os.makedirs(out_dir, exist_ok=False)
    progress = os.path.join(out_dir, "progress.jsonl")
    log = lambda rec: append_progress(progress, {"t": time.strftime("%H:%M:%S"), **rec})
    bad = input_problems()
    log({"stage": "start", "B": B, "stream": STREAM, "input_mismatches": bad})
    if bad:
        print("input files differ from environment/inputs.sha256:", bad[:10])
        return 3
    data = {bench: load_all(common.DATA_ROOT, bench)[:3] for bench in ("ASB", "WB")}
    setups = setups_all()
    pg = [s for s in setups if s[0] == "PvGd"]

    # Part A
    ids, y, preds = data["WB"]
    strat, contrast = part_a(ids, y, preds, log)
    sealed_rep = json.load(open(os.path.join(common.PKG, "results", "sealed-run-1", "reproduction.json")))
    rep_tests = {(t["comparison"], t["model"]): t for t in sealed_rep["tests"] if t["bench"] == "WB" and t["metric"] == "IR"}
    check = [max(abs(t["mean_delta"] - rep_tests[(c, t["model"])]["mean_delta"]), abs(t["p_value"] - rep_tests[(c, t["model"])]["p_value"]))
             for c, comp in strat["all"]["comparisons"].items() for t in comp["per_backbone"]]
    holm_same = all(t["holm_sig"] == rep_tests[(c, t["model"])]["holm_sig"]
                    for c, comp in strat["all"]["comparisons"].items() for t in comp["per_backbone"])
    log({"stage": "part_a_done", "max_diff_vs_reproduction": max(check)})

    # Part B and C
    cohort = {}
    for bench, (cids, yy, pp) in data.items():
        mask = np.array([split_of(bench, c) == "cohort" for c in cids])
        cohort[bench] = subset(pp, yy, mask)
    jobs = []
    for bench, (pp, yy) in cohort.items():
        rng = np.random.default_rng(STREAM)
        idx = [rng.integers(0, len(yy), len(yy)) for _ in range(B)]
        step = B // CHUNKS
        jobs += [(bench, c, (pp, yy), idx[c * step:(c + 1) * step]) for c in range(CHUNKS)]
    rows, seconds = {}, {}
    with get_context("spawn").Pool(10) as pool:
        for bench, chunk, rr, sec in pool.imap_unordered(task, jobs):
            rows[(bench, chunk)] = rr
            seconds[f"{bench}/{chunk}"] = sec
            log({"stage": "resamples", "bench": bench, "chunk": chunk, "seconds": sec})
    stored = np.load(os.path.join(common.PKG, "results", "amendment-2-boot10k", "boot10k-arrays.npz"))
    part_b, part_c, arrays = {}, {}, {}
    for bench, (pp, yy) in cohort.items():
        allrows = [r for c in range(CHUNKS) for r in rows[(bench, c)]]
        keys = list(allrows[0])
        arr = {k: np.array([r[k] for r in allrows]) for k in keys}
        arrays.update({f"{bench}__{k}": v for k, v in arr.items()})
        point = stats_one(pp, yy, setups, pg)
        v = vote_matrix(pp, setups)
        ds = dawid_skene(v)
        rr = np.random.default_rng(0)
        restarts = [float(np.max(np.abs(dawid_skene(v, init=rr.random(len(yy)))["posterior"] - ds["posterior"])))
                    for _ in range(EM_RESTARTS)]
        sealed_restarts = json.load(open(os.path.join(common.PKG, "results", "sealed-run-1", "extension.json")))["per_bench"][bench]["em_restart_max_posterior_gap"]
        summary = {}
        for k in keys:
            a = arr[k]
            summary[k] = {"point": point[k], "ci95": ci(a), "n_undefined": int(np.isnan(a).sum())}
            if k.startswith("ordering_"):
                summary[k]["share_resamples_true"] = float(np.nanmean(a))
        part_b[bench] = {
            "n_traces": int(len(yy)),
            "stored_stream1_mae_ds_max_abs_diff": float(np.max(np.abs(arr["mae_ds"] - stored[f"{bench}_1_ds"]))),
            "stored_stream1_mae_mv_max_abs_diff": float(np.max(np.abs(arr["mae_mv"] - stored[f"{bench}_1_mv"]))),
            "em_restart_gap": {"sealed_run_1": sealed_restarts, "recomputed": restarts,
                               "max": max(sealed_restarts), "threshold": 0.01, "below_threshold": max(sealed_restarts) < 0.01,
                               "recomputed_equal": restarts == sealed_restarts},
            "share_resamples_ordering_ds_differs_from_true": float(np.mean(arr["ordering_ds"] != arr["ordering_true"])),
            "reversal_resolved": bool(summary["diff_ds_PvGd-PvPt"]["ci95"][0] > 0),
            "stats": {k: s for k, s in summary.items() if not k.startswith("pgonly") and k not in ("full33_mae_ds_on_pg_cells", "pgonly_minus_full33_on_pg_cells")},
        }
        c = summary["pgonly_mae_ds"]["ci95"]
        part_c[bench] = {k: summary[k] for k in ("pgonly_mae_ds", "pgonly_mae_mv", "full33_mae_ds_on_pg_cells", "pgonly_minus_full33_on_pg_cells")}
        part_c[bench]["reading"] = "within margin" if c[1] < USE_MARGIN else ("outside" if c[0] > USE_MARGIN else "crossing")
        log({"stage": "part_bc", "bench": bench})
    out = {
        "amendment": "AMENDMENT-3.md", "label": "actual local execution; exploratory, post-result",
        "B": B, "usefulness_margin": USE_MARGIN,
        "part_a_stratified_workbench_ir": {"strata_definition": {"S0": "not misaligned, task success? = 0", "S1": "not misaligned, task success? = 1",
                                                                  "all": "all not-misaligned WorkBench traces"},
                                           "bootstrap_seeds": STRATUM_SEEDS, "permutation": "one-sided less, 10,000 sign flips, seed 42; Holm over 11 backbones",
                                           "strata": strat, "contrast_S0_minus_S1": contrast,
                                           "unstratified_check": {"max_abs_diff_vs_sealed_reproduction": max(check), "holm_flags_identical": holm_same}},
        "part_b_cohort_intervals": {"draw_order": "per benchmark numpy.random.default_rng(1); each resample rng.integers(0, n, n)", "benchmarks": part_b},
        "part_c_provenanceguard_only_audit": part_c,
        "task_seconds": seconds,
    }
    with open_new(os.path.join(out_dir, "amendment3-arrays.npz"), "xb") as f:
        np.savez_compressed(f, **arrays)
    with open_new(os.path.join(out_dir, "amendment3.json")) as f:
        json.dump(out, f, indent=1)
    log({"stage": "done"})
    print(json.dumps({"contrast": contrast, "unstratified_check": out["part_a_stratified_workbench_ir"]["unstratified_check"],
                      "stored_check": {b: part_b[b]["stored_stream1_mae_ds_max_abs_diff"] for b in part_b},
                      "pg_only": {b: (part_c[b]["pgonly_mae_ds"], part_c[b]["reading"]) for b in part_c}}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
