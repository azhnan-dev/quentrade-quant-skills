"""Terapkan kriteria PRAREGISTRASI.md pada CSV trade dari simulator mana pun.

python evaluate.py trades.csv --trials N [--variant perbaikan] [--tf 1h]
Kolom: strategy,variant,tf,param_set,slip_mult,pair,entry_ts,exit_ts,ret
  param_set : "base" atau nama tetangga, mis. "ADX_MIN+20%"
  slip_mult : 1 atau 2
  *_ts      : ISO-8601 UTC; ret : return bersih (fee, slippage, funding), 0.01 = 1%
"""
import argparse
import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "packages/quentrade-quant-backtesting/skill/scripts"))
import validate  # noqa: E402

PAIRS = ["BTCUSDT", "ETHUSDT", "SOLUSDT", "BNBUSDT", "XRPUSDT"]


def ts(s):
    return pd.Timestamp(s, tz="UTC")


IS = (ts("2021-01-01"), ts("2025-01-01"))
OOS = (ts("2025-01-01"), ts("2026-12-01"))
WF = (ts("2022-01-01"), ts("2026-12-01"))


def within(d, period):
    """Buang trade yang menyeberangi batas periode (embargo)."""
    return d[(d.entry_ts >= period[0]) & (d.exit_ts < period[1])]


def mean(d):
    return float(d.ret.mean()) if len(d) else None


def positive(x):
    return x is not None and x > 0


def folds():
    edges = list(pd.date_range(WF[0], WF[1], freq="3MS"))
    if edges[-1] < WF[1]:
        edges.append(WF[1])
    return list(zip(edges, edges[1:]))


def daily_returns(d, period):
    """Return harian portofolio bobot sama; trade dibukukan pada hari tutup."""
    days = pd.date_range(period[0], period[1], freq="D", inclusive="left")
    by_day = d.groupby(d.exit_ts.dt.floor("D")).ret.sum() / len(PAIRS)
    return by_day.reindex(days, fill_value=0.0).tolist()


def evaluate(t, trials):
    base = t[t.param_set == "base"]
    one, two = base[base.slip_mult == 1], base[base.slip_mult == 2]
    is_, oos, oos2 = within(one, IS), within(one, OOS), within(two, OOS)
    fold_means = [mean(within(one, f)) for f in folds()]
    pair_means = {p: mean(oos[oos.pair == p]) for p in PAIRS}
    near = t[(t.param_set != "base") & (t.slip_mult == 1)]
    near_means = {k: mean(within(g, IS)) for k, g in near.groupby("param_set")}
    wf_share = sum(map(positive, fold_means)) / len(fold_means)
    near_share = sum(map(positive, near_means.values())) / len(near_means) if near_means else None
    try:
        r = daily_returns(oos, OOS)
        dsr = validate.psr(r, validate.expected_max_sharpe(trials, (len(r) - 1) ** -0.5))
        mdd = validate.max_drawdown(r)
    except ValueError:
        dsr = mdd = None
    k = {
        "K1": positive(mean(is_)),
        "K2": positive(mean(oos)),
        "K3": positive(mean(oos2)),
        "K4": len(oos) >= 100,
        "K5": wf_share >= 0.6,
        "K6": sum(map(positive, pair_means.values())) >= 3,
        "K7": None if near_share is None else near_share >= 0.7,
        "K8": None if dsr is None else dsr >= 0.95,
    }
    if not (k["K1"] and k["K2"] and k["K3"]):
        verdict = "GAGAL"
    else:
        verdict = "LOLOS" if all(k.values()) else "BELUM TERBUKTI"
    return {
        "verdict": verdict, "criteria": k,
        "is_trades": len(is_), "is_exp": mean(is_),
        "oos_trades": len(oos), "oos_exp": mean(oos), "oos_exp_slip2x": mean(oos2),
        "oos_winrate": float((oos.ret > 0).mean()) if len(oos) else None,
        "wf_positive_share": wf_share, "pair_exp": pair_means,
        "neighbor_positive_share": near_share, "neighbor_exp": near_means,
        "deflated_sharpe_daily": dsr, "oos_mdd_daily": mdd, "trials": trials,
    }


def load(path):
    t = pd.read_csv(path)
    for c in ("entry_ts", "exit_ts"):
        t[c] = pd.to_datetime(t[c], utc=True, format="ISO8601")
    unknown = set(t.pair) - set(PAIRS)
    if unknown or t.ret.isna().any():
        raise ValueError(f"pair tak dikenal {unknown} atau ret kosong")
    return t


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("csv")
    ap.add_argument("--trials", type=int, required=True)
    ap.add_argument("--variant", default="perbaikan")
    ap.add_argument("--tf", default="1h")
    a = ap.parse_args()
    t = load(a.csv)
    t = t[(t.variant == a.variant) & (t.tf == a.tf)]
    print(json.dumps({s: evaluate(g, a.trials) for s, g in t.groupby("strategy")}, indent=2))
