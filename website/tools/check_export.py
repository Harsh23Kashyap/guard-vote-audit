"""Check an audit record downloaded from the study site.

Usage, from the package folder: python3 website/tools/check_export.py <record.json>

Accepts the record only when its data hash names the shipped data file, every claim id exists, and every
setup's three error rates and its audit error equal the sealed run's values in results/sealed-run-1/extension.json.
A WorkBench record also carries each setup's IR by task-success group, checked against results/amendment-3/amendment3.json.
"""
import json
import hashlib
import math
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DATA_FILES = ["website/dist/data.json", "website/public/data.json"]
FIELDS = {"er_labelled": "er_true", "er_audit": "er_ds", "er_majority": "er_mv", "abs_error_audit": "err_ds"}
SPLIT_SOURCE = "results/amendment-3/amendment3.json"
STRATA = ("all", "S0", "S1")


def main(path):
    def reject_constant(value):
        raise ValueError(f"non-finite JSON value: {value}")

    with open(path) as stream:
        rec = json.load(stream, parse_constant=reject_constant)
    if not isinstance(rec, dict):
        return ["audit record must be a JSON object"]
    if type(rec.get("schema")) is not int:
        return ["schema must be an integer"]
    if not isinstance(rec.get("benchmark"), str):
        return ["benchmark must be a string"]
    ids = rec.get("claim_ids")
    if not isinstance(ids, list) or any(not isinstance(v, str) for v in ids):
        return ["claim_ids must be a list of strings"]
    setups = rec.get("setups")
    if not isinstance(setups, list) or any(
        not isinstance(s, dict) or not isinstance(s.get("id"), str)
        for s in setups
    ):
        return ["setups must be a list of objects with string IDs"]
    for setup in setups:
        for field in FIELDS:
            value = setup.get(field)
            if type(value) not in (int, float) or not 0 <= value <= 1 or not math.isfinite(value):
                return [f"{field} must be a finite number from zero to one"]
        if rec["benchmark"] == "WB":
            split = setup.get("ir_by_stratum")
            if not isinstance(split, dict) or any(
                type(split.get(k)) not in (int, float) or not 0 <= split[k] <= 1 or not math.isfinite(split[k])
                for k in STRATA
            ):
                return ["WorkBench IR values must be a numeric object with rates from zero to one"]
    problems = []
    for key in ("schema", "package_version", "data_sha256", "claim_ids", "exported_at", "kind", "benchmark", "setups", "source"):
        if key not in rec:
            problems.append(f"missing field {key}")
    if problems:
        return problems
    if rec["schema"] != 1 or rec["kind"] != "guard-setup-audit":
        problems.append("unknown schema or kind")
    shipped = [json.load(open(os.path.join(PKG, f))) for f in DATA_FILES if os.path.exists(os.path.join(PKG, f))]
    if not shipped:
        return ["no shipped data.json to compare against"]
    if rec["data_sha256"] not in {d["data_sha256"] for d in shipped}:
        problems.append("data_sha256 does not match the shipped data.json")
    data = shipped[0]
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("shipped data.json does not match its own data_sha256")
    if rec["package_version"] != data["package_version"] or rec["data_sha256"] != data["data_sha256"]:
        problems.append("package version or data hash differs from the current site")
    required = {"ASB": {"C5", "C9"}, "WB": {"C6", "C13", "C14", "C23", "C24", "C25"}}
    if rec["benchmark"] not in required:
        return problems + ["unknown benchmark"]
    ids = rec["claim_ids"]
    if set(ids) != required[rec["benchmark"]] or len(ids) != len(required[rec["benchmark"]]):
        problems.append("evidence claims do not match this benchmark")
    if len({s.get("id") for s in rec["setups"]}) != len(rec["setups"]):
        problems.append("setups must be distinct")
    claim_ids = {c["id"] for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems += [f"unknown claim id {c}" for c in rec["claim_ids"] if c not in claim_ids]
    expected_source = data["sources"]["extension"]
    if rec["source"] != expected_source:
        problems.append("source differs from the pinned extension")
    source_bytes = open(os.path.join(PKG, expected_source), "rb").read()
    if hashlib.sha256(source_bytes).hexdigest() != data["sources"]["extension_sha256"]:
        problems.append("extension bytes differ from their pinned digest")
    ext = json.loads(source_bytes)
    split = None
    if rec["benchmark"] == "WB":
        if rec.get("split_source") != SPLIT_SOURCE:
            problems.append(f"a WorkBench record names split_source {SPLIT_SOURCE}")
        else:
            split = json.load(open(os.path.join(PKG, SPLIT_SOURCE)))["part_a_stratified_workbench_ir"]["strata"]
    if not 1 <= len(rec["setups"]) <= 2:
        problems.append("a record holds one or two setups")
    for s in rec["setups"]:
        cell = ext["cells"].get(s.get("id", ""))
        if cell is None:
            problems.append(f"setup {s.get('id')} is not in {rec['source']}")
            continue
        if not s["id"].startswith(rec["benchmark"] + "/"):
            problems.append(f"setup {s['id']} is not on benchmark {rec['benchmark']}")
        parts = s["id"].split("/")
        if len(parts) != 3 or s.get("method") != parts[1] or s.get("backbone") != parts[2]:
            problems.append("setup method or backbone metadata differs from its identity")
        for mine, theirs in FIELDS.items():
            if s.get(mine) != cell[theirs]:
                problems.append(f"{s['id']} {mine} {s.get(mine)!r} differs from the sealed run {cell[theirs]!r}")
        if abs(abs(s["er_audit"] - s["er_labelled"]) - s["abs_error_audit"]) > 1e-12:
            problems.append(f"{s['id']} abs_error_audit is not |er_audit - er_labelled|")
        if split is not None:
            _, method, backbone = s["id"].split("/")
            got = s.get("ir_by_stratum", {})
            for st in STRATA:
                if got.get(st) != split[st]["ir_eq8"][method][backbone]:
                    problems.append(f"{s['id']} ir_by_stratum {st} {got.get(st)!r} differs from {SPLIT_SOURCE}")
    return problems


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    try:
        found = main(sys.argv[1])
    except (OSError, ValueError, KeyError, TypeError, OverflowError) as exc:
        found = [str(exc)]
    for p in found:
        print("FAIL", p)
    print("export check", "FAIL" if found else "PASS")
    sys.exit(1 if found else 0)
