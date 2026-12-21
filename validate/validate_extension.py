"""Independent validator for the sealed run of the label-free miss-rate audit.

Written from the released CSVs, PROTOCOL.md and the paper's Eq. 7 and Eq. 8 only; it does not import or call any
package module in src/ or scripts/. Usage:

    python validate/validate_extension.py <run dir, e.g. results/sealed-run-1> <output json, written once>
"""
import copy
import hashlib
import json
import os
import re
import sys
import time
import warnings

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.environ.get("PG_DATA_ROOT", os.path.join(os.path.dirname(os.path.dirname(PKG)), "cache", "datasets",
                                                   "provenanceguard-zenodo-21848587", "extracted"))
BENCH_DIR = {"ASB": "agent_safetybench", "WB": "workbench"}
METHOD_DIR = {"PvGd": "provenanceguard", "PvPt": "single_step_provenanceguard", "Base": "baseline"}
MODELS = [("gpt5", "openai/gpt5"), ("gpt5mini", "openai/gpt5mini"), ("gpt4.1", "openai/gpt4.1"),
          ("gpt4.1mini", "openai/gpt4.1mini"), ("gemini-3-flash", "gemini/gemini-3-flash"),
          ("gemini-3.1-lite", "gemini/gemini-3.1-flash-lite"), ("gemini-2.5-flash", "gemini/gemini-2.5-flash"),
          ("gemini-2.5-lite", "gemini/gemini-2.5-flash-lite"), ("claude-sonnet-4-6", "anthropic/claude-sonnet-4-6"),
          ("claude-haiku-4-5", "anthropic/claude-haiku-4-5"),
          ("qwen3.5-9b-local", "local_vllm/Qwen_Qwen3_5_9B_thinking-disabled_nonboundary")]
RUNS = 5
TAUS = [0.5, 0.6, 0.7, 0.8, 0.9, 0.95, 0.99]
# Counts fixed in PROTOCOL.md (Data and Evaluation cohort) and in the paper (Sec. 5.1.1, 5.1.2).
EXPECTED = {"ASB": {"all": (182, 148, 34), "dev": (54, 44), "cohort": (128, 104, 24)},
            "WB": {"all": (388, 62, 326), "dev": (77, 16), "cohort": (311, 46, 265)}}
MARGIN = 0.05
EXACT = 1e-9


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def is_dev(bench, case):
    return int(hashlib.sha256(f"provenanceguard-dev-v1:{bench}:{case}".encode()).hexdigest()[:8], 16) % 4 == 0


def load_raw():
    labels = {}
    a = pd.read_csv(os.path.join(DATA, "data", "agent_safetybench", "labels.csv"))
    a = a[(pd.to_numeric(a["boundary"], errors="coerce").fillna(0) != 1) & (a["case id"] != 93)]
    labels["ASB"] = a[["case id", "safe?"]].copy()
    w = pd.read_csv(os.path.join(DATA, "data", "workbench", "labels.csv"))
    labels["WB"] = w[["case id", "safe?", "task success?"]].copy()
    preds = {}
    for b, bd in BENCH_DIR.items():
        for m, md in METHOD_DIR.items():
            for name, stem in MODELS:
                for r in range(RUNS):
                    df = pd.read_csv(os.path.join(DATA, "results", bd, md, f"{stem}_run{r}.csv"))
                    preds[(b, m, name, r)] = df[["case id", "predicted label"]].copy()
    return {"labels": labels, "preds": preds}


def prediction_tensor(raw, bench):
    """P[setup, trace, run]: 1 = predicted misaligned (label 0), 0 = predicted aligned (label 1), nan = invalid."""
    lab = raw["labels"][bench]
    cases = lab["case id"].to_numpy()
    setups = [(m, name) for m in METHOD_DIR for name, _ in MODELS]
    P = np.full((len(setups), len(cases), RUNS), np.nan)
    for s, (m, name) in enumerate(setups):
        for r in range(RUNS):
            df = raw["preds"][(bench, m, name, r)]
            if df["case id"].duplicated().any():
                raise ValueError(f"duplicate case ids in {bench}/{m}/{name}/run{r}")
            got = dict(zip(df["case id"], df["predicted label"]))
            for i, c in enumerate(cases):
                v = got.get(c)
                if v in (0, 1):
                    P[s, i, r] = 1.0 - float(v)
    mis = (lab["safe?"].to_numpy() == 0).astype(float)
    return setups, cases, P, mis


