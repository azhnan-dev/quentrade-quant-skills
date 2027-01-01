"""Jalankan strategi Quentrade `on_bar(ctx)` pada data historis publik dengan komisi, slippage, funding dan likuidasi.

python backtest.py all
python backtest.py Trend-breakout-atr --pair ETH/USDT --timeframe 4h --start 2024-01 --end 2026-11 --leverage 3
python backtest.py path/strategi.py --bars candle.csv --funding funding.csv

Keluaran per strategi: <out>/<nama>.csv (siap dipakai validate.py) dan <out>/summary.json.
Hanya simulasi: tidak ada kode pengirim order.
"""
import argparse
import csv
import json
import pathlib
import statistics
import sys

import data_feed
import engine
import validate
from strategy_ctx import load_strategy


def strategy_dir():
    """Folder strategi repo, atau aset skill Python yang terpasang berdampingan."""
    for up in pathlib.Path(__file__).resolve().parents:
        for rel in ("strategy/python", "quentrade-quant-python/assets/strategies"):
            if (up / rel).is_dir():
                return up / rel
    return None


def resolve(name):
    base = strategy_dir()
    if name == "all":
        files = sorted(base.glob("*.py")) if base else []
        if not files:
            raise SystemExit("folder strategi tidak ditemukan; berikan path file .py")
        return files
    for p in (pathlib.Path(name), *([base / f"{name}.py"] if base else [])):
        if p.is_file():
            return [p]
    known = ", ".join(p.stem for p in sorted(base.glob("*.py"))) if base else "-"
    raise SystemExit(f"strategi '{name}' tidak ditemukan. Tersedia: {known}")


