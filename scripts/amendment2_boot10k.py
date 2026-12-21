"""AMENDMENT-2 runner: the sealed trace bootstrap at 10,000 resamples for 5 resampling streams.

Usage: python scripts/amendment2_boot10k.py <run_name>   (writes results/<run_name>/; refuses if it exists or the seal is broken)
The draw order matches scripts/run_sealed.py, so streams 1 to 3 begin with the sealed run's 2,000 resamples.
"""
import json
import os
import sys
import time
from multiprocessing import get_context

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402
from latent import bootstrap_endpoint, endpoint, setups_all, subset  # noqa: E402
from pg_data import BENCHMARKS, load_all, split_of  # noqa: E402
from prt.integrity import append_progress, check_seal, open_new  # noqa: E402
from run_sealed import USE_MARGIN, input_problems  # noqa: E402

B = 10_000
STREAMS = (1, 2, 3, 4, 5)
SEALED_B = 2_000
SEALED_RUN = "sealed-run-1"


def ci(a):
    return [float(x) for x in np.percentile(a, [2.5, 97.5])]


def verdict(asb, wb):
    asb_ok, wb_ok = asb[1] < USE_MARGIN, wb[1] < USE_MARGIN
    asb_bad, wb_bad = asb[0] > USE_MARGIN, wb[0] > USE_MARGIN
    if asb_ok and wb_bad:
        return "H supported: audit within margin on Agent-SafetyBench, outside it on WorkBench"
    if asb_ok and wb_ok:
        return "audit within margin on both benchmarks"
    if asb_bad and wb_bad:
        return "audit outside margin on both benchmarks"
    if asb_bad and wb_ok:
        return "H reversed: audit within margin on WorkBench only"
    return "inconclusive"


def cohort_data():
    cohort = {}
    for bench in BENCHMARKS:
        ids, y, preds, _ = load_all(common.DATA_ROOT, bench)
        mask = np.array([split_of(bench, c) == "cohort" for c in ids])
        cohort[bench] = subset(preds, y, mask)
    return cohort


def task(args):
    bench, stream, sample = args
    t0 = time.time()
    ds, mv = bootstrap_endpoint({bench: sample}, setups_all(), B, stream)
    return bench, stream, ds, mv, round(time.time() - t0, 1)


