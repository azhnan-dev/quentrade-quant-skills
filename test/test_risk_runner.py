import contextlib
import io
import os
import pathlib
import sys
import urllib.request

root = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "packages/quentrade-quant-python/skill/scripts"))
sys.dont_write_bytecode = True

import risk_runner
from quentrade_client import QuentradeClient
from risk_runner import DailyRiskGuard, DryRunContext, DryRunRunner, demo_bars, load_strategy

# Lingkungan terburuk: live dinyalakan, kredensial tidak ada, jaringan harus tidak tersentuh.
os.environ["QUENTRADE_LIVE"] = "1"
os.environ.pop("QUENTRADE_BOT_ID", None)
os.environ.pop("QUENTRADE_SECRET", None)


def no_network(*a, **k):
    raise AssertionError("dry-run menyentuh jaringan")


urllib.request.urlopen = no_network


def raises(fn, err=ValueError):
    try:
        fn()
    except err:
        return True
    return False


DAY, H = 86400, 3600


def flat_bar(i, px):
    return {"time": i * H, "open": px, "high": px, "low": px, "close": px, "volume": 1.0}


def scripted(plan):
    """Strategi tiruan: plan[bar] = daftar aksi ctx."""
    def on_bar(ctx):
        for name in plan.get(ctx.bar_index(), ()):
            getattr(ctx, name)()
    return on_bar


def runner(plan, prices, loss=0.03, dd=0.5, **kw):
    guard = DailyRiskGuard(1000.0, max_daily_loss_pct=loss, max_drawdown_pct=dd)
    r = DryRunRunner(scripted(plan), order_pct=1.0, fee=0.0, slippage=0.0, guard=guard, **kw)
    return r.run([flat_bar(i, p) for i, p in enumerate(prices)])


