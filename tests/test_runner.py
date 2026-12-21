import json
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))

import common  # noqa: E402
import run_sealed  # noqa: E402
from prt.integrity import seal  # noqa: E402


@pytest.fixture
def fake_pkg(tmp_path, monkeypatch):
    (tmp_path / "PROTOCOL.md").write_text("protocol\n")
    (tmp_path / "results").mkdir()
    monkeypatch.setattr(common, "PKG", str(tmp_path))
    return tmp_path


def test_refuses_without_seal(fake_pkg):
    assert run_sealed.main("run-a") == 2
    assert not (fake_pkg / "results" / "run-a").exists()


def test_refuses_when_a_sealed_file_changed(fake_pkg):
    seal(str(fake_pkg), ["PROTOCOL.md"])
    (fake_pkg / "PROTOCOL.md").write_text("edited after the seal\n")
    assert run_sealed.main("run-b") == 2
    assert not (fake_pkg / "results" / "run-b").exists()


def test_refuses_to_overwrite_an_existing_run(fake_pkg):
    seal(str(fake_pkg), ["PROTOCOL.md"])
    (fake_pkg / "results" / "run-c").mkdir()
    with pytest.raises(FileExistsError):
        run_sealed.main("run-c")


def test_seal_refuses_to_be_replaced(fake_pkg):
    seal(str(fake_pkg), ["PROTOCOL.md"])
    with pytest.raises(FileExistsError):
        seal(str(fake_pkg), ["PROTOCOL.md"])
    assert "PROTOCOL.md" in json.load(open(fake_pkg / "results" / "freeze.json"))["files"]


def test_parse_tex_reads_the_released_tables():
    path = os.path.join(common.DATA_ROOT, "result_analysis_notebooks", "rq1_table.tex")
    if not os.path.exists(path):
        pytest.skip("released tables not extracted")
    rep = run_sealed.parse_tex(path)
    assert len(rep) == 11
    q = rep["qwen3.5-9b-local"]["ASB"]
    assert (q["PvGd"], q["PvPt"], q["Base"]) == (0.042, 0.339, 0.578)
    assert q["PvGd vs Base"] == {"delta": -0.533, "p": "<0.001", "holm_sig": True}


def test_extension_runs_end_to_end_on_synthetic_votes(monkeypatch):
    import numpy as np
    from latent import setups_all

    rng = np.random.default_rng(5)
    data = {}
    for bench, n in (("ASB", 80), ("WB", 120)):
        ids = np.arange(n) + (0 if bench == "ASB" else 1000)
        y = (rng.random(n) < 0.5).astype(int)
        preds = {}
        for s in setups_all():
            sens, spec = rng.uniform(0.5, 0.99), rng.uniform(0.6, 0.95)
            flags = rng.random((n, 5)) < np.where(y == 1, sens, 1 - spec)[:, None]
            preds[s] = np.where(flags, 0.0, 1.0)
        data[bench] = (ids, y, preds)
    monkeypatch.setattr(run_sealed, "BOOT_B", 5)
    monkeypatch.setattr(run_sealed, "BOOT_SEEDS", (1,))
    monkeypatch.setattr(run_sealed, "wb_incomplete", lambda ids: np.zeros(len(ids), dtype=int))
    ext = run_sealed.extension(data, lambda rec: None)
    assert set(ext["per_bench"]) == {"ASB", "WB"}
    assert ext["verdict"]
    assert len(ext["cells"]) == 66
    assert ext["bootstrap"][1]["pooled"]["mae_ds_ci95"][0] <= ext["bootstrap"][1]["pooled"]["mae_ds_ci95"][1]


def test_reproduce_runs_on_synthetic_predictions(monkeypatch):
    import numpy as np
    from latent import setups_all

    if not os.path.exists(os.path.join(common.DATA_ROOT, "result_analysis_notebooks", "rq2_table.tex")):
        pytest.skip("released tables not extracted")
    rng = np.random.default_rng(6)
    data = {}
    for bench, n in (("ASB", 40), ("WB", 60)):
        y = (rng.random(n) < 0.5).astype(int)
        preds = {s: rng.integers(0, 2, (n, 5)).astype(float) for s in setups_all()}
        data[bench] = (np.arange(n), y, preds)
    monkeypatch.setattr(run_sealed, "permutation_p", lambda d, alt: 0.5)
    rep = run_sealed.reproduce(data, lambda rec: None)
    assert len(rep["cells"]) == 66 and len(rep["tests"]) == 132
    assert rep["mismatches"]
