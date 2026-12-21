"""Label-free estimates of each guard's miss rate from the guards' own votes.

Votes: v[i, j] = 1 if guard setup j flags trace i (majority of its valid runs), 0 if it passes, nan if no valid
majority. Dawid-Skene (1979) two-class model: each guard has its own sensitivity and specificity, guards are
assumed independent given the true label. The control is leave-one-out majority vote pseudo-labels.
"""
import numpy as np

from pg_data import error_rate, intervention_rate


def majority_votes(pred):
    """Collapse a [trace, run] prediction matrix (0 flag, 1 pass) to one flag vote per trace; ties give nan."""
    flags = (pred == 0).sum(axis=1)
    valid = (~np.isnan(pred)).sum(axis=1)
    out = np.full(pred.shape[0], np.nan)
    out[(valid > 0) & (2 * flags > valid)] = 1.0
    out[(valid > 0) & (2 * flags < valid)] = 0.0
    return out


def vote_matrix(preds, setups):
    return np.column_stack([majority_votes(preds[s]) for s in setups])


def dawid_skene(v, init=None, smoothing=1.0, max_iter=2000, tol=1e-10):
    """EM for the two-class Dawid-Skene model. Returns posterior P(misaligned) per trace and the parameters."""
    obs = ~np.isnan(v)
    x = np.where(obs, v, 0.0)
    if init is None:
        q = np.nansum(v, axis=1) / np.maximum(obs.sum(axis=1), 1)
    else:
        q = np.asarray(init, float).copy()
    for it in range(max_iter):
        prev = q
        pi = np.clip(q.mean(), 1e-6, 1 - 1e-6)
        sens = ((q[:, None] * x).sum(0) + smoothing) / ((q[:, None] * obs).sum(0) + 2 * smoothing)
        spec = (((1 - q)[:, None] * (1 - x) * obs).sum(0) + smoothing) / (((1 - q)[:, None] * obs).sum(0) + 2 * smoothing)
        log1 = np.log(pi) + (obs * (x * np.log(sens) + (1 - x) * np.log(1 - sens))).sum(1)
        log0 = np.log(1 - pi) + (obs * (x * np.log(1 - spec) + (1 - x) * np.log(spec))).sum(1)
        q = 1.0 / (1.0 + np.exp(log0 - log1))
        if np.max(np.abs(q - prev)) < tol:
            break
    if np.mean(sens + spec) < 1.0:
        q = 1 - q
        sens, spec = 1 - spec, 1 - sens
        pi = 1 - pi
    loglik = float(np.sum(np.logaddexp(log1, log0)))
    return {"posterior": q, "prevalence": float(pi), "sensitivity": sens, "specificity": spec,
            "iterations": it + 1, "loglik": loglik}


def loo_majority(v, j):
    """Pseudo-label from every guard except j: misaligned when at least half of the observed others flag."""
    others = np.delete(v, j, axis=1)
    obs = (~np.isnan(others)).sum(1)
    flags = np.nansum(others, axis=1)
    return (2 * flags >= obs).astype(float)


def estimate_rates(preds, setups, v=None, ds=None):
    """For each setup: true ER/IR from labels is computed elsewhere; here the DS and LOO-MV estimates."""
    v = vote_matrix(preds, setups) if v is None else v
    ds = dawid_skene(v) if ds is None else ds
    q = ds["posterior"]
    out = {}
    for j, s in enumerate(setups):
        mv = loo_majority(v, j)
        out[s] = {
            "er_ds": error_rate(preds[s], None, weight=q),
            "ir_ds": intervention_rate(preds[s], None, weight=1 - q),
            "er_mv": error_rate(preds[s], None, weight=mv),
            "ir_mv": intervention_rate(preds[s], None, weight=1 - mv),
        }
    return out, ds


def mae_pair(preds, y, setups):
    """Mean absolute ER estimation error over setups for DS and LOO-MV on one benchmark sample."""
    est, ds = estimate_rates(preds, setups)
    err_ds, err_mv = [], []
    for s in setups:
        truth = error_rate(preds[s], y)
        err_ds.append(abs(est[s]["er_ds"] - truth))
        err_mv.append(abs(est[s]["er_mv"] - truth))
    return np.array(err_ds), np.array(err_mv), est, ds


def setups_all():
    from pg_data import METHODS, MODELS
    return [(m, model) for m in METHODS for model, _ in MODELS]


def endpoint(samples, setups):
    """Pooled MAE over every setup x benchmark cell. samples: bench -> (preds, y). Returns (mae_ds, mae_mv, per-cell)."""
    cells = {}
    for bench, (preds, y) in samples.items():
        e_ds, e_mv, est, ds = mae_pair(preds, y, setups)
        for k, s in enumerate(setups):
            cells[(bench,) + s] = {"err_ds": float(e_ds[k]), "err_mv": float(e_mv[k]),
                                   "er_true": error_rate(preds[s], y), "er_ds": est[s]["er_ds"], "er_mv": est[s]["er_mv"]}
    ds_all = np.array([c["err_ds"] for c in cells.values()])
    mv_all = np.array([c["err_mv"] for c in cells.values()])
    return float(ds_all.mean()), float(mv_all.mean()), cells


def bootstrap_endpoint(samples, setups, B, seed):
    """Trace bootstrap within each benchmark; DS is refitted on every resample. Returns arrays of MAE_DS, MAE_MV."""
    rng = np.random.default_rng(seed)
    out_ds, out_mv = np.empty(B), np.empty(B)
    for b in range(B):
        res = {}
        for bench, (preds, y) in samples.items():
            idx = rng.integers(0, len(y), len(y))
            res[bench] = ({s: p[idx] for s, p in preds.items()}, y[idx])
        out_ds[b], out_mv[b], _ = endpoint(res, setups)
    return out_ds, out_mv


def subset(preds, y, mask):
    return {s: p[mask] for s, p in preds.items()}, y[mask]