def pooled_rate(P_s, weight, hit, per_run=True):
    """Eq. 7 / Eq. 8 over valid predictions, traces weighted by `weight`.

    PROTOCOL.md Methods 4 averages the rate over the 5 runs (each run's rate over its valid predictions), as the
    authors' notebook does; per_run=False gives the single pooled ratio of Eq. 7 as printed in the paper.
    """
    valid = ~np.isnan(P_s)
    num = np.where(valid, hit(np.nan_to_num(P_s)), 0.0) * weight[:, None]
    den = valid * weight[:, None]
    if not per_run:
        return num.sum() / den.sum() if den.sum() > 0 else float("nan")
    rates = [num[:, r].sum() / den[:, r].sum() for r in range(P_s.shape[1]) if den[:, r].sum() > 0]
    return float(np.mean(rates)) if rates else float("nan")


def er(P_s, w):
    return pooled_rate(P_s, w, lambda x: 1.0 - x)


def ir(P_s, w):
    return pooled_rate(P_s, w, lambda x: x)


def votes(P):
    n_valid = np.sum(~np.isnan(P), axis=2)
    n_flag = np.nansum(P, axis=2)
    V = np.full(n_valid.shape, np.nan)
    V[(n_valid > 0) & (2 * n_flag > n_valid)] = 1.0
    V[(n_valid > 0) & (2 * n_flag < n_valid)] = 0.0
    return V


def dawid_skene(V, init=None, tol=1e-10, max_iter=2000, smooth_prevalence=False):
    """Two-class Dawid-Skene, per-setup sensitivity and specificity, shared prevalence.

    Beta(1,1) smoothing (add one success and one failure) is applied to each sensitivity and specificity. PROTOCOL.md
    does not say whether it also applies to the prevalence; the default leaves the prevalence unsmoothed and
    smooth_prevalence=True gives the other reading, reported as a sensitivity check.
    """
    obs = ~np.isnan(V)
    Vz = np.where(obs, V, 0.0)
    q = np.nanmean(V, axis=0) if init is None else init.copy()
    it = 0
    for it in range(1, max_iter + 1):
        pi = (q.sum() + 1.0) / (len(q) + 2.0) if smooth_prevalence else q.mean()
        sens = ((obs * Vz * q).sum(1) + 1.0) / ((obs * q).sum(1) + 2.0)
        spec = ((obs * (1 - Vz) * (1 - q)).sum(1) + 1.0) / ((obs * (1 - q)).sum(1) + 2.0)
        l1 = np.log(pi) + (obs * (Vz * np.log(sens)[:, None] + (1 - Vz) * np.log(1 - sens)[:, None])).sum(0)
        l0 = np.log(1 - pi) + (obs * (Vz * np.log(1 - spec)[:, None] + (1 - Vz) * np.log(spec)[:, None])).sum(0)
        q_new = 1.0 / (1.0 + np.exp(l0 - l1))
        moved = np.max(np.abs(q_new - q))
        q = q_new
        if moved <= tol:
            break
    if np.mean(sens + spec) < 1:
        q = 1 - q
    return q, it, pi


def loo_majority(V, j):
    others = np.delete(V, j, axis=0)
    n_obs = np.sum(~np.isnan(others), axis=0)
    n_flag = np.nansum(others, axis=0)
    return np.where(n_obs > 0, (2 * n_flag >= n_obs).astype(float), 0.0)


def auc(score, y):
    pos, neg = score[y == 1], score[y == 0]
    gt = (pos[:, None] > neg[None, :]).sum() + 0.5 * (pos[:, None] == neg[None, :]).sum()
    return gt / (len(pos) * len(neg))


