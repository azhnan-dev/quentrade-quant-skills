"""Uji evaluate.py dengan trade BUATAN; angkanya bukan hasil strategi."""
import numpy as np
import pandas as pd

import evaluate as ev


def fake(mu, slip2_mu=None, seed=1):
    rng = np.random.default_rng(seed)
    entry = pd.date_range("2021-01-01", "2026-11-28", freq="3D", tz="UTC")
    rows = []
    for ps, sm, m in [("base", 1, mu), ("base", 2, mu if slip2_mu is None else slip2_mu), ("X+20%", 1, mu)]:
        for p in ev.PAIRS:
            rows.append(pd.DataFrame({"param_set": ps, "slip_mult": sm, "pair": p, "entry_ts": entry,
                                      "exit_ts": entry + pd.Timedelta("5h"),
                                      "ret": m + rng.normal(0, 0.01, len(entry))}))
    return pd.concat(rows)


def test_verdicts():
    assert ev.evaluate(fake(0.006), 50)["verdict"] == "LOLOS"
    assert ev.evaluate(fake(-0.006), 50)["verdict"] == "GAGAL"
    assert ev.evaluate(fake(0.006, slip2_mu=-0.006), 50)["verdict"] == "GAGAL"


def test_missing_neighbors_cannot_pass():
    t = fake(0.006)
    assert ev.evaluate(t[t.param_set == "base"], 50)["verdict"] == "BELUM TERBUKTI"


def test_boundary_trade_dropped():
    d = pd.DataFrame({"entry_ts": [ev.ts("2024-12-31T23:00")], "exit_ts": [ev.ts("2025-01-01T02:00")], "ret": [1.0]})
    assert len(ev.within(d, ev.IS)) == len(ev.within(d, ev.OOS)) == 0


def test_folds_cover_range():
    f = ev.folds()
    assert f[0][0] == ev.WF[0] and f[-1][1] == ev.WF[1]
    assert all(a[1] == b[0] for a, b in zip(f, f[1:]))
