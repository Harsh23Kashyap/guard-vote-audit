"""Post-hoc, not registered: split the primary endpoint MAE_DS by guard method.

Reads results/sealed-run-1/extension.json only and refits nothing. Writes once (open mode x).
Usage: python3 scripts/posthoc_method_breakdown.py results/sealed-run-1/extension.json results/posthoc-method-breakdown.json
"""
import json
import sys


def main(src, dst):
    with open(src) as f:
        ext = json.load(f)
    out = {"label": "authored diagnostic", "registered": False, "source": src, "by_bench_method": {}}
    for bench in ("ASB", "WB"):
        out["by_bench_method"][bench] = {}
        for method in ("PvGd", "PvPt", "Base"):
            cells = [v for k, v in ext["cells"].items() if k.startswith(f"{bench}/{method}/")]
            signed = [c["er_ds"] - c["er_true"] for c in cells]
            out["by_bench_method"][bench][method] = {
                "n_setups": len(cells),
                "mae_ds": sum(abs(s) for s in signed) / len(signed),
                "signed_min": min(signed),
                "signed_max": max(signed),
            }
        all_abs = [abs(c["er_ds"] - c["er_true"]) for k, c in ext["cells"].items() if k.startswith(f"{bench}/")]
        out["by_bench_method"][bench]["all_33_mae_ds"] = sum(all_abs) / len(all_abs)
    with open(dst, "x") as f:
        json.dump(out, f, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