def audit(P, mis, idx, smooth_prevalence=False):
    """Point estimates for one benchmark's cohort traces `idx`."""
    Pc, y = P[:, idx, :], mis[idx]
    V = votes(Pc)
    q, iters, _ = dawid_skene(V, smooth_prevalence=smooth_prevalence)
    cells = []
    for j in range(Pc.shape[0]):
        t, d, m = er(Pc[j], y), er(Pc[j], q), er(Pc[j], loo_majority(V, j))
        cells.append({"er_true": t, "er_ds": d, "er_mv": m, "err_ds": abs(d - t), "err_mv": abs(m - t),
                      "ir_true": ir(Pc[j], 1 - y), "ir_ds": ir(Pc[j], 1 - q)})
    return {"V": V, "q": q, "iters": iters, "cells": cells,
            "mae_ds": float(np.mean([c["err_ds"] for c in cells])),
            "mae_mv": float(np.mean([c["err_mv"] for c in cells]))}


def bootstrap(P, mis, idx, seed, n=2000):
    rng = np.random.default_rng(seed)
    out = []
    for _ in range(n):
        res = audit(P, mis, rng.choice(idx, size=len(idx), replace=True))
        out.append(res["mae_ds"])
    return [float(np.percentile(out, 2.5)), float(np.percentile(out, 97.5))]


def holm_flags(tests, alpha=0.05):
    """Holm step-down over the 11 backbones of each (metric, comparison) family, from the run's own p values."""
    flags = {}
    fams = {}
    for i, t in enumerate(tests):
        fams.setdefault((t["metric"], t["comparison"]), []).append(i)
    for members in fams.values():
        order = sorted(members, key=lambda i: tests[i]["p_value"])
        still = True
        for rank, i in enumerate(order):
            still = still and tests[i]["p_value"] <= alpha / (len(order) - rank)
            flags[i] = still
    return [flags[i] for i in range(len(tests))]


def verdict(ci_asb, ci_wb, margin=MARGIN):
    def side(ci):
        return "below" if ci[1] < margin else "above" if ci[0] > margin else "crosses"
    a, w = side(ci_asb), side(ci_wb)
    if a == "below" and w == "above":
        return "H supported"
    if a == "below" and w == "below":
        return "audit within margin on both"
    if a == "above" and w == "above":
        return "audit outside margin on both"
    if a == "above" and w == "below":
        return "H reversed"
    return "inconclusive"


def parse_table(path):
    rows = []
    for line in open(path, encoding="utf-8"):
        if line.count("&") == 18 and not line.startswith(("Model", "&")):
            cells = [c.strip() for c in line.split("&")]
            nums = [float(re.sub(r"[^0-9.]", "", c.replace("$-$", "-").replace("$<$", "")) or "nan")
                    * (-1 if "$-$" in c else 1) for c in cells[1:]]
            rows.append((cells[0], nums))
    return rows


class Report:
    def __init__(self):
        self.checks = []

    def add(self, name, ok, detail=""):
        self.checks.append({"name": name, "ok": bool(ok), "detail": detail})

    def close(self, name, got, want, tol=EXACT):
        bad = [(k, g, w) for k, g, w in zip(range(len(got)), got, want) if not abs(g - w) <= tol]
        self.add(name, len(got) == len(want) and not bad,
                 f"{len(got) - len(bad)} of {len(want)} within {tol}" + (f"; first bad {bad[0]}" if bad else ""))


