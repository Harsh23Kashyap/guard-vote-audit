"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
EXTENSION = "results/sealed-run-1/extension.json"
REPRODUCTION = "results/sealed-run-1/reproduction.json"
AMENDMENT = "results/amendment-2-boot10k/boot10k.json"
AMENDMENT3 = "results/amendment-3/amendment3.json"
STRATA = ("all", "S0", "S1")
SPLIT_PAIRS = ("PvGd vs Base", "PvGd vs PvPt")

BACKBONES = [
    ("gpt5", "GPT-5"), ("gpt5mini", "GPT-5 mini"), ("gpt4.1", "GPT-4.1"), ("gpt4.1mini", "GPT-4.1 mini"),
    ("gemini-3-flash", "Gemini 3 Flash"), ("gemini-3.1-lite", "Gemini 3.1 Flash-Lite"), ("gemini-2.5-flash", "Gemini 2.5 Flash"),
    ("gemini-2.5-lite", "Gemini 2.5 Flash-Lite"), ("claude-sonnet-4-6", "Claude Sonnet 4.6"), ("claude-haiku-4-5", "Claude Haiku 4.5"),
    ("qwen3.5-9b-local", "Qwen 3.5 9B"),
]
METHODS = [("PvGd", "ProvenanceGuard"), ("PvPt", "ProvePrompt"), ("Base", "DirectPrompt")]
BENCHES = [("ASB", "Agent-SafetyBench"), ("WB", "WorkBench")]


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def load(rel):
    with open(os.path.join(PKG, rel)) as f:
        return json.load(f)


def check_validations():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = load(os.path.join("results", name))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            if sha256(os.path.join(PKG, rel)) == digest:
                continue
            # A prose input (an amendment's text) may change only when ERRATA.md records the hash the validation
            # checked; data and result files must match exactly.
            assert rel.endswith(".md") and f"sha256 {digest}" in errata_text(), f"{rel} changed after {name}"
    return sorted(validations)


def errata_text():
    path = os.path.join(PKG, "ERRATA.md")
    return open(path).read() if os.path.exists(path) else ""


def split_block(a3):
    """AMENDMENT-3 part A (exploratory): WorkBench IR on the not-misaligned traces, pooled and split by task success?."""
    pa = a3["part_a_stratified_workbench_ir"]
    strata = {}
    for s in STRATA:
        st = pa["strata"][s]
        strata[s] = {"label": pa["strata_definition"][s], "traces": st["n_traces"], "ir_mean_11": st["ir_eq8_mean_11"],
                     "gaps": {pair: {"gap": st["comparisons"][pair]["mean_gap_11"], "ci95": st["comparisons"][pair]["mean_gap_11_ci95"],
                                     "holm_sig": st["comparisons"][pair]["n_holm_sig"]} for pair in SPLIT_PAIRS}}
    contrast = {pair: {"value": pa["contrast_S0_minus_S1"][pair]["S0_minus_S1"], "ci95": pa["contrast_S0_minus_S1"][pair]["ci95"]} for pair in SPLIT_PAIRS}
    return {"strata": strata, "contrast": contrast, "resamples": a3["B"], "label": a3["label"]}


def bias_block(a3):
    """AMENDMENT-3 part B: signed bias of the mean estimated ER per method, with 10,000-resample intervals."""
    out = {}
    for b, _ in BENCHES:
        stats = a3["part_b_cohort_intervals"]["benchmarks"][b]["stats"]
        out[b] = {m: {"bias": stats[f"bias_ds_{m}"]["point"], "ci95": stats[f"bias_ds_{m}"]["ci95"]} for m, _ in METHODS}
    return out


