"""Second implementation check of the AMENDMENT-2 run (10,000 trace resamples, 5 resampling streams).

Uses the validator's own loader, vote rule and Dawid-Skene fit (validate/validate_extension.py); it does not import
any module in src/ or scripts/. Usage:

    python validate/validate_amendment2.py <run dir, e.g. results/amendment-2-boot10k> <output json, written once>
"""
import copy
import json
import os
import sys
import time
from multiprocessing import get_context

os.environ.setdefault("OMP_NUM_THREADS", "1")

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from validate_extension import PKG, Report, audit, is_dev, load_raw, prediction_tensor, sha256, verdict  # noqa: E402

B = 10_000
STREAMS = (1, 2, 3, 4, 5)
SEALED_B = 2_000
EXACT = 1e-9
SPOT = (0, 1, 1999, 2000, 4999, 9999)
N_RANDOM_SPOT = 4
INDEP_SEED = 20261214
INDEP_CHUNKS = 5
INDEP_TOL = 0.005
EXPECTED_SIZES = {"ASB": 128, "WB": 311}


def cohort(raw):
    out = {}
    for b in ("ASB", "WB"):
        _, cases, P, mis = prediction_tensor(raw, b)
        idx = np.array([i for i, c in enumerate(cases) if not is_dev(b, c)])
        out[b] = (P, mis, idx)
    return out


def pct(a):
    return [float(x) for x in np.percentile(a, [2.5, 97.5])]


def draws(n, stream, upto):
    rng = np.random.default_rng(stream)
    return [rng.integers(0, n, n) for _ in range(upto + 1)]


def indep_chunk(args):
    P, mis, idx, seed, n = args
    rng = np.random.default_rng(seed)
    return [audit(P, mis, rng.choice(idx, size=len(idx), replace=True))["mae_ds"] for _ in range(n)]