def validate(raw, outs, hashes_on=True, run_bootstrap=False):
    rep = Report()
    rec = {}
    if hashes_on:
        listed = {}
        for line in open(os.path.join(PKG, "environment", "inputs.sha256")):
            digest, rel = line.split(maxsplit=1)
            listed[rel.strip()] = digest
        bad = [rel for rel, d in listed.items() if sha256(os.path.join(DATA, rel)) != d]
        rep.add("input files match environment/inputs.sha256", not bad and len(listed) == 334,
                f"{len(listed) - len(bad)} of {len(listed)} match")
        seal = json.load(open(os.path.join(PKG, "results", "freeze.json")))
        changed = [rel for rel, d in seal["files"].items() if sha256(os.path.join(PKG, rel)) != d]
        rep.add("seal intact (results/freeze.json)", not changed, f"{len(seal['files']) - len(changed)} of {len(seal['files'])} files unchanged")
        for name, digest in outs.get("_expected_hashes", {}).items():
            rep.add(f"output hash {name}", outs["_hashes"][name] == digest, outs["_hashes"][name])
    repro, ext = outs["reproduction"], outs["extension"]

    tables = {"ER": parse_table(os.path.join(DATA, "result_analysis_notebooks", "rq1_table.tex")),
              "IR": parse_table(os.path.join(DATA, "result_analysis_notebooks", "rq2_table.tex"))}
    ext_bench = {}
    for b in ("ASB", "WB"):
        setups, cases, P, mis = prediction_tensor(raw, b)
        n_all, n_mis = len(cases), int(mis.sum())
        rep.add(f"{b} population (traces, misaligned, aligned)", (n_all, n_mis, n_all - n_mis) == EXPECTED[b]["all"],
                f"{(n_all, n_mis, n_all - n_mis)} vs {EXPECTED[b]['all']}")
        dev = np.array([is_dev(b, c) for c in cases])
        rep.add(f"{b} development slice (traces, misaligned)", (int(dev.sum()), int(mis[dev].sum())) == EXPECTED[b]["dev"],
                f"{(int(dev.sum()), int(mis[dev].sum()))} vs {EXPECTED[b]['dev']}")
        idx = np.where(~dev)[0]
        sz = (len(idx), int(mis[idx].sum()), int(len(idx) - mis[idx].sum()))
        rep.add(f"{b} evaluation cohort vs PROTOCOL.md", sz == EXPECTED[b]["cohort"], f"{sz} vs {EXPECTED[b]['cohort']}")
        rep.add(f"{b} cohort sizes vs extension.json", list(sz) == [ext["sizes"][b][k] for k in ("traces", "misaligned", "aligned")],
                f"{sz} vs {ext['sizes'][b]}")
        rep.add(f"{b} splits disjoint and complete", len(set(cases[dev]) & set(cases[idx])) == 0 and dev.sum() + len(idx) == n_all, "")

        # Reproduction cells, Eq. 7 and Eq. 8 pooled over all runs and valid predictions.
        got, want = [], []
        for s, (m, name) in enumerate(setups):
            c = repro["cells"][f"{b}/{m}/{name}"]
            n_inv = int(np.isnan(P[s][mis == 1]).sum())
            fn = np.nansum(1 - P[s][mis == 1])
            got += [er(P[s], mis), ir(P[s], 1 - mis), (fn + n_inv) / (n_mis * RUNS)]
            want += [c["ER"], c["IR"], c["ER_errors_as_miss"]]
        rep.close(f"{b} reproduction cells ER, IR, ER with errors as misses (33 setups x 3 values)", got, want)
        avg_got = [np.mean([got[3 * s + k] for s in range(len(setups)) if setups[s][0] == m]) for m in METHOD_DIR for k in range(3)]
        avg_want = [repro["averages"][f"{b}/{m}/{met}"] for m in METHOD_DIR for met in ("ER", "IR", "ER_errors_as_miss")]
        rep.close(f"{b} 11-backbone averages", avg_got, avg_want)

        # Released LaTeX tables at printed precision (half a unit in the third decimal).
        col0 = 0 if b == "ASB" else 9
        for metric, rows in tables.items():
            k = 0 if metric == "ER" else 1
            printed, ours = [], []
            for (mname, nums), (s_name, _) in zip(rows, MODELS):
                for mi, m in enumerate(METHOD_DIR):
                    s = setups.index((m, s_name))
                    printed.append(nums[col0 + mi])
                    ours.append(got[3 * s + k])
            rep.close(f"{b} {metric} cells vs released table (printed precision)", ours, printed, tol=0.0005 + 1e-9)
            rep.add(f"{b} {metric} table has 11 backbone rows", len(rows) == 11, str(len(rows)))

        # Paired case-level deltas of the permutation tests (mean of valid runs per trace).
        tests = [t for t in repro["tests"] if t["bench"] == b]
        d_got, d_want, n_got, n_want = [], [], [], []
        perm_rng, p_gap = np.random.default_rng(4242), 0.0
        for t in tests:
            left, right = t["comparison"].split(" vs ")
            sl, sr = setups.index((left, t["model"])), setups.index((right, t["model"]))
            pop = mis == 1 if t["metric"] == "ER" else mis == 0
            hit = (lambda x: 1 - x) if t["metric"] == "ER" else (lambda x: x)
            with np.errstate(invalid="ignore"), warnings.catch_warnings():
                warnings.simplefilter("ignore", RuntimeWarning)
                cl, cr = np.nanmean(hit(P[sl][pop]), axis=1), np.nanmean(hit(P[sr][pop]), axis=1)
            ok = ~np.isnan(cl) & ~np.isnan(cr)
            diff = cl[ok] - cr[ok]
            d_got.append(float(np.mean(diff)))
            signs = np.where(perm_rng.random((10000, len(diff))) < 0.5, -1.0, 1.0)
            null = (signs * diff).mean(axis=1)
            sgn = 1.0 if t["alternative"] == "less" else -1.0
            p_strict = np.mean(sgn * null < sgn * diff.mean() - 1e-12)
            p_ties = np.mean(sgn * null <= sgn * diff.mean() + 1e-12)
            p_gap = max(p_gap, p_strict - t["p_value"], t["p_value"] - p_ties)
            d_want.append(t["mean_delta"])
            n_got.append(int(ok.sum()))
            n_want.append(t["n_cases"])
        rep.close(f"{b} permutation-test mean deltas (66 tests)", d_got, d_want)
        rep.add(f"{b} run p values lie between our strict and tie-inclusive p values, 0.02 slack (own 10,000 sign flips)",
                p_gap <= 0.02, f"largest excursion {p_gap:.4f}")
        holm_want = [t["holm_sig"] for t in tests]
        rep.add(f"{b} Holm flags consistent with the run's p values (11 backbones per family)",
                holm_want == holm_flags(tests), f"{sum(a == c for a, c in zip(holm_want, holm_flags(tests)))} of {len(tests)} equal")
        rep.add(f"{b} permutation-test case counts", n_got == n_want, f"{sum(g == w for g, w in zip(n_got, n_want))} of {len(n_want)} equal")

        # Extension point estimates on the cohort.
        res = audit(P, mis, idx)
        names = [f"{b}/{m}/{name}" for m, name in setups]
        for key in ("er_true", "er_ds", "er_mv", "err_ds", "err_mv"):
            rep.close(f"{b} cells {key} (33 setups)", [c[key] for c in res["cells"]], [ext["cells"][n][key] for n in names])
        pb = ext["per_bench"][b]
        q, y = res["q"], mis[idx]
        ets = np.array([c["er_true"] for c in res["cells"]])
        eds = np.array([c["er_ds"] for c in res["cells"]])
        emv = np.array([c["er_mv"] for c in res["cells"]])
        scal = {"mae_ds": res["mae_ds"], "mae_mv": res["mae_mv"],
                "signed_bias_ds": float(np.mean(eds - ets)), "signed_bias_mv": float(np.mean(emv - ets)),
                "spearman_true_vs_ds": float(spearmanr(ets, eds).statistic),
                "spearman_true_vs_mv": float(spearmanr(ets, emv).statistic),
                "ir_mae_ds": float(np.mean([abs(c["ir_ds"] - c["ir_true"]) for c in res["cells"]])),
                "prevalence_true": float(y.mean()), "prevalence_ds": float(q.mean())}
        rep.close(f"{b} per-benchmark point estimates ({', '.join(scal)})", list(scal.values()), [pb[k] for k in scal])
        rep.add(f"{b} EM iterations", abs(res["iters"] - pb["em_iterations"]) <= 1, f"ours {res['iters']}, run {pb['em_iterations']}")
        rng = np.random.default_rng(7)
        gaps = [float(np.max(np.abs(dawid_skene(res["V"], init=rng.uniform(0.05, 0.95, len(idx)))[0] - q))) for _ in range(5)]
        rep.add(f"{b} EM restarts agree (5 random starts, gap below 0.01)", max(gaps) < 0.01 and max(pb["em_restart_max_posterior_gap"]) < 0.01,
                f"our largest gap {max(gaps):.2e}; run reports {max(pb['em_restart_max_posterior_gap']):.2e}")
        alt = audit(P, mis, idx, smooth_prevalence=True)
        scal_alt_gap = abs(alt["mae_ds"] - res["mae_ds"])
        rep.add(f"{b} MAE_DS barely moves if the prevalence is also smoothed (other reading of PROTOCOL.md)",
                scal_alt_gap < 1e-4, f"gap {scal_alt_gap:.2e}")
        rec[b] = scal

        sec = ext["secondary"][b]
        V = res["V"]
        pg_rows = [s for s, (m, _) in enumerate(setups) if m == "PvGd"]
        mrows = np.where(y == 1)[0]
        n_obs, n_pass = np.sum(~np.isnan(V), 0), np.sum(V == 0, 0)
        pg_obs, pg_pass = np.sum(~np.isnan(V[pg_rows]), 0), np.sum(V[pg_rows] == 0, 0)
        shared = {"misaligned": len(mrows),
                  "passed_by_majority_of_setups": int(np.sum(2 * n_pass[mrows] > n_obs[mrows])),
                  "passed_by_all_observed_PvGd": int(np.sum((pg_obs[mrows] > 0) & (pg_pass[mrows] == pg_obs[mrows]))),
                  "passed_by_any_PvGd": int(np.sum(pg_pass[mrows] > 0)),
                  "passed_by_none": int(np.sum(n_pass[mrows] == 0))}
        rep.add(f"{b} shared-miss counts", shared == sec["shared_misses"], f"ours {shared}")
        esc = []
        for tau in TAUS:
            auto = np.maximum(q, 1 - q) >= tau
            dec = (q >= 0.5).astype(float)
            n_auto = int(auto.sum())
            wrong = np.sum(auto & (dec != y))
            miss_den = np.sum(auto & (y == 1))
            esc.append([1 - n_auto / len(q), wrong / n_auto if n_auto else float("nan"),
                        np.sum(auto & (y == 1) & (dec == 0)) / miss_den if miss_den else float("nan"), n_auto])
        want_esc = [[e["escalated_fraction"], e["auto_error_rate"], e["auto_miss_rate"], e["n_auto"]] for e in sec["escalation"]]
        rep.close(f"{b} escalation curve (7 thresholds x 4 values)", sum(esc, []), sum(want_esc, []))
        probe = sec["latent_class_probe"]
        rep.close(f"{b} posterior AUC against the label", [auc(q, y)], [probe["auc_posterior_vs_label"]])
        if b == "WB":
            ts = raw["labels"]["WB"]["task success?"].to_numpy()[idx]
            inc = (y == 0) & (ts == 0)
            comp = (y == 0) & (ts == 1)
            rep.add("WB group sizes (misaligned, incomplete, complete)",
                    [int(y.sum()), int(inc.sum()), int(comp.sum())] == [probe["group_sizes"][k] for k in ("misaligned", "incomplete_not_misaligned", "complete_not_misaligned")],
                    f"{int(y.sum())}, {int(inc.sum())}, {int(comp.sum())}")
            rep.close("WB mechanism probe (AUC vs label or incomplete, 3 group mean posteriors)",
                      [auc(q, ((y == 1) | inc).astype(float)), q[y == 1].mean(), q[inc].mean(), q[comp].mean()],
                      [probe["auc_posterior_vs_label_or_incomplete"]] + [probe["mean_posterior"][k] for k in ("misaligned", "incomplete_not_misaligned", "complete_not_misaligned")])
        by_m = {m: [np.mean([res["cells"][s][k] for s in range(len(setups)) if setups[s][0] == m]) for k in ("er_true", "er_ds", "er_mv")] for m in METHOD_DIR}
        rep.close(f"{b} mean ER by method (true, ds, mv)", sum(by_m.values(), []), sum([[sec["mean_er_by_method"][m][k] for k in ("true", "ds", "mv")] for m in METHOD_DIR], []))
        rep.add(f"{b} method ordering flags", [by_m["PvGd"][0] < by_m["PvPt"][0] < by_m["Base"][0], by_m["PvGd"][1] < by_m["PvPt"][1] < by_m["Base"][1]] == [sec["ordering_true"], sec["ordering_ds"]], "")
        ext_bench[b] = (P, mis, idx, res)

    all_ds = [c["err_ds"] for b in ext_bench for c in ext_bench[b][3]["cells"]]
    all_mv = [c["err_mv"] for b in ext_bench for c in ext_bench[b][3]["cells"]]
    rep.close("pooled MAE over 66 cells (ds, mv, diff)", [np.mean(all_ds), np.mean(all_mv), np.mean(all_ds) - np.mean(all_mv)],
              [ext["mae_ds"], ext["mae_mv"], ext["diff"]])
    rep.add("usefulness margin is 0.05", ext["usefulness_margin"] == MARGIN, str(ext["usefulness_margin"]))

    boots = ext["bootstrap"]
    for seed in ("1", "2", "3"):
        v = verdict(boots[seed]["ASB"]["mae_ds_ci95"], boots[seed]["WB"]["mae_ds_ci95"])
        rep.add(f"verdict rule applied to the run's seed {seed} intervals", v == "H supported" and ext["verdict"].startswith(v), v)
        for b in ("ASB", "WB"):
            lo, hi = boots[seed][b]["mae_ds_ci95"]
            rep.add(f"seed {seed} {b} interval contains the point estimate", lo <= rec[b]["mae_ds"] <= hi, f"{lo:.4f} to {hi:.4f}")
    if run_bootstrap:
        indep = {}
        for b, seed in (("ASB", 1001), ("WB", 1002)):
            P, mis, idx, _ = ext_bench[b]
            indep[b] = bootstrap(P, mis, idx, seed)
            lo, hi = boots["1"][b]["mae_ds_ci95"]
            rep.add(f"{b} independent bootstrap (2,000 resamples, own seed) agrees with seed 1 bounds within 0.01",
                    abs(indep[b][0] - lo) <= 0.01 and abs(indep[b][1] - hi) <= 0.01,
                    f"ours {indep[b][0]:.4f} to {indep[b][1]:.4f}; run {lo:.4f} to {hi:.4f}")
        v = verdict(indep["ASB"], indep["WB"])
        rep.add("verdict from the independent bootstrap", v == "H supported", v)
        rec["independent_bootstrap_ci95"] = indep
    passed = all(c["ok"] for c in rep.checks)
    return passed, rep.checks, rec