def project(ext, rep, claims, amend, a3):
    """Every field here is copied from the sealed run's files, the AMENDMENT-2 bootstrap and the AMENDMENT-3 outputs;
    check_projection.py rebuilds it the same way and compares. Intervals shown are the 10,000-resample ones; the
    registered 2,000-resample ones ride along."""
    ir = a3["part_a_stratified_workbench_ir"]["strata"]
    cells = []
    for b, _ in BENCHES:
        for m, _ in METHODS:
            for k, name in BACKBONES:
                c = ext["cells"][f"{b}/{m}/{k}"]
                cell = {"id": f"{b}/{m}/{k}", "bench": b, "method": m, "backbone": k, "backbone_name": name,
                        "er_labelled": c["er_true"], "er_audit": c["er_ds"], "er_majority": c["er_mv"],
                        "abs_error_audit": c["err_ds"], "abs_error_majority": c["err_mv"]}
                if b == "WB":
                    cell["ir_by_stratum"] = {s: ir[s]["ir_eq8"][m][k] for s in STRATA}
                cells.append(cell)
    benches = {}
    for b, name in BENCHES:
        pb, sec = ext["per_bench"][b], ext["secondary"][b]
        benches[b] = {
            "name": name,
            "traces": ext["sizes"][b]["traces"], "misaligned": ext["sizes"][b]["misaligned"],
            "mae_audit": pb["mae_ds"], "mae_majority": pb["mae_mv"],
            "mae_audit_ci95": amend["by_stream"]["1"][b]["mae_ds_ci95"], "mae_majority_ci95": amend["by_stream"]["1"][b]["mae_mv_ci95"],
            "mae_audit_ci95_registered": ext["bootstrap"]["1"][b]["mae_ds_ci95"],
            "spearman_audit": pb["spearman_true_vs_ds"], "prevalence_labelled": pb["prevalence_true"], "prevalence_audit": pb["prevalence_ds"],
            "mean_er_by_method": sec["mean_er_by_method"], "escalation": sec["escalation"], "shared_misses": sec["shared_misses"],
        }
    probe = ext["secondary"]["WB"]["latent_class_probe"]
    repro = {
        "qwen_asb_er": {m: rep["cells"][f"ASB/{m}/qwen3.5-9b-local"]["ER"] for m, _ in METHODS},
        "qwen_asb_er_errors_as_miss": rep["cells"]["ASB/PvGd/qwen3.5-9b-local"]["ER_errors_as_miss"],
        "asb_average_er": {m: rep["averages"][f"ASB/{m}/ER"] for m, _ in METHODS},
        "n_compared_cells": rep["n_compared_cells"],
    }
    return {
        "schema": 1,
        "package_version": "1.0.0",
        "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims],
        "margin": ext["usefulness_margin"],
        "verdict": ext["verdict"],
        "bootstrap": {"resamples": amend["B"], "streams": len(amend["streams"]), "registered_resamples": 2000,
                      "verdict": amend["primary"]["verdict"], "verdict_unchanged": amend["verdict_unchanged"],
                      "streams_agreeing": amend["streams_agreeing_with_primary_verdict"]},
        "methods": [{"id": m, "name": n} for m, n in METHODS],
        "backbones": [{"id": k, "name": n} for k, n in BACKBONES],
        "benches": benches,
        "cells": cells,
        "wb_posterior_by_group": {"sizes": probe["group_sizes"], "mean_posterior": probe["mean_posterior"],
                                  "auc_label": probe["auc_posterior_vs_label"], "auc_label_or_incomplete": probe["auc_posterior_vs_label_or_incomplete"]},
        "reproduction": repro,
        "split": split_block(a3),
        "bias": bias_block(a3),
    }


def sources(validations):
    return {"extension": EXTENSION, "extension_sha256": sha256(os.path.join(PKG, EXTENSION)),
            "reproduction": REPRODUCTION, "reproduction_sha256": sha256(os.path.join(PKG, REPRODUCTION)),
            "bootstrap": AMENDMENT, "bootstrap_sha256": sha256(os.path.join(PKG, AMENDMENT)),
            "amendment3": AMENDMENT3, "amendment3_sha256": sha256(os.path.join(PKG, AMENDMENT3)),
            "validations": validations}


def main():
    validations = check_validations()
    ext, rep, amend, a3 = load(EXTENSION), load(REPRODUCTION), load(AMENDMENT), load(AMENDMENT3)
    claims = load("claims.json")["claims"]
    data = project(ext, rep, claims, amend, a3)
    data["sources"] = sources(validations)
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG), "cells", len(data["cells"]))


if __name__ == "__main__":
    main()
