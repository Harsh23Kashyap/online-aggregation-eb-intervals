import math
import os
import sys

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
import oagg  # noqa: E402


def test_group_sizes_match_paper():
    s = oagg.group_sizes()
    assert s.sum() == 1_547_606 and s.size == 16
    assert s[oagg.GROUP_L] == 925_596 and s[oagg.GROUP_S] == 15_619


def test_hoeffding_matches_equation_1():
    for n in (1, 10, 15_619):
        expected = 4.0 * math.sqrt(math.log(2 / 0.05) / (2 * n))
        assert abs(float(oagg.hoeffding_halfwidth(n)) - expected) < 1e-12
    assert oagg.hoeffding_n_for(0.05) == 11_805
    assert float(oagg.hoeffding_halfwidth(11_805)) <= 0.05 < float(oagg.hoeffding_halfwidth(11_804))


def test_stride_counts_water_fill():
    sizes = oagg.group_sizes()
    for n in (0, 17, 16_000, 249_904, 250_000, 1_000_000, 1_547_606):
        c = oagg.stride_counts(sizes, n)
        assert c.sum() == n and (c <= sizes).all()
    assert oagg.stride_counts(sizes, 16_000)[oagg.GROUP_S] == 1_000
    assert oagg.stride_counts(sizes, 249_904)[oagg.GROUP_S] == 15_619


def test_running_variance_and_intervals():
    x = np.array([1.0, 3.0, 2.0, 4.0])
    mean, var = oagg.running_mean_var(x)
    assert np.allclose(mean, [1, 2, 2, 2.5]) and np.isclose(var[-1], np.var(x, ddof=1))
    assert np.isclose(oagg.clt_halfwidth(var[-1], 4), oagg.Z_95 * math.sqrt(var[-1] / 4))
    lt = math.log(4 / 0.05)
    assert np.isclose(oagg.eb_halfwidth(var[-1], 4), math.sqrt(2 * var[-1] * lt / 4) + 7 * 4 * lt / 9)


def test_eb_beats_hoeffding_only_at_low_variance():
    n = 5_000
    assert oagg.eb_halfwidth(0.36, n) < oagg.hoeffding_halfwidth(n)
    assert oagg.eb_halfwidth(4.0, n) > oagg.hoeffding_halfwidth(n)


def _runner():
    sys.path.insert(0, os.path.join(PKG, "scripts"))
    import run_primary
    return run_primary


def test_primary_runner_refuses_on_seal_problem(monkeypatch, tmp_path):
    rp = _runner()
    monkeypatch.setattr(rp, "PKG", str(tmp_path))
    monkeypatch.setattr(rp.integrity, "check_seal", lambda pkg: ["changed: PROTOCOL.md"])
    try:
        rp.main()
        raise AssertionError("runner did not stop")
    except SystemExit as exc:
        assert "seal check failed" in str(exc)
    assert not (tmp_path / "results").exists()


def test_primary_runner_refuses_to_overwrite(monkeypatch, tmp_path):
    rp = _runner()
    (tmp_path / "results" / "primary").mkdir(parents=True)
    (tmp_path / "results" / "primary" / "results.json").write_text("{}")
    monkeypatch.setattr(rp, "PKG", str(tmp_path))
    monkeypatch.setattr(rp.integrity, "check_seal", lambda pkg: [])
    try:
        rp.main()
        raise AssertionError("runner did not stop")
    except SystemExit as exc:
        assert "refusing to overwrite" in str(exc)
    assert (tmp_path / "results" / "primary" / "results.json").read_text() == "{}"