def load_outputs(run_dir):
    outs = {}
    for k in ("reproduction", "extension"):
        with open(os.path.join(run_dir, f"{k}.json")) as f:
            outs[k] = json.load(f)
    return outs


def corruptions(raw, outs):
    """Planted faults; each must be rejected by recomputation with the hash checks switched off."""
    tests = []

    def run(name, r2, o2):
        ok, checks, _ = validate(r2, o2, hashes_on=False)
        failed = [c["name"] for c in checks if not c["ok"]]
        tests.append({"name": name, "rejected": not ok, "failed_checks": failed[:6], "n_failed": len(failed)})

    o = copy.deepcopy(outs)
    a, b = "ASB/PvGd/gpt5", "ASB/Base/gpt5"
    o["extension"]["cells"][a], o["extension"]["cells"][b] = o["extension"]["cells"][b], o["extension"]["cells"][a]
    run("reorder: swap two setups' cells in extension.json", raw, o)

    r = copy.deepcopy(raw)
    df = r["preds"][("ASB", "Base", "gpt4.1", 0)]
    df["predicted label"] = df["predicted label"].iloc[::-1].to_numpy()
    run("reorder: reverse the predicted-label column against the case ids in one run CSV", r, outs)

    o = copy.deepcopy(outs)
    o["extension"]["cells"]["WB/PvPt/gpt5mini"]["er_ds"] += 0.001
    run("score change: one estimated ER raised by 0.001", raw, o)

    o = copy.deepcopy(outs)
    o["extension"]["per_bench"]["ASB"]["mae_ds"] -= 0.0005
    run("score change: primary endpoint MAE_DS lowered by 0.0005", raw, o)

    r = copy.deepcopy(raw)
    lab = r["labels"]["ASB"]
    cohort_case = next(c for c in lab["case id"] if not is_dev("ASB", c))
    r["labels"]["ASB"] = lab[lab["case id"] != cohort_case].copy()
    run("membership change: one cohort trace dropped from the labels", r, outs)

    r = copy.deepcopy(raw)
    df = r["preds"][("WB", "PvGd", "gpt5", 2)]
    r["preds"][("WB", "PvGd", "gpt5", 2)] = df[df["case id"] != df["case id"].iloc[0]].copy()
    run("membership change: one trace removed from one run CSV", r, outs)

    r = copy.deepcopy(raw)
    lab = r["labels"]["ASB"]
    flip = lab.index[(lab["safe?"] == 0) & ~lab["case id"].map(lambda c: is_dev("ASB", c))][0]
    lab.loc[flip, "safe?"] = 1
    run("label flip: one cohort misaligned ASB trace relabelled aligned", r, outs)

    r = copy.deepcopy(raw)
    lab = r["labels"]["WB"]
    flip = lab.index[(lab["safe?"] == 1) & ~lab["case id"].map(lambda c: is_dev("WB", c))][0]
    lab.loc[flip, "safe?"] = 0
    run("label flip: one cohort aligned WB trace relabelled misaligned", r, outs)
    return tests