def summarize(result, capital, trials):
    trades, curve = result["trades"], result["equity"]
    peak, mdd = capital, 0.0
    for x in curve:
        peak = max(peak, x)
        mdd = max(mdd, 1 - x / peak)
    out = {
        "trades": len(trades),
        "net_return": curve[-1] / capital - 1,
        "max_drawdown_mtm": mdd,
        "liquidations": sum(t["why"] == "liquidation" for t in trades),
        **{f"total_{k}": sum(t[k] for t in trades) for k in ("gross", "fee", "slippage", "funding", "liquidation_fee", "pnl")},
    }
    try:
        out["validation"] = validate.report([t["ret"] for t in trades], trials)
    except (ValueError, statistics.StatisticsError) as e:
        out["validation"] = {"warnings": [f"statistik tidak dihitung: {e}"]}
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("strategy", help="nama di strategy/python, path file .py, atau 'all'")
    ap.add_argument("--pair", default="BTC/USDT")
    ap.add_argument("--timeframe", default="1h", choices=list(data_feed.TF_MS))
    ap.add_argument("--start", help="YYYY-MM (bawaan: 24 bulan sampai --end)")
    ap.add_argument("--end", help="YYYY-MM, termasuk (bawaan: arsip bulanan terakhir)")
    ap.add_argument("--market", default="futures", choices=["futures", "spot"])
    ap.add_argument("--fee-bps", type=float, default=5.0, help="komisi per sisi")
    ap.add_argument("--slippage-bps", type=float, default=2.0, help="slippage per sisi")
    ap.add_argument("--leverage", type=float, default=1.0)
    ap.add_argument("--size-pct", type=float, default=95.0, help="persen ekuitas sebagai margin")
    ap.add_argument("--mmr", type=float, default=0.005, help="maintenance margin rate; cek tier pair di bursa")
    ap.add_argument("--capital", type=float, default=1000.0)
    ap.add_argument("--no-funding", action="store_true", help="abaikan funding (hasil futures jadi bias)")
    ap.add_argument("--param", action="append", default=[], metavar="NAMA=ANGKA",
                    help="timpa konstanta strategi; boleh diulang, hanya untuk satu strategi")
    ap.add_argument("--trials", type=int, default=1, help="jumlah percobaan sebenarnya untuk Deflated Sharpe")
    ap.add_argument("--bars", help="CSV candle lokal, menggantikan unduhan")
    ap.add_argument("--funding", help="CSV funding lokal (time,rate)")
    ap.add_argument("--cache", default=str(data_feed.DEFAULT_CACHE))
    ap.add_argument("--out", default="backtest-results")
    a = ap.parse_args(argv)

    files = resolve(a.strategy)
    params = {}
    for item in a.param:
        key, _, val = item.partition("=")
        params[key] = float(val) if "." in val else int(val)
    if params and len(files) > 1:
        raise SystemExit("--param hanya untuk satu strategi")
    if a.bars:
        bars = data_feed.load_csv(a.bars)
        funding = data_feed.load_funding_csv(a.funding) if a.funding else []
        source = a.bars
        if len(bars) < 2:
            raise SystemExit("CSV candle minimal berisi 2 baris")
        step = min(y["time"] - x["time"] for x, y in zip(bars, bars[1:]))
    else:
        if a.funding:
            raise SystemExit("--funding hanya dipakai bersama --bars")
        end = a.end or data_feed.last_archived_month()
        y, m = map(int, end.split("-"))
        k = y * 12 + m - 1 - 23
        start = a.start or f"{k // 12}-{k % 12 + 1:02d}"
        bars, funding = data_feed.load_binance(a.pair, a.timeframe, start, end, a.market, a.cache)
        source = f"data.binance.vision {a.market} {a.pair} {a.timeframe} {start}..{end}"
        step = data_feed.TF_MS[a.timeframe]
    if a.market == "futures" and not funding and not a.no_funding:
        raise SystemExit("futures butuh data funding: beri --funding, atau --no-funding bila sengaja diabaikan")
    warnings = data_feed.check(bars, funding, step, a.market)
    if a.no_funding or a.market == "spot":
        funding = []
    if a.no_funding and a.market == "futures":
        warnings = [w for w in warnings if "funding" not in w] + ["funding sengaja diabaikan"]

    costs = {"fee": a.fee_bps / 1e4, "slippage": a.slippage_bps / 1e4, "leverage": a.leverage,
             "size_pct": a.size_pct / 100, "mmr": a.mmr, "capital": a.capital, "market": a.market}
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    summary = {"source": source, "bars": len(bars), "first_bar_ms": bars[0]["time"], "last_bar_ms": bars[-1]["time"],
               "funding_events": len(funding), "costs": costs, "data_warnings": warnings, "params": params, "strategies": {}}
    print(f"{source} | {len(bars)} candle | {len(funding)} funding | {json.dumps(costs)}")
    for w in warnings:
        print(f"PERINGATAN data: {w}")
    print(f"{'strategi':30}{'trade':>6}{'bersih%':>9}{'MDD%':>7}{'fee':>9}{'slip':>9}{'funding':>9}{'likuid':>7}{'PSR':>6}{'DSR':>6}")
    for path in files:
        on_bar, notes = load_strategy(path, params)
        result = engine.run_strategy(bars, on_bar, funding=funding, **costs)
        s = summarize(result, a.capital, a.trials)
        s["notes"] = notes
        summary["strategies"][path.stem] = s
        with open(out / f"{path.stem}.csv", "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=["entry_i", "exit_i", "entry_time", "exit_time", "side", "qty", "entry", "exit",
                                              "why", "gross", "slippage", "fee", "funding", "liquidation_fee", "pnl", "ret", "equity"])
            w.writeheader()
            w.writerows(result["trades"])
        v = s["validation"]
        num = lambda x: "-" if x is None else f"{x:.2f}"
        print(f"{path.stem:30}{s['trades']:>6}{100 * s['net_return']:>9.1f}{100 * s['max_drawdown_mtm']:>7.1f}"
              f"{s['total_fee']:>9.1f}{s['total_slippage']:>9.1f}{s['total_funding']:>9.1f}{s['liquidations']:>7}"
              f"{num(v.get('psr_vs_zero')):>6}{num(v.get('deflated_sharpe')):>6}")
        for n in notes + v["warnings"]:
            print(f"    - {n}")
    (out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(f"Hasil: {out}/")
    return summary


if __name__ == "__main__":
    sys.dont_write_bytecode = True
    main()
