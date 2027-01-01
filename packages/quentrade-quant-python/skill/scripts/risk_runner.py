"""Runner dry-run untuk strategi `on_bar(ctx)` dengan RiskGuard. Hanya standard library.

Strategi tidak diubah: runner memuat file apa adanya, lalu menyaring setiap entry lewat
DailyRiskGuard sebelum menjadi payload QuentradeClient. Exit tidak pernah ditahan.
Runner SELALU dry-run: QUENTRADE_LIVE diabaikan, tanpa kredensial, tanpa jaringan.

    python3 risk_runner.py --strategy all --demo
    python3 risk_runner.py --strategy Trend-breakout-atr --csv btc_15m.csv --pair BTC/USDT

CSV: kolom time (waktu BUKA candle, epoch detik/milidetik UTC), open, high, low, close, volume.

Batasan: satu pair per runner; order diisi di close bar + slippage; ekuitas dinilai per close,
jadi rugi di tengah bar baru terlihat saat bar tutup. Funding dan likuidasi TIDAK dimodelkan.
Rumus indikator mengikuti definisi umum dan bisa sedikit berbeda dari sandbox Quentrade.
"""
import argparse
import csv
import importlib.util
import math
import pathlib
import random
from collections import Counter

from quant_research import RiskGuard
from quentrade_client import QuentradeClient, build_payload

STRATEGY_DIR = pathlib.Path(__file__).resolve().parents[1] / "assets" / "strategies"
DAY_SEC = 86400