def main(run_name):
    problems = check_seal(common.PKG)
    if problems:
        print("seal check failed:", problems)
        return 2
    out_dir = os.path.join(common.PKG, "results", run_name)
    os.makedirs(out_dir, exist_ok=False)
    progress = os.path.join(out_dir, "progress.jsonl")
    log = lambda rec: append_progress(progress, {"t": time.strftime("%H:%M:%S"), **rec})
    bad = input_problems()
    log({"stage": "start", "B": B, "streams": list(STREAMS), "input_mismatches": bad})
    if bad:
        print("input files differ from environment/inputs.sha256:", bad[:10])
        return 3
    cohort = cohort_data()
    setups = setups_all()
    point = {b: endpoint({b: cohort[b]}, setups)[:2] for b in cohort}
    log({"stage": "point_estimate", **{b: {"mae_ds": v[0], "mae_mv": v[1]} for b, v in point.items()}})
    jobs = [(b, s, cohort[b]) for s in STREAMS for b in cohort]
    arrays, seconds = {}, {}
    with get_context("spawn").Pool(len(jobs)) as pool:
        for bench, stream, ds, mv, sec in pool.imap_unordered(task, jobs):
            arrays[(bench, stream)] = (ds, mv)
            seconds[f"{bench}/{stream}"] = sec
            log({"stage": "bootstrap", "bench": bench, "stream": stream, "seconds": sec})
    sealed = json.load(open(os.path.join(common.PKG, "results", SEALED_RUN, "extension.json")))
    streams, first2000 = {}, {}
    for s in STREAMS:
        rec = {}
        for b in cohort:
            ds, mv = arrays[(b, s)]
            rec[b] = {"mae_ds_ci95": ci(ds), "mae_mv_ci95": ci(mv), "diff_ci95": ci(ds - mv),
                      "mae_ds_resample_mean": float(ds.mean()), "share_resamples_ds_above_margin": float((ds > USE_MARGIN).mean())}
        pooled_ds = np.mean([arrays[(b, s)][0] for b in cohort], axis=0)
        pooled_mv = np.mean([arrays[(b, s)][1] for b in cohort], axis=0)
        rec["pooled"] = {"mae_ds_ci95": ci(pooled_ds), "mae_mv_ci95": ci(pooled_mv), "diff_ci95": ci(pooled_ds - pooled_mv)}
        rec["verdict"] = verdict(rec["ASB"]["mae_ds_ci95"], rec["WB"]["mae_ds_ci95"])
        streams[str(s)] = rec
        if str(s) in sealed["bootstrap"]:
            sb = sealed["bootstrap"][str(s)]
            got = {b: {"mae_ds_ci95": ci(arrays[(b, s)][0][:SEALED_B]), "mae_mv_ci95": ci(arrays[(b, s)][1][:SEALED_B])} for b in cohort}
            first2000[str(s)] = {"sealed": {b: {k: sb[b][k] for k in ("mae_ds_ci95", "mae_mv_ci95")} for b in cohort},
                                 "first_2000_of_this_run": got,
                                 "identical": all(got[b][k] == sb[b][k] for b in cohort for k in got[b])}
    primary = streams[str(STREAMS[0])]
    out = {
        "amendment": "AMENDMENT-2.md",
        "label": "actual local execution",
        "B": B, "streams": list(STREAMS), "primary_stream": STREAMS[0],
        "draw_order": "per (stream s, benchmark): numpy.random.default_rng(s); each resample draws rng.integers(0, n, n) trace indices",
        "sizes": {b: int(len(cohort[b][1])) for b in cohort},
        "point_estimate": {b: {"mae_ds": point[b][0], "mae_mv": point[b][1]} for b in cohort},
        "usefulness_margin": USE_MARGIN,
        "by_stream": streams,
        "primary": {"ASB_mae_ds_ci95": primary["ASB"]["mae_ds_ci95"], "WB_mae_ds_ci95": primary["WB"]["mae_ds_ci95"],
                    "pooled_diff_ci95": primary["pooled"]["diff_ci95"], "verdict": primary["verdict"]},
        "sealed_verdict": sealed["verdict"],
        "verdict_unchanged": primary["verdict"] == sealed["verdict"],
        "streams_agreeing_with_primary_verdict": sum(streams[k]["verdict"] == primary["verdict"] for k in streams),
        "spread_across_streams": {b: {"lower_min": min(streams[k][b]["mae_ds_ci95"][0] for k in streams),
                                      "lower_max": max(streams[k][b]["mae_ds_ci95"][0] for k in streams),
                                      "upper_min": min(streams[k][b]["mae_ds_ci95"][1] for k in streams),
                                      "upper_max": max(streams[k][b]["mae_ds_ci95"][1] for k in streams)} for b in cohort},
        "sealed_prefix_check": first2000,
        "task_seconds": seconds,
    }
    npz = {f"{b}_{s}_{k}": arrays[(b, s)][i] for (b, s) in arrays for i, k in enumerate(("ds", "mv"))}
    with open_new(os.path.join(out_dir, "boot10k-arrays.npz"), "xb") as f:
        np.savez_compressed(f, **npz)
    with open_new(os.path.join(out_dir, "boot10k.json")) as f:
        json.dump(out, f, indent=1)
    log({"stage": "done", "verdict": primary["verdict"], "verdict_unchanged": out["verdict_unchanged"]})
    print(json.dumps({k: out[k] for k in ("primary", "verdict_unchanged", "streams_agreeing_with_primary_verdict",
                                          "spread_across_streams", "point_estimate")}, indent=1))
    print("sealed prefix identical:", {k: v["identical"] for k, v in first2000.items()})
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