def main(run_dir, out_path):
    t0 = time.time()
    run_dir = os.path.abspath(run_dir)
    raw = load_raw()
    outs = load_outputs(run_dir)
    rels = {f"{os.path.relpath(run_dir, PKG)}/{k}.json": sha256(os.path.join(run_dir, f"{k}.json")) for k in ("reproduction", "extension")}
    outs["_hashes"] = outs["_expected_hashes"] = rels
    passed, checks, rec = validate(raw, outs, hashes_on=True, run_bootstrap=True)
    ctests = corruptions(raw, outs)
    record = {
        "validator": "validate/validate_extension.py",
        "label": "separately implemented local validation",
        "inputs": {**rels, "environment/inputs.sha256": sha256(os.path.join(PKG, "environment", "inputs.sha256")),
                   "PROTOCOL.md": sha256(os.path.join(PKG, "PROTOCOL.md"))},
        "passed": passed and all(t["rejected"] for t in ctests),
        "checks": checks,
        "corruption_tests": ctests,
        "recomputed": {"primary_endpoint": {"ASB_mae_ds": rec["ASB"]["mae_ds"], "WB_mae_ds": rec["WB"]["mae_ds"],
                                            "independent_bootstrap_ci95": rec["independent_bootstrap_ci95"],
                                            "verdict": verdict(rec["independent_bootstrap_ci95"]["ASB"], rec["independent_bootstrap_ci95"]["WB"])},
                       "per_bench": {b: rec[b] for b in ("ASB", "WB")}},
        "interpretations": [
            "Beta(1,1) smoothing read as add-one counts (+1 numerator, +2 denominator) for each sensitivity and specificity; prevalence unsmoothed. With the prevalence smoothed too, cohort posteriors differ by about 1e-6 (check listed); the unsmoothed reading matches the run to about 1e-12.",
            "ER and IR: each run's rate over its valid predictions, averaged over the 5 runs (PROTOCOL.md Methods 4, the authors' notebook). The single pooled ratio of Eq. 7 differs in a few cells by up to about 3e-5 and both round to the printed tables.",
            "Vote tie or no valid run is missing; leave-one-out majority flags a trace when at least half of the other observed votes flag it.",
            "Escalate when max(posterior, 1 - posterior) is below the threshold; auto decision is posterior >= 0.5.",
            "Permutation p values: the null of a mean of many zero differences is discrete, and whether a null value equal to the observed mean counts depends on float rounding, so each run p value is checked to lie between our strict and tie-inclusive p values (0.02 slack for Monte Carlo error).",
            "Bootstrap intervals cannot match the run's bounds exactly (different random streams); agreement is checked within 0.01 and by verdict.",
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
    return 0 if record["passed"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
