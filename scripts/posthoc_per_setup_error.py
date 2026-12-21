"""Post-hoc, not registered: per-setup spread behind the primary endpoint MAE_DS.

Reports the largest per-setup |estimated ER minus labelled ER| and how many of the 33 setups
per benchmark exceed the 0.05 usefulness margin. Reads results/sealed-run-1/extension.json only
and refits nothing. Writes once (open mode x).
Usage: python3 scripts/posthoc_per_setup_error.py results/sealed-run-1/extension.json results/posthoc-per-setup-error.json
"""
import json
import sys


def main(src, dst):
    with open(src) as f:
        ext = json.load(f)
    margin = ext["usefulness_margin"]
    out = {"label": "authored diagnostic", "registered": False, "source": src, "margin": margin, "by_bench": {}}
    for bench in ("ASB", "WB"):
        errs = {k: abs(v["er_ds"] - v["er_true"]) for k, v in ext["cells"].items() if k.startswith(f"{bench}/")}
        worst = max(errs, key=errs.get)
        out["by_bench"][bench] = {
            "n_setups": len(errs),
            "mae_ds": sum(errs.values()) / len(errs),
            "max_abs_error": errs[worst],
            "max_abs_error_setup": worst,
            "n_above_margin": sum(e > margin for e in errs.values()),
            "n_above_margin_by_method": {m: sum(e > margin for k, e in errs.items() if k.split("/")[1] == m)
                                         for m in ("PvGd", "PvPt", "Base")},
        }
    with open(dst, "x") as f:
        json.dump(out, f, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