acts = lambda r: [(s["time"] // H - 1, s["payload"]["action"]) for s in r.signals]

# Rugi harian 5% > 3%: exit tetap jalan, entry baru ditahan, hari UTC berikutnya boleh lagi.
plan = {0: ["enter_long"], 2: ["exit_long"], 3: ["enter_long"], 23: ["enter_short"], 24: ["enter_long"]}
r = runner(plan, [100, 100] + [95] * 24)
assert acts(r) == [(0, "entry_long"), (2, "exit_long"), (24, "entry_long")]
assert [b["reason"] for b in r.blocked] == ["max_daily_loss_reached"] * 2
assert r.guard.daily_start_equity == 950.0

# Tanpa pelanggaran batas, entry yang sama lolos (tes di atas bukan lolos karena kebetulan).
assert (3, "entry_long") in acts(runner(plan, [100, 100] + [98] * 24))

# Terkunci walau harga pulih di hari yang sama.
r = runner({0: ["enter_long"], 3: ["exit_long"], 4: ["enter_long"]}, [100, 95, 100, 100, 100, 100])
assert [b["reason"] for b in r.blocked] == ["max_daily_loss_reached"]

# Tepat di batas dihitung kena. Reversal saat terkunci: posisi lama ditutup, posisi baru ditahan.
r = runner({0: ["enter_long"], 1: ["exit_long", "enter_short"]}, [100, 75, 75], loss=0.25)
assert acts(r) == [(0, "entry_long"), (1, "exit_long")] and r.ctx.is_flat() and len(r.blocked) == 1

# Biaya exit di bar yang sama ikut dihitung sebelum reversal.
g = DailyRiskGuard(1000.0, max_daily_loss_pct=0.03)
r = DryRunRunner(scripted({0: ["enter_long"], 1: ["exit_long", "enter_short"]}), order_pct=1.0,
                 fee=0.02, slippage=0.0, guard=g).run([flat_bar(i, 100) for i in range(3)])
assert [b["reason"] for b in r.blocked] == ["max_daily_loss_reached"]

# Posisi lintas hari: rugi hari kedua diukur dari ekuitas penutupan hari pertama.
r = runner({0: ["enter_long"], 25: ["exit_long"], 26: ["enter_long"]}, [100] + [98] * 23 + [96] * 4)
assert (26, "entry_long") in acts(r)
r = runner({0: ["enter_long"], 25: ["exit_long"], 26: ["enter_long"]}, [100] + [98] * 23 + [95] * 4)
assert len(r.blocked) == 1

# Drawdown tetap terkunci setelah ganti hari, juga bila kena bersamaan dengan rugi harian.
r = runner({0: ["enter_long"], 2: ["exit_long"], 30: ["enter_long"]}, [100, 80] + [80] * 30, dd=0.12)
assert [b["reason"] for b in r.blocked] == ["max_drawdown_reached"]

# Data basi, bar belum tutup, bar mundur, dan nilai rusak.
r = DryRunRunner(scripted({0: ["enter_long"]}))
r.step(flat_bar(0, 100), H, now_ts=H + 121)
assert r.blocked[0]["reason"] == "stale_data_kill_switch" and not r.signals
assert raises(lambda: r.step(flat_bar(1, 100), H, now_ts=H + 1))
assert raises(lambda: r.step(flat_bar(0, 100), H))
assert raises(lambda: r.step(flat_bar(2, float("nan")), H))
g = DailyRiskGuard(1000.0)
assert g.check_entry(0, 0, float("nan"), 0) == (False, "invalid_equity")
assert g.check_entry(0, 0, 1000.0, 3) == (False, "max_open_positions_reached")
assert raises(lambda: DailyRiskGuard(1000.0, max_daily_loss_pct=3))

# Spot tidak short; sinyal bertentangan ditolak; akuntansi short benar.
assert not runner({0: ["enter_short"]}, [100, 100], market_type="spot").signals
assert not runner({0: ["enter_short", "enter_long"]}, [100, 100]).signals
assert abs(runner({0: ["enter_short"], 1: ["exit_short"]}, [100, 90]).ctx.equity() - 1100.0) < 1e-9

# Tidak ada jalan ke order nyata.
assert raises(lambda: DryRunRunner(scripted({}), client=QuentradeClient(live=True)))
assert raises(lambda: DryRunRunner(scripted({}), client=QuentradeClient()))  # env QUENTRADE_LIVE=1

# Indikator: nilai yang diketahui dan bebas look-ahead.
ctx = DryRunContext(1000)
for i in range(60):
    ctx.bars.append({"time": i, "open": 100 + i, "high": 101.5 + i, "low": 99.5 + i, "close": 101 + i, "volume": 1})
assert abs(ctx.atr(14) - 2.0) < 1e-9 and ctx.rsi(14) == 100.0 and ctx.mfi(14) == 100.0
assert ctx.adx(14) > 90 and ctx.supertrend_dir(10, 3.0) > 0 and ctx.minus_di(14) == 0.0
assert ctx.highest_at(20, 1) == 101.5 + 58 and ctx.sma(3) == 101 + 58
assert abs(ctx.ema(21) - (ctx.close() - 10)) < 1e-9 and abs(ctx.macd_hist(12, 26, 9)) < 0.01
assert raises(lambda: ctx.close_at(-1)) and raises(lambda: ctx.ema_at(21, -1))
assert raises(lambda: ctx.hma(9), NotImplementedError)

# Semua strategi bawaan (sumber repo) jalan dan menghasilkan sinyal; batas ketat menahan entry.
# Candle dipadatkan ke satu hari UTC agar strategi yang jarang entry pun bertemu kunci harian.
bars = demo_bars(bar_sec=1)
paths = sorted((root / "strategy/python").glob("*.py"))
assert len(paths) >= 5
for path in paths:
    loose = DailyRiskGuard(1000.0, max_daily_loss_pct=1.0, max_drawdown_pct=1.0)
    free = DryRunRunner(load_strategy(path), order_pct=0.95, guard=loose).run(bars)
    assert free.signals and not free.blocked, path.name
    tight = DailyRiskGuard(1000.0, max_daily_loss_pct=0.001, max_drawdown_pct=1.0)
    held = DryRunRunner(load_strategy(path), order_pct=0.95, guard=tight).run(bars)
    assert any(b["reason"] == "max_daily_loss_reached" for b in held.blocked), path.name
    last_entry = max(x["time"] for x in held.signals if x["payload"]["action"].startswith("entry"))
    assert last_entry < min(b["time"] for b in held.blocked), path.name

out = io.StringIO()
with contextlib.redirect_stdout(out):
    risk_runner.main(["--demo", "--strategy", "all"])
assert "DRY-RUN" in out.getvalue() and "SINTETIS" in out.getvalue()
print("risk runner ok")
