"""Tes simulator strategi: biaya, funding, likuidasi, anti look-ahead, pemuat data. Tanpa jaringan."""
import contextlib
import hashlib
import io
import json
import math
import pathlib
import random
import sys
import tempfile
import zipfile

root = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "packages/quentrade-quant-backtesting/skill/scripts"))
sys.dont_write_bytecode = True

import backtest
import data_feed
import engine
from strategy_ctx import StrategyCtx, load_strategy

H = 3_600_000


def near(a, b, tol=1e-9):
    assert abs(a - b) <= tol, (a, b)


def raises(fn, kind=ValueError):
    try:
        fn()
    except kind:
        return True
    return False


def bar(i, o, h=None, l=None, c=None, **kw):
    c = o if c is None else c
    return dict(time=i * H, open=o, high=max(o, c) if h is None else h, low=min(o, c) if l is None else l,
                close=c, volume=1.0, **kw)


def script(actions):
    """on_bar yang memanggil aksi pada bar tertentu: {bar_index: ("enter_long", ...)}."""
    def on_bar(ctx):
        for name in actions.get(ctx.bar_index(), ()):
            getattr(ctx, name)()
    return on_bar


def run(bars, actions, **kw):
    kw = {"fee": 0, "slippage": 0, "size_pct": 0.5, **kw}
    return engine.run_strategy(bars, script(actions), **kw)


flat = [bar(i, 100) for i in range(6)]
trip = {0: ("enter_long",), 3: ("exit_long",)}
trip_s = {0: ("enter_short",), 3: ("exit_short",)}

# sinyal di close bar 0 diisi di open bar 1, keluar di open bar 4
move = [bar(0, 100), bar(1, 100), bar(2, 100), bar(3, 100), bar(4, 110), bar(5, 110)]
t = run(move, trip)["trades"][0]
assert (t["entry_i"], t["exit_i"], t["why"], t["entry"], t["exit"]) == (1, 4, "signal", 100, 110)
near(t["pnl"], 50)            # notional 500 x 10%
near(t["ret"], 0.05)
near(run(move, trip_s)["trades"][0]["pnl"], -50)

# komisi: 10 bps x notional di tiap sisi, memakai notional saat exit
t = run(move, trip, fee=0.001)["trades"][0]
near(t["fee"], 0.001 * 500 + 0.001 * 550)
near(t["pnl"], 50 - 1.05)

# slippage selalu merugikan di kedua sisi, untuk long maupun short
t = run(flat, trip, slippage=0.01)["trades"][0]
near(t["entry"], 101), near(t["exit"], 99)
near(t["pnl"], 500 / 101 * -2), near(t["slippage"], 500 / 101 * 2)
t = run(flat, trip_s, slippage=0.01)["trades"][0]
near(t["entry"], 99), near(t["exit"], 101)
near(t["pnl"], 500 / 99 * -2)

# funding: rate positif dibayar long, diterima short; dinilai dengan mark price
fund = [(2 * H, 0.001)]
near(run(flat, trip, funding=fund)["trades"][0]["funding"], -0.5)
near(run(flat, trip_s, funding=fund)["trades"][0]["funding"], 0.5)
near(run(flat, trip, funding=[(2 * H, -0.001)])["trades"][0]["pnl"], 0.5)
marked = [dict(b, mark_open=200, mark_high=200, mark_low=200) for b in flat]
near(run(marked, trip, funding=fund)["trades"][0]["funding"], -1.0)
# tepat di waktu entry tidak kena; tepat di waktu exit kena; di tengah bar kena; sebelum/sesudah posisi tidak
near(run(flat, trip, funding=[(0, 0.01), (1 * H, 0.01), (5 * H, 0.01)])["trades"][0]["funding"], 0)
near(run(flat, trip, funding=[(4 * H, 0.001)])["trades"][0]["funding"], -0.5)
near(run(flat, trip, funding=[(2 * H + 60_000, 0.001), (2 * H + 120_000, 0.001)])["trades"][0]["funding"], -1.0)
# funding berskala dengan leverage
near(run(flat, trip, funding=fund, leverage=4)["trades"][0]["funding"], -2.0)

# harga likuidasi: margin + PnL = mmr x notional
px = engine.liquidation_price(1, 100, 10, 100, 0.005)
near(100 + 10 * (px - 100), 0.005 * 10 * px)
px = engine.liquidation_price(-1, 100, 10, 100, 0.005)
near(100 - 10 * (px - 100), 0.005 * 10 * px)
assert engine.liquidation_price(1, 100, 1, 100, 0.005) is None  # long 1x tidak bisa terlikuidasi