def validate(data, out, arrays, sealed, run_indep=False):
    rep = Report()
    rep.add("B recorded as 10,000", out.get("B") == B, out.get("B"))
    rep.add("streams recorded as 1 to 5", out.get("streams") == list(STREAMS), out.get("streams"))
    own = {}
    for b, (P, mis, idx) in data.items():
        rep.add(f"{b} cohort size", len(idx) == EXPECTED_SIZES[b] and out["sizes"][b] == len(idx), f"{len(idx)} vs {out['sizes'][b]}")
        a = audit(P, mis, idx)
        own[b] = a
        for k in ("mae_ds", "mae_mv"):
            rep.close(f"{b} point {k} equals own fit", [out["point_estimate"][b][k]], [a[k]], EXACT)
        rep.close(f"{b} point mae_ds equals sealed per_bench", [out["point_estimate"][b]["mae_ds"]], [sealed["per_bench"][b]["mae_ds"]], EXACT)
    rng = np.random.default_rng(7)
    for s in STREAMS:
        rec = out["by_stream"][str(s)]
        for b, (P, mis, idx) in data.items():
            ds, mv = arrays.get(f"{b}_{s}_ds"), arrays.get(f"{b}_{s}_mv")
            ok_len = ds is not None and mv is not None and len(ds) == B and len(mv) == B
            rep.add(f"{b} stream {s}: two arrays of 10,000 resamples", ok_len, None if ds is None else len(ds))
            if not ok_len:
                continue
            for k, arr in (("mae_ds_ci95", ds), ("mae_mv_ci95", mv), ("diff_ci95", ds - mv)):
                got, want = rec[b][k], pct(arr)
                rep.add(f"{b} stream {s}: {k} recomputed from the arrays", all(abs(x - y) <= 1e-12 for x, y in zip(got, want)), f"{got} vs {want}")
            n = len(idx)
            positions = sorted(set(SPOT) | set(int(x) for x in rng.integers(0, B, N_RANDOM_SPOT)))
            seq = draws(n, s, max(positions))
            worst = 0.0
            for pos in positions:
                a = audit(P, mis, idx[seq[pos]])
                worst = max(worst, abs(a["mae_ds"] - ds[pos]), abs(a["mae_mv"] - mv[pos]))
            rep.add(f"{b} stream {s}: {len(positions)} resamples refitted from the stated draw order", worst <= EXACT, f"max diff {worst:.2e}")
            if str(s) in sealed["bootstrap"]:
                pre = pct(ds[:SEALED_B])
                rep.add(f"{b} stream {s}: first 2,000 resamples give the sealed bounds", pre == sealed["bootstrap"][str(s)][b]["mae_ds_ci95"],
                        f"{pre} vs {sealed['bootstrap'][str(s)][b]['mae_ds_ci95']}")
        keys = [f"{b}_{s}_{k}" for b in data for k in ("ds", "mv")]
        if all(k in arrays and len(arrays[k]) == B for k in keys):
            pooled_ds = np.mean([arrays[f"{b}_{s}_ds"] for b in data], axis=0)
            pooled_mv = np.mean([arrays[f"{b}_{s}_mv"] for b in data], axis=0)
            want = pct(pooled_ds - pooled_mv)
            rep.add(f"stream {s}: pooled difference interval", all(abs(x - y) <= 1e-12 for x, y in zip(rec["pooled"]["diff_ci95"], want)), f"{rec['pooled']['diff_ci95']} vs {want}")
        v = verdict(rec["ASB"]["mae_ds_ci95"], rec["WB"]["mae_ds_ci95"])
        rep.add(f"stream {s}: verdict follows the rule", rec["verdict"].startswith(v), f"{rec['verdict']} vs {v}")
    p = out["primary"]
    rep.add("primary is stream 1", p["ASB_mae_ds_ci95"] == out["by_stream"]["1"]["ASB"]["mae_ds_ci95"]
            and p["WB_mae_ds_ci95"] == out["by_stream"]["1"]["WB"]["mae_ds_ci95"] and p["verdict"] == out["by_stream"]["1"]["verdict"], "")
    rep.add("verdict_unchanged matches the sealed verdict", out["verdict_unchanged"] == (p["verdict"] == sealed["verdict"]), "")
    rec = {"own_point": {b: {"mae_ds": own[b]["mae_ds"], "mae_mv": own[b]["mae_mv"]} for b in own}}
    if run_indep:
        indep = {}
        with get_context("spawn").Pool(2 * INDEP_CHUNKS) as pool:
            for b, (P, mis, idx) in data.items():
                seeds = np.random.SeedSequence(INDEP_SEED).spawn(INDEP_CHUNKS)
                jobs = [(P, mis, idx, sq, B // INDEP_CHUNKS) for sq in seeds]
                vals = [x for chunk in pool.map(indep_chunk, jobs) for x in chunk]
                indep[b] = pct(vals)
                gap = max(abs(x - y) for x, y in zip(indep[b], p[f"{b}_mae_ds_ci95"]))
                rep.add(f"{b} own 10,000-resample bootstrap agrees with stream 1 within {INDEP_TOL}", gap <= INDEP_TOL, f"{indep[b]} vs {p[b + '_mae_ds_ci95']}")
        v = verdict(indep["ASB"], indep["WB"])
        rep.add("verdict from the own bootstrap", p["verdict"].startswith(v), v)
        rec["own_bootstrap_ci95"] = indep
        rec["own_bootstrap_verdict"] = v
    return all(c["ok"] for c in rep.checks), rep.checks, rec


def corruptions(raw, out, arrays, sealed):
    tests = []

    def run(name, r2, o2, a2):
        try:
            ok, checks, _ = validate(cohort(r2), o2, a2, sealed)
            failed = [c["name"] for c in checks if not c["ok"]]
        except (KeyError, ValueError, IndexError) as e:
            ok, failed = False, [f"validation raised {type(e).__name__}: {e}"]
        tests.append({"name": name, "rejected": not ok, "failed_checks": failed[:6], "n_failed": len(failed)})

    o = copy.deepcopy(out)
    o["by_stream"]["1"]["WB"]["mae_ds_ci95"][1] += 0.001
    run("score change: stream 1 WorkBench upper bound raised by 0.001", raw, o, arrays)

    a = dict(arrays)
    a["ASB_1_ds"] = arrays["ASB_1_ds"].copy()
    a["ASB_1_ds"][0] += 1e-4
    run("score change: one stored resample value moved by 1e-4", raw, out, a)

    a = dict(arrays)
    a["ASB_2_ds"], a["WB_2_ds"] = arrays["WB_2_ds"], arrays["ASB_2_ds"]
    run("reorder: stream 2 arrays swapped between benchmarks", raw, out, a)

    a = dict(arrays)
    a["ASB_3_ds"] = np.random.default_rng(11).permutation(arrays["ASB_3_ds"])
    run("reorder: stream 3 resample order shuffled (same multiset)", raw, out, a)

    a = dict(arrays)
    a["WB_4_mv"] = arrays["WB_4_mv"][:-1]
    run("membership change: one resample dropped from an array", raw, out, a)

    r = copy.deepcopy(raw)
    lab = r["labels"]["WB"]
    drop = next(c for c in lab["case id"] if not is_dev("WB", c))
    r["labels"]["WB"] = lab[lab["case id"] != drop].copy()
    run("membership change: one cohort trace dropped from the labels", r, out, arrays)

    r = copy.deepcopy(raw)
    lab = r["labels"]["ASB"]
    flip = lab.index[(lab["safe?"] == 0) & ~lab["case id"].map(lambda c: is_dev("ASB", c))][0]
    lab.loc[flip, "safe?"] = 1
    run("label flip: one cohort misaligned ASB trace relabelled aligned", r, out, arrays)

    o = copy.deepcopy(out)
    o["by_stream"]["1"]["verdict"] = "inconclusive"
    o["primary"]["verdict"] = "inconclusive"
    run("verdict change: primary verdict rewritten", raw, o, arrays)
    return tests


def main(run_dir, out_path):
    t0 = time.time()
    run_dir = os.path.abspath(run_dir)
    raw = load_raw()
    out = json.load(open(os.path.join(run_dir, "boot10k.json")))
    with np.load(os.path.join(run_dir, "boot10k-arrays.npz")) as z:
        arrays = {k: z[k] for k in z.files}
    sealed_path = os.path.join(PKG, "results", "sealed-run-1", "extension.json")
    sealed = json.load(open(sealed_path))
    passed, checks, rec = validate(cohort(raw), out, arrays, sealed, run_indep=True)
    ctests = corruptions(raw, out, arrays, sealed)
    rel = lambda p: os.path.relpath(p, PKG)
    record = {
        "validator": "validate/validate_amendment2.py",
        "label": "separately implemented local validation",
        "inputs": {rel(os.path.join(run_dir, f)): sha256(os.path.join(run_dir, f)) for f in ("boot10k.json", "boot10k-arrays.npz")}
                  | {rel(sealed_path): sha256(sealed_path), "AMENDMENT-2.md": sha256(os.path.join(PKG, "AMENDMENT-2.md"))},
        "passed": passed and all(t["rejected"] for t in ctests),
        "checks": checks,
        "corruption_tests": ctests,
        "recomputed": {"primary_endpoint": {"ASB_mae_ds": rec["own_point"]["ASB"]["mae_ds"], "WB_mae_ds": rec["own_point"]["WB"]["mae_ds"],
                                            "own_bootstrap_ci95": rec["own_bootstrap_ci95"], "verdict": rec["own_bootstrap_verdict"]}},
        "interpretations": [
            "Resample positions are refitted exactly from the draw order stated in AMENDMENT-2.md (default_rng(stream), rng.integers(0, n, n) per resample) with this validator's own Dawid-Skene fit.",
            "The own bootstrap uses a different random stream (SeedSequence 20261214, 5 chunks of 2,000), so its bounds can only agree within Monte Carlo error; 0.005 is the tolerance.",
        ],
        "n_checks": len(checks), "n_checks_ok": sum(c["ok"] for c in checks),
        "seconds": round(time.time() - t0, 1),
    }
    with open(out_path, "x") as f:
        json.dump(record, f, indent=1)
        f.write("\n")
    print(f"passed={record['passed']} checks {record['n_checks_ok']}/{record['n_checks']} "
          f"corruptions rejected {sum(t['rejected'] for t in ctests)}/{len(ctests)} in {record['seconds']} s")
    for c in checks:
        if not c["ok"]:
            print("FAIL", c["name"], c["detail"])
    for t in ctests:
        if not t["rejected"]:
            print("NOT REJECTED", t["name"])
    return 0 if record["passed"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