class DailyRiskGuard(RiskGuard):
    """RiskGuard yang berganti hari (UTC) otomatis dan mengunci entry setelah batas rugi kena.

    RiskGuard dasar hanya membandingkan dua angka saat dipanggil. Di sini ekuitas dipantau tiap
    bar: sekali batas rugi harian tersentuh, entry terkunci sampai hari UTC berikutnya walau
    ekuitas pulih. Batas drawdown mengunci terus sampai guard dibuat ulang oleh manusia.
    """

    def __init__(self, daily_start_equity, **limits):
        super().__init__(daily_start_equity, **limits)
        for name in ("max_daily_loss_pct", "max_drawdown_pct"):
            if not 0.0 < getattr(self, name) <= 1.0:
                raise ValueError(f"{name} harus di antara 0 dan 1")
        if not math.isfinite(self.daily_start_equity) or self.daily_start_equity <= 0:
            raise ValueError("daily_start_equity harus angka > 0")
        self.day = None
        self.last_equity = self.daily_start_equity
        self.lock = None

    def observe(self, bar_open_ts, equity):
        """Panggil tiap bar. Hari ditentukan dari waktu buka bar."""
        day = int(bar_open_ts // DAY_SEC)
        if self.day is not None and day < self.day:
            raise ValueError("waktu bar mundur")
        if self.day is not None and day > self.day:
            # Ekuitas penutupan kemarin adalah modal awal hari ini.
            self.daily_start_equity = self.last_equity
            if self.lock == "max_daily_loss_reached":
                self.lock = None
        self.day = day
        if not math.isfinite(equity) or equity <= 0:
            self.lock = "invalid_equity"
            return
        self.last_equity = equity
        _, reason = super().check_entry(0, 0, equity, 0)
        # Drawdown diperiksa sendiri karena check_entry mengembalikan rugi harian lebih dulu.
        if (self.peak_equity - equity) / self.peak_equity >= self.max_drawdown_pct:
            self.lock = "max_drawdown_reached"
        elif reason == "max_daily_loss_reached" and self.lock is None:
            self.lock = reason

    def check_entry(self, now_ts, last_bar_ts, current_equity, open_positions):
        if self.lock:
            return False, self.lock
        if not math.isfinite(current_equity) or current_equity <= 0:
            return False, "invalid_equity"
        return super().check_entry(now_ts, last_bar_ts, current_equity, open_positions)


class DryRunContext:
    """Subset kontrak `ctx` Quentrade yang dipakai strategi bawaan. Hanya melihat bar tertutup."""

    def __init__(self, capital):
        self.bars = []
        self.balance = float(capital)
        self.qty = 0.0  # > 0 long, < 0 short
        self.entry_px = 0.0
        self.entry_index = 0
        self.actions = set()
        self._state = {}
        self._cache = {}

    def __getattr__(self, name):
        if name.startswith("_"):
            raise AttributeError(name)
        raise NotImplementedError(f"ctx.{name}() belum didukung dry-run ini")

    # OHLCV
    def _bar(self, off=0):
        if off < 0:
            raise ValueError("offset negatif berarti melihat masa depan")
        return self.bars[max(0, len(self.bars) - 1 - off)]

    def close_at(self, off): return self._bar(off)["close"]
    def open_at(self, off): return self._bar(off)["open"]
    def high_at(self, off): return self._bar(off)["high"]
    def low_at(self, off): return self._bar(off)["low"]
    def volume_at(self, off): return self._bar(off)["volume"]
    def close(self): return self.close_at(0)
    def open(self): return self.open_at(0)
    def high(self): return self.high_at(0)
    def low(self): return self.low_at(0)
    def volume(self): return self.volume_at(0)
    def time(self): return self._bar()["time"]
    def bar_index(self): return len(self.bars) - 1

    # Deret inkremental: generator menghasilkan satu nilai per bar, disimpan untuk *_at(off).
    def _series(self, key, make, off=0):
        if off < 0:
            raise ValueError("offset negatif berarti melihat masa depan")
        if key not in self._cache:
            self._cache[key] = ([], make())
        values, gen = self._cache[key]
        while len(values) < len(self.bars):
            values.append(next(gen))
        return values[max(0, len(values) - 1 - off)]

    def _each(self, fn):
        i = 0
        while True:
            yield fn(i)
            i += 1

    @staticmethod
    def _smooth(source, period, alpha):
        """Rata-rata biasa selama `period` nilai pertama, lalu rekursif."""
        value = 0.0
        for n, x in enumerate(source, 1):
            value += (x - value) * (1.0 / n if n <= period else alpha)
            yield value

    def _closes(self): return self._each(lambda i: self.bars[i]["close"])

    def _tr(self, i):
        b = self.bars[i]
        pc = self.bars[i - 1]["close"] if i else b["close"]
        return max(b["high"] - b["low"], abs(b["high"] - pc), abs(b["low"] - pc))

    def ema_at(self, p, off):
        return self._series(("ema", p), lambda: self._smooth(self._closes(), p, 2.0 / (p + 1)), off)

    def ema(self, p): return self.ema_at(p, 0)

    def atr(self, p):
        return self._series(("atr", p), lambda: self._smooth(self._each(self._tr), p, 1.0 / p))

    def rsi_at(self, p, off):
        def make():
            diff = lambda i: self.bars[i]["close"] - self.bars[max(0, i - 1)]["close"]
            up = self._smooth(self._each(lambda i: max(diff(i), 0.0)), p, 1.0 / p)
            dn = self._smooth(self._each(lambda i: max(-diff(i), 0.0)), p, 1.0 / p)
            for u, d in zip(up, dn):
                yield 50.0 if u + d == 0 else 100.0 * u / (u + d)
        return self._series(("rsi", p), make, off)

    def rsi(self, p): return self.rsi_at(p, 0)
    def prev_rsi(self, p): return self.rsi_at(p, 1)

    def _dmi(self, p):
        def make():
            def dm(i, side):
                if i == 0:
                    return 0.0
                up = self.bars[i]["high"] - self.bars[i - 1]["high"]
                dn = self.bars[i - 1]["low"] - self.bars[i]["low"]
                a, b = (up, dn) if side > 0 else (dn, up)
                return a if a > b and a > 0 else 0.0
            a = 1.0 / p
            plus = self._smooth(self._each(lambda i: dm(i, 1)), p, a)
            minus = self._smooth(self._each(lambda i: dm(i, -1)), p, a)
            tr = self._smooth(self._each(self._tr), p, a)
            adx = 0.0
            for n, (u, d, t) in enumerate(zip(plus, minus, tr), 1):
                pdi, mdi = (100.0 * u / t, 100.0 * d / t) if t > 0 else (0.0, 0.0)
                dx = 100.0 * abs(pdi - mdi) / (pdi + mdi) if pdi + mdi > 0 else 0.0
                adx += (dx - adx) * (1.0 / n if n <= p else a)
                yield adx, pdi, mdi
        return self._series(("dmi", p), make)

    def adx(self, p): return self._dmi(p)[0]
    def plus_di(self, p): return self._dmi(p)[1]
    def minus_di(self, p): return self._dmi(p)[2]

    def macd_hist(self, fast, slow, sig):
        def make():
            line = lambda: (f - s for f, s in zip(
                self._smooth(self._closes(), fast, 2.0 / (fast + 1)),
                self._smooth(self._closes(), slow, 2.0 / (slow + 1))))
            for m, s in zip(line(), self._smooth(line(), sig, 2.0 / (sig + 1))):
                yield m - s
        return self._series(("macd", fast, slow, sig), make)

    def supertrend_dir(self, p, mult):
        def make():
            up = dn = None
            side = 1.0
            atrs = self._smooth(self._each(self._tr), p, 1.0 / p)
            for i, a in enumerate(atrs):
                b = self.bars[i]
                mid, pc = (b["high"] + b["low"]) / 2.0, self.bars[max(0, i - 1)]["close"]
                lo, hi = mid - mult * a, mid + mult * a
                dn = max(lo, dn) if dn is not None and pc > dn else lo
                up = min(hi, up) if up is not None and pc < up else hi
                if side > 0 and b["close"] < dn:
                    side = -1.0
                elif side < 0 and b["close"] > up:
                    side = 1.0
                yield side
        return self._series(("st", p, mult), make)

    # Jendela bergulir
    def _window(self, p, off=0):
        if p < 1 or off < 0:
            raise ValueError("periode >= 1 dan offset >= 0")
        end = max(1, len(self.bars) - off)
        return self.bars[max(0, end - p):end]

    def highest_at(self, p, off): return max(b["high"] for b in self._window(p, off))
    def lowest_at(self, p, off): return min(b["low"] for b in self._window(p, off))

    def sma(self, p):
        w = self._window(p)
        return sum(b["close"] for b in w) / len(w)

    def volume_sma(self, p):
        w = self._window(p)
        return sum(b["volume"] for b in w) / len(w)

    def stdev(self, p):
        w, m = self._window(p), self.sma(p)
        return math.sqrt(sum((b["close"] - m) ** 2 for b in w) / len(w))

    def bb_upper(self, p, mult): return self.sma(p) + mult * self.stdev(p)
    def bb_lower(self, p, mult): return self.sma(p) - mult * self.stdev(p)
    def keltner_upper(self, p, mult): return self.ema(p) + mult * self.atr(p)
    def keltner_lower(self, p, mult): return self.ema(p) - mult * self.atr(p)

    def vwap(self, p=0):
        if p < 1:
            raise NotImplementedError("vwap sesi belum didukung dry-run ini; pakai vwap(N)")
        w = self._window(p)
        vol = sum(b["volume"] for b in w)
        if vol <= 0:
            return self.close()
        return sum((b["high"] + b["low"] + b["close"]) / 3.0 * b["volume"] for b in w) / vol

    def mfi(self, p):
        w = self._window(p + 1)
        tp = [(b["high"] + b["low"] + b["close"]) / 3.0 for b in w]
        pos = sum(tp[i] * w[i]["volume"] for i in range(1, len(w)) if tp[i] > tp[i - 1])
        neg = sum(tp[i] * w[i]["volume"] for i in range(1, len(w)) if tp[i] < tp[i - 1])
        return 50.0 if pos + neg == 0 else 100.0 * pos / (pos + neg)

    def crossover(self, a, b, prev_a, prev_b): return a > b and prev_a <= prev_b
    def crossunder(self, a, b, prev_a, prev_b): return a < b and prev_a >= prev_b

    # Posisi, akun, state
    def position(self): return (self.qty > 0) - (self.qty < 0)
    def is_flat(self): return self.qty == 0
    def is_long(self): return self.qty > 0
    def is_short(self): return self.qty < 0
    def entry_price(self): return self.entry_px if self.qty else 0.0
    def bars_in_trade(self): return self.bar_index() - self.entry_index if self.qty else 0

    def pnl_pct(self):
        return 100.0 * self.position() * (self.close() / self.entry_px - 1.0) if self.qty else 0.0

    def cash(self): return self.balance
    def equity(self): return self.balance + (self.qty * self.close() if self.qty else 0.0)
    def set(self, key, val): self._state[key] = val
    def get(self, key, default=0.0): return self._state.get(key, default)

    # Aksi hanya dicatat; runner yang memutuskan setelah on_bar selesai.
    def enter_long(self): self.actions.add("entry_long")
    def enter_short(self): self.actions.add("entry_short")
    def exit_long(self): self.actions.add("exit_long")
    def exit_short(self): self.actions.add("exit_short")
    def close_all(self): self.actions.update(("exit_long", "exit_short"))


class DryRunRunner:
    def __init__(self, on_bar, pair="BTC/USDT", market_type="futures", capital=1000.0,
                 order_pct=0.10, fee=0.0005, slippage=0.0002, guard=None, client=None):
        if not 0.0 < order_pct <= 1.0:
            raise ValueError("order_pct harus di antara 0 dan 1")
        self.on_bar, self.pair, self.market_type = on_bar, pair, market_type
        self.order_pct, self.fee, self.slippage = order_pct, fee, slippage
        self.guard = guard or DailyRiskGuard(capital)
        self.client = client or QuentradeClient(live=False)
        if self.client.live:
            raise ValueError("DryRunRunner menolak client live")
        self.ctx = DryRunContext(capital)
        self.signals, self.blocked = [], []

    def step(self, bar, bar_sec, now_ts=None):
        """Proses satu bar TERTUTUP. now_ts = jam sekarang; default waktu tutup bar (replay)."""
        ctx = self.ctx
        if not all(math.isfinite(bar[k]) for k in ("time", "open", "high", "low", "close", "volume")):
            raise ValueError("bar berisi nilai bukan angka")
        if min(bar["open"], bar["low"], bar["close"]) <= 0 or bar["high"] < bar["low"]:
            raise ValueError("harga bar tidak masuk akal")
        if ctx.bars and bar["time"] <= ctx.bars[-1]["time"]:
            raise ValueError("bar harus urut waktu dan tidak ganda")
        close_ts = bar["time"] + bar_sec
        now = close_ts if now_ts is None else now_ts
        if now < close_ts:
            raise ValueError("bar belum tutup")
        ctx.bars.append(bar)
        ctx.actions = set()
        self.guard.observe(bar["time"], ctx.equity())
        self.on_bar(ctx)
        actions = ctx.actions

        for side, name in ((1, "long"), (-1, "short")):
            if f"exit_{name}" in actions and ctx.position() == side:
                self._fill(f"exit_{name}", -ctx.qty, close_ts)

        entries = [a for a in ("entry_long", "entry_short") if a in actions]
        # Sinyal bertentangan ditolak; exit menang atas entry searah; tidak menambah posisi.
        if len(entries) == 1 and entries[0].replace("entry", "exit") not in actions and ctx.is_flat():
            self._try_enter(entries[0], close_ts, now)
        self.guard.observe(bar["time"], ctx.equity())

    def _try_enter(self, action, close_ts, now):
        ctx = self.ctx
        if self.market_type == "spot" and action == "entry_short":
            return
        # Biaya exit di bar yang sama bisa menyentuh batas, jadi dinilai ulang di sini.
        self.guard.observe(ctx.time(), ctx.equity())
        ok, reason = self.guard.check_entry(now, close_ts, ctx.equity(), int(not ctx.is_flat()))
        if not ok:
            self.blocked.append({"time": close_ts, "action": action, "reason": reason})
            return
        quote = ctx.equity() * self.order_pct
        side = 1 if action == "entry_long" else -1
        self._fill(action, side * quote / ctx.close(), close_ts, round(quote, 2))

    def _fill(self, action, qty, close_ts, quote=None):
        # Payload dibuat dan divalidasi dulu; posisi virtual hanya berubah bila client menerimanya.
        ctx = self.ctx
        leverage = 1 if quote and self.market_type == "futures" else None
        payload = build_payload(action, self.pair, self.market_type, quote, leverage=leverage)
        signal_id = f"{self.pair.replace('/', '')}:{action}:{int(close_ts)}"
        result = self.client.send(signal_id, payload)
        if result["status"] != "dry_run":
            raise RuntimeError(f"status tak terduga saat dry-run: {result['status']}")
        px = ctx.close() * (1.0 + math.copysign(self.slippage, qty))
        ctx.balance -= qty * px + abs(qty) * px * self.fee
        if quote:
            ctx.qty, ctx.entry_px, ctx.entry_index = qty, px, ctx.bar_index()
        else:
            ctx.qty = 0.0
        self.signals.append({"id": signal_id, "time": close_ts, "payload": payload})

    def run(self, bars):
        bar_sec = min(b["time"] - a["time"] for a, b in zip(bars, bars[1:]))
        for bar in bars:
            self.step(bar, bar_sec)
        return self


def load_strategy(path):
    """Muat on_bar dari file strategi. `math` disediakan karena sebagian strategi tidak mengimpornya."""
    spec = importlib.util.spec_from_file_location("strategy_" + str(abs(hash(str(path)))), path)
    module = importlib.util.module_from_spec(spec)
    module.math = math
    spec.loader.exec_module(module)
    return module.on_bar


def load_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        bars = [{k: float(row[k]) for k in ("time", "open", "high", "low", "close", "volume")}
                for row in csv.DictReader(f)]
    if len(bars) < 2:
        raise ValueError("CSV butuh minimal 2 bar")
    if bars[0]["time"] > 1e11:  # milidetik
        for b in bars:
            b["time"] /= 1000.0
    return bars


def demo_bars(n=2880, seed=7, bar_sec=900):
    """Candle SINTETIS untuk mengecek alur. Bukan data pasar dan bukan bukti performa."""
    rng, px, drift, vol, bars = random.Random(seed), 50000.0, 0.0, 0.003, []
    for i in range(n):
        if i % 96 == 0:
            drift, vol = rng.uniform(-0.0006, 0.0006), rng.choice((0.0015, 0.003, 0.006))
        close = px * math.exp(rng.gauss(drift, vol))
        wick = abs(rng.gauss(0, vol / 2))
        bars.append({"time": 1767225600 + i * bar_sec, "open": px, "close": close,
                     "high": max(px, close) * (1 + wick), "low": min(px, close) * (1 - wick),
                     "volume": 100.0 * rng.uniform(0.5, 2.0) * (1 + abs(close / px - 1) / vol)})
        px = close
    return bars


def main(argv=None):
    ap = argparse.ArgumentParser(description="Dry-run strategi dengan RiskGuard (tanpa order nyata)")
    ap.add_argument("--strategy", default="all", help="nama strategi, path file .py, atau 'all'")
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--csv")
    src.add_argument("--demo", action="store_true", help="pakai candle sintetis")
    ap.add_argument("--pair", default="BTC/USDT")
    ap.add_argument("--market-type", choices=("spot", "futures"), default="futures")
    ap.add_argument("--capital", type=float, default=1000.0)
    ap.add_argument("--order-pct", type=float, default=10.0, help="ukuran order, persen ekuitas")
    ap.add_argument("--max-daily-loss", type=float, default=3.0, help="persen")
    ap.add_argument("--max-drawdown", type=float, default=12.0, help="persen")
    ap.add_argument("--verbose", action="store_true", help="cetak setiap payload dan entry yang ditahan")
    args = ap.parse_args(argv)

    if args.strategy == "all":
        paths = sorted(STRATEGY_DIR.glob("*.py"))
    elif args.strategy.endswith(".py"):
        paths = [pathlib.Path(args.strategy)]
    else:
        paths = [STRATEGY_DIR / f"{args.strategy}.py"]
    if not paths or not all(p.is_file() for p in paths):
        ap.error(f"strategi tidak ditemukan: {args.strategy}")
    bars = demo_bars() if args.demo else load_csv(args.csv)

    print("MODE DRY-RUN: tidak ada order yang dikirim.")
    if args.demo:
        print("Candle SINTETIS: hanya mengecek alur, bukan bukti performa.")
    for path in paths:
        guard = DailyRiskGuard(args.capital, max_daily_loss_pct=args.max_daily_loss / 100.0,
                               max_drawdown_pct=args.max_drawdown / 100.0)
        r = DryRunRunner(load_strategy(path), args.pair, args.market_type, args.capital,
                         args.order_pct / 100.0, guard=guard).run(bars)
        reasons = ", ".join(f"{k}={v}" for k, v in Counter(b["reason"] for b in r.blocked).items())
        print(f"{path.stem}: bar={len(bars)} sinyal={len(r.signals)} "
              f"entry_ditahan={len(r.blocked)}{f' ({reasons})' if reasons else ''} "
              f"ekuitas_virtual={r.ctx.equity():.2f}")
        if args.verbose:
            for row in sorted(r.signals + r.blocked, key=lambda x: x["time"]):
                print("  ", row)


if __name__ == "__main__":
    main()