# likuidasi intrabar 10x: seluruh margin 500 hilang, tidak lebih, walau close pulih
dip = [bar(0, 100), bar(1, 100), bar(2, 100, l=85), bar(3, 100), bar(4, 100), bar(5, 100)]
r = run(dip, trip, leverage=10)
t = r["trades"][0]
assert t["why"] == "liquidation" and t["exit_i"] == 2 and len(r["trades"]) == 1
near(t["pnl"], -500), near(r["equity"][-1], 500)
near(run(dip, trip, leverage=10, fee=0.001)["trades"][0]["pnl"], -505)  # plus fee entry saja
assert run(dip, trip, leverage=3)["trades"][0]["why"] == "signal"
spike = [bar(0, 100), bar(1, 100), bar(2, 100, h=115), bar(3, 100), bar(4, 100), bar(5, 100)]
assert run(spike, trip_s, leverage=10)["trades"][0]["why"] == "liquidation"
# mark price yang menentukan, bukan sumbu harga transaksi
calm = [dict(b, mark_open=100, mark_high=100, mark_low=100) for b in dip]
assert run(calm, trip, leverage=10)["trades"][0]["why"] == "signal"
# gap di open dilikuidasi sebelum order exit terisi; rugi dibatasi margin
gap = [bar(0, 100), bar(1, 100), bar(2, 100), bar(3, 100), bar(4, 50), bar(5, 50)]
t = run(gap, trip, leverage=10)["trades"][0]
assert t["why"] == "liquidation" and t["exit_i"] == 4
near(t["pnl"], -500)
# funding menggerus margin: tanpa funding selamat, dengan funding terlikuidasi
near_liq = [bar(0, 100), bar(1, 100), bar(2, 100, l=91), bar(3, 100), bar(4, 100), bar(5, 100)]
assert run(near_liq, trip, leverage=10)["trades"][0]["why"] == "signal"
t = run(near_liq, trip, leverage=10, funding=[(2 * H, 0.02)])["trades"][0]
assert t["why"] == "liquidation"
near(t["pnl"], -500)
# kredit funding di tengah bar tidak boleh menyelamatkan dari likuidasi
assert run(dip, trip, leverage=10, funding=[(2 * H + 60_000, -0.5)])["trades"][0]["why"] == "liquidation"

# aturan order: reversal, konflik, exit mengalahkan entry searah, spot tanpa short, penutupan paksa
r = run(flat, {0: ("enter_long",), 2: ("exit_long", "enter_short")})["trades"]
assert [(x["side"], x["entry_i"], x["exit_i"], x["why"]) for x in r] == [(1, 1, 3, "signal"), (-1, 3, 5, "end")]
assert not run(flat, {0: ("enter_long", "enter_short")})["trades"]
assert not run(flat, {0: ("enter_long", "exit_long")})["trades"]
assert not run(flat, trip_s, market="spot")["trades"]
assert len(run(flat, {0: ("enter_long",), 1: ("enter_long",)})["trades"]) == 1
# ukuran posisi dipangkas supaya fee entry tetap terbayar dari ekuitas
t = run(flat, trip, size_pct=1.0, fee=0.01, leverage=5)["trades"][0]
near(t["qty"] * 100 / 5 + 0.01 * t["qty"] * 100, 1000)

assert raises(lambda: run(flat, trip, market="spot", leverage=2))
assert raises(lambda: run(flat, trip, market="spot", funding=fund))
assert raises(lambda: run(flat, trip, leverage=200))
assert raises(lambda: run(flat, trip, fee=-0.1))
assert raises(lambda: run(flat[::-1], trip))
assert raises(lambda: run(flat, trip, funding=[(2 * H, 0.1), (H, 0.1)]))


def market_bars(n, seed=3):
    """Candle SINTETIS untuk menguji alur, bukan bukti performa."""
    rng, px, out, drift = random.Random(seed), 100.0, [], 0.0
    for i in range(n):
        if i % 60 == 0:
            drift = rng.uniform(-0.004, 0.004)
        c = px * math.exp(rng.gauss(drift, 0.008))
        out.append(dict(time=i * H, open=px, close=c, high=max(px, c) * (1 + abs(rng.gauss(0, 0.003))),
                        low=min(px, c) * (1 - abs(rng.gauss(0, 0.003))), volume=rng.uniform(50, 300)))
        px = c
    return out


