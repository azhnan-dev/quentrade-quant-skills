"""Jalankan seluruh konfigurasi PRAREGISTRASI.md dan tulis CSV trade untuk evaluate.py.

python run_screen.py --sim ROOT_SIMULATOR --fixed ROOT_PERBAIKAN --orig ROOT_ASLI --data DIR --out trades.csv.gz
ROOT_* adalah checkout repo (mis. git worktree) pada commit yang sesuai. Tidak ada jaringan dan tidak ada order.
"""
import argparse
import sys
from multiprocessing import Pool
from pathlib import Path

import pandas as pd

from evaluate import IS, PAIRS

# daftar ini harus sama dengan tabel K7 di PRAREGISTRASI.md
NEIGHBORS = {
    "Trend-breakout-atr": dict(ADX_MIN=20.0, DONCH_LEN=20, CMF_THRESH=0.05, TRAIL_MULT=2.0, TP_R=3.5),
    "Volatility-squeeze-momentum": dict(EMA_BIAS_LEN=50, BB_LEN=20, KC_MULT=1.5, SL_MULT=1.8, TP_R=3.0),
    "Vwap-rsi-mean-reversion": dict(CHOP_MIN=45.0, VWAP_LEN=24, BAND_MULT=1.5, SL_MULT=2.0, MAX_BARS=12),
    "Ichimoku-supertrend-flow": dict(KIJUN_LEN=26, SENKOU_LEN=52, ST_PERIOD=10, ST_MULT=3.0, SL_MULT=2.5),
    "Ema-adx-chop-regime": dict(FAST_LEN=21, SLOW_LEN=55, ADX_MIN=22.0, VOL_MULT=1.1, SL_MULT=1.5, TP_R=2.5),
}
FEE, SLIP = 0.0005, 0.0002
A = None


def configs():
    """(strategi, varian, tf, param_set, override, kelipatan_slippage)"""
    out = []
    for s, params in NEIGHBORS.items():
        out += [(s, v, tf, "base", {}, m) for v in ("perbaikan", "asli") for tf in ("1h", "4h") for m in (1, 2)]
        for k, x in params.items():
            for f in (0.8, 1.2):
                y = round(x * f) if isinstance(x, int) else x * f
                out.append((s, "perbaikan", "1h", f"{k}{f - 1:+.0%}", {k: y}, 1))
    return out


def init(a):
    global A
    A = a
    sys.path.insert(0, str(Path(a.sim) / "packages/quentrade-quant-backtesting/skill/scripts"))


def job(x):
    (s, v, tf, ps, override, m), pair = x
    import data_feed
    import engine
    import strategy_ctx
    d = Path(A.data)
    bars = data_feed.load_csv(d / f"{pair}-{tf}.csv.gz")
    funding = list(data_feed.load_funding_csv(d / f"{pair}-funding.csv.gz"))
    if ps != "base":  # tetangga hanya melihat IS
        end = IS[1].value // 10 ** 6
        bars = [b for b in bars if b["time"] < end]
        funding = [f for f in funding if f[0] < end]
    root = Path(A.fixed if v == "perbaikan" else A.orig)
    on_bar, _ = strategy_ctx.load_strategy(root / "strategy/python" / f"{s}.py", override)
    res = engine.run_strategy(bars, on_bar, fee=FEE, slippage=SLIP * m, funding=funding, size_pct=1.0, leverage=1)
    return [dict(strategy=s, variant=v, tf=tf, param_set=ps, slip_mult=m, pair=pair,
                 entry_ts=pd.Timestamp(t["entry_time"], unit="ms", tz="UTC").isoformat(),
                 exit_ts=pd.Timestamp(t["exit_time"], unit="ms", tz="UTC").isoformat(),
                 ret=t["ret"], side=t["side"], why=t["why"],
                 gross=t["gross"] * t["ret"] / t["pnl"], funding=t["funding"] * t["ret"] / t["pnl"])
            for t in res["trades"] if t["why"] != "end"]  # posisi yang belum selesai bukan trade


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    for k in ("sim", "fixed", "orig", "data", "out"):
        ap.add_argument(f"--{k}", required=True)
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--dry", action="store_true", help="hanya konfigurasi dasar BTC 4h")
    a = ap.parse_args()
    cfg = configs()
    jobs = [(c, p) for c in cfg for p in PAIRS]
    if a.dry:
        jobs = [(c, p) for c, p in jobs if p == "BTCUSDT" and c[2] == "4h"]
    print("konfigurasi (trials):", len(cfg), "| simulasi:", len(jobs))
    with Pool(a.jobs, init, (a,)) as pool:
        rows = [r for rs in pool.imap_unordered(job, jobs) for r in rs]
    t = pd.DataFrame(rows).sort_values(["strategy", "variant", "tf", "param_set", "slip_mult", "pair", "entry_ts"])
    t.to_csv(a.out, index=False)
    print("trade:", len(t))