# kelima strategi berjalan; setiap trade dan ekuitas akhir memenuhi identitas akuntansi
bars = market_bars(2500)
funding = [(i * 8 * H, 0.0001 * (-1) ** (i // 9)) for i in range(313)]
files = backtest.resolve("all")
assert len(files) == 5
for path in files:
    on_bar, _ = load_strategy(path)
    r = engine.run_strategy(bars, on_bar, funding=funding, leverage=3)
    assert r["trades"], path
    for t in r["trades"]:
        near(t["pnl"], t["gross"] - t["slippage"] - t["fee"] + t["funding"] - t["liquidation_fee"], 1e-6)
    near(r["equity"][-1], 1000 + sum(t["pnl"] for t in r["trades"]), 1e-6)
    near(r["equity"][-1], 1000 * math.prod(1 + t["ret"] for t in r["trades"]), 1e-6)
    # masa depan yang berbeda tidak mengubah trade yang sudah selesai
    cut = 1500
    other = bars[:cut] + [dict(b, high=b["high"] * 3, close=b["close"] * 2, volume=9.0) for b in bars[cut:]]
    done = lambda res: [t for t in res["trades"] if t["exit_i"] < cut]
    on_bar, _ = load_strategy(path)
    assert done(engine.run_strategy(other, on_bar, funding=funding, leverage=3)) == done(r), path

# indikator: nilai yang bisa dihitung tangan, dan offset negatif ditolak
ctx = StrategyCtx([bar(i, x, h=x + 1, l=x - 1) for i, x in enumerate([1, 2, 3, 4, 5, 6])])
ctx._begin(5, 0, 0.0, 0, 1000, 1000)
near(ctx.sma(3), 5), near(ctx.ema(3), 5), near(ctx.stdev(3), math.sqrt(2 / 3)), near(ctx.atr(3), 2)
near(ctx.rsi(3), 100), near(ctx.highest_at(3, 1), 6), near(ctx.lowest(3), 3), near(ctx.wma(3), 32 / 6)
near(ctx.mfi(3), 100), near(ctx.plus_di(3), 50), near(ctx.minus_di(3), 0), near(ctx.vwap(3), 5)
assert raises(lambda: ctx.close_at(-1)) and raises(lambda: ctx.ema_at(3, -1)) and raises(lambda: ctx.sma(0))

# override parameter
on_bar, _ = load_strategy(files[0], {"SLOW_LEN": 10 ** 9})
assert not engine.run_strategy(bars, on_bar)["trades"]
assert raises(lambda: load_strategy(files[0], {"TIDAK_ADA": 1}))


# pemuat data: arsip tiruan dengan header, cap waktu meleset, mikrodetik, checksum, cache
def archive(name, text):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr(name, text)
    return buf.getvalue()


k = "futures/um/monthly/{}/BTCUSDT/1h/BTCUSDT-1h-2025-01.zip"
store = {
    k.format("klines"): archive("a.csv", "open_time,open,high,low,close,volume\n0,1,3,1,2,5\n3600000,2,4,2,3,6\n"),
    k.format("markPriceKlines"): archive("a.csv", "0,1.5,2.5,0.5,2,0\n"),
    "futures/um/monthly/fundingRate/BTCUSDT/BTCUSDT-fundingRate-2025-01.zip":
        archive("a.csv", "calc_time,funding_interval_hours,last_funding_rate\n3600007,8,0.0001\n"),
    "spot/monthly/klines/BTCUSDT/1h/BTCUSDT-1h-2025-01.zip": archive("a.csv", "1735689600000000,1,3,1,2,5\n"),
}
calls = []


def fake_get(url):
    calls.append(url)
    rel = url.removeprefix(data_feed.BASE + "/")
    if rel.endswith(".CHECKSUM"):
        return (hashlib.sha256(store[rel.removesuffix(".CHECKSUM")]).hexdigest() + "  x.zip").encode()
    if rel not in store:
        raise FileNotFoundError(rel)
    return store[rel]


with tempfile.TemporaryDirectory() as tmp:
    load = lambda **kw: data_feed.load_binance("BTC/USDT", "1h", "2025-01", "2025-01", cache=tmp, get=fake_get, **kw)
    b, fr = load()
    assert [x["time"] for x in b] == [0, H] and b[0]["mark_low"] == 0.5 and "mark_low" not in b[1]
    assert fr == [(H, 0.0001)]
    n = len(calls)
    assert load() == (b, fr) and len(calls) == n  # dari cache
    assert load(market="spot")[0][0]["time"] == 1735689600000
    assert any("tanpa mark price" in w for w in data_feed.check(b, fr, H))
    assert any("hilang" in w for w in data_feed.check([bar(0, 1), bar(3, 1)], [], H))
with tempfile.TemporaryDirectory() as tmp:
    bad = lambda url: b"0  x" if url.endswith("CHECKSUM") else fake_get(url)
    assert raises(lambda: data_feed.load_binance("BTC/USDT", "1h", "2025-01", "2025-01", cache=tmp, get=bad))
assert data_feed.months("2024-11", "2025-02") == ["2024-11", "2024-12", "2025-01", "2025-02"]

# satu perintah: CLI menulis daftar trade dan ringkasan
with tempfile.TemporaryDirectory() as tmp:
    tmp = pathlib.Path(tmp)
    cols = ["time", "open", "high", "low", "close", "volume"]
    (tmp / "b.csv").write_text("\n".join([",".join(cols)] + [",".join(str(x[c]) for c in cols) for x in bars]))
    (tmp / "f.csv").write_text("time,rate\n" + "\n".join(f"{a},{b}" for a, b in funding))
    args = ["all", "--bars", str(tmp / "b.csv"), "--out", str(tmp / "out")]
    with contextlib.redirect_stdout(io.StringIO()):
        assert raises(lambda: backtest.main(args), SystemExit)  # futures tanpa funding ditolak
        backtest.main(args + ["--funding", str(tmp / "f.csv")])
    s = json.loads((tmp / "out/summary.json").read_text())
    assert len(s["strategies"]) == 5 and all((tmp / f"out/{x}.csv").exists() for x in s["strategies"])
print("backtest ok")
