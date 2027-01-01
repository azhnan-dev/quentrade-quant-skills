"""Adapter lokal untuk kontrak `ctx` Quentrade Signal Bot, supaya `on_bar(ctx)` bisa diuji dengan engine.py.

Rumus mengikuti padanan Pine Script v6 (RMA/EMA dengan seed SMA, stdev populasi, Keltner = EMA +- ATR).
Ini BUKAN engine resmi Quentrade: cocokkan daftar trade sebelum mengklaim hasilnya identik.
Selama warm-up indikator memakai jendela parsial, jadi strategi tetap wajib punya guard bar_index().
Setiap deret hanya memakai data bar <= i; offset negatif ditolak.
"""
import math
import types
from collections import deque


def _rma_like(src, n, alpha):
    """Rata-rata kumulatif sampai n bar (setara seed SMA), lalu rekursi eksponensial."""
    out, cur = [], 0.0
    for i, x in enumerate(src):
        cur += (x - cur) * (1 / (i + 1) if i < n else alpha)
        out.append(cur)
    return out


def ema(src, n):
    return _rma_like(src, n, 2 / (n + 1))


def rma(src, n):
    return _rma_like(src, n, 1 / n)


def _window(src, n, fn):
    return [fn(src[max(0, i - n + 1): i + 1]) for i in range(len(src))]


def sma(src, n):
    return _window(src, n, lambda w: math.fsum(w) / len(w))


def wma(src, n):
    return _window(src, n, lambda w: sum(x * (k + 1) for k, x in enumerate(w)) / (len(w) * (len(w) + 1) / 2))


def _pstdev(w):
    m = math.fsum(w) / len(w)
    return math.sqrt(math.fsum((x - m) ** 2 for x in w) / len(w))


def _extreme(src, n, sign):
    out, q = [], deque()
    for i, x in enumerate(src):
        while q and sign * src[q[-1]] <= sign * x:
            q.pop()
        q.append(i)
        if q[0] <= i - n:
            q.popleft()
        out.append(src[q[0]])
    return out


def highest(src, n):
    return _extreme(src, n, 1)


def lowest(src, n):
    return _extreme(src, n, -1)


def _ratio(a, b, default=0.0):
    return a / b if b else default


class StrategyCtx:
    """Satu objek per simulasi. engine.run_strategy menggeser `i` dan mengisi `position`/akun."""

    def __init__(self, bars, allow_short=True):
        self._bars = bars
        self._o, self._h, self._l, self._c, self._v = (
            [float(b.get(k, 0.0)) for b in bars] for k in ("open", "high", "low", "close", "volume"))
        self._cache, self._state = {}, {}
        self._i = 0
        self._allow_short = allow_short
        self._orders = set()
        self._side, self._entry, self._held = 0, 0.0, 0
        self._equity = self._cash = 0.0

    # --- dipakai engine ---
    def _begin(self, i, side, entry, held, equity, cash):
        self._i, self._side, self._entry, self._held = i, side, entry, held
        self._equity, self._cash = equity, cash
        self._orders = set()

    def _decision(self):
        """(tutup_posisi, arah_entry_baru) sesuai aturan konflik di quentrade-integration.md."""
        o = self._orders
        want = [s for s, name in ((1, "long"), (-1, "short")) if f"enter_{name}" in o and f"exit_{name}" not in o]
        if "enter_long" in o and "enter_short" in o:
            want = []  # kontradiktif: entry ditolak, exit tetap berlaku
        enter = want[0] if want and want[0] != self._side else 0
        leave = self._side != 0 and (("exit_long" if self._side == 1 else "exit_short") in o or enter != 0)
        return leave, enter

    # --- deret ---
    def _get(self, key, build, off=0):
        if off < 0 or off != int(off):
            raise ValueError("offset harus bilangan bulat >= 0 (anti look-ahead)")
        if any(isinstance(p, (int, float)) and p <= 0 for p in key[1:]):
            raise ValueError(f"periode/pengali indikator harus > 0: {key}")
        if key not in self._cache:
            self._cache[key] = build()
        return self._cache[key][max(0, self._i - int(off))]

    def _s(self, key, build):
        """Deret penuh (ter-cache) untuk dipakai indikator lain."""
        self._get(key, build)
        return self._cache[key]

    def _raw(self, src, off):
        if off < 0 or off != int(off):
            raise ValueError("offset harus bilangan bulat >= 0 (anti look-ahead)")
        return src[max(0, self._i - int(off))]

    def close(self): return self._c[self._i]
    def open(self): return self._o[self._i]
    def high(self): return self._h[self._i]
    def low(self): return self._l[self._i]
    def volume(self): return self._v[self._i]
    def close_at(self, off): return self._raw(self._c, off)
    def open_at(self, off): return self._raw(self._o, off)
    def high_at(self, off): return self._raw(self._h, off)
    def low_at(self, off): return self._raw(self._l, off)
    def volume_at(self, off): return self._raw(self._v, off)
    def hl2(self): return (self.high() + self.low()) / 2
    def hlc3(self): return (self.high() + self.low() + self.close()) / 3
    def ohlc4(self): return (self.open() + self.high() + self.low() + self.close()) / 4
    def bar_index(self): return self._i
    def time(self): return self._bars[self._i].get("time", self._i)

    # --- moving average ---
    def sma_at(self, p, off): return self._get(("sma", p), lambda: sma(self._c, p), off)
    def sma(self, p): return self.sma_at(p, 0)
    def prev_sma(self, p): return self.sma_at(p, 1)
    def ema_at(self, p, off): return self._get(("ema", p), lambda: ema(self._c, p), off)
    def ema(self, p): return self.ema_at(p, 0)
    def prev_ema(self, p): return self.ema_at(p, 1)
    def wma(self, p): return self._get(("wma", p), lambda: wma(self._c, p))
    def rma(self, p): return self._get(("rma", p), lambda: rma(self._c, p))

    def hma(self, p):
        def build():
            half, full = wma(self._c, max(1, p // 2)), wma(self._c, p)
            return wma([2 * a - b for a, b in zip(half, full)], max(1, int(math.sqrt(p))))
        return self._get(("hma", p), build)

    def dema(self, p):
        def build():
            a = ema(self._c, p)
            return [2 * x - y for x, y in zip(a, ema(a, p))]
        return self._get(("dema", p), build)

    def tema(self, p):
        def build():
            a = ema(self._c, p)
            b = ema(a, p)
            return [3 * x - 3 * y + z for x, y, z in zip(a, b, ema(b, p))]
        return self._get(("tema", p), build)

    def _vol_weighted(self, src, p):
        num = sma([x * v for x, v in zip(src, self._v)], p)
        return [_ratio(a, b, x) for a, b, x in zip(num, sma(self._v, p), src)]

    def vwma(self, p): return self._get(("vwma", p), lambda: self._vol_weighted(self._c, p))

    # --- volume & osilator ---
    def _hlc3(self): return [(h + l + c) / 3 for h, l, c in zip(self._h, self._l, self._c)]

    def vwap(self, p=0):
        if p:
            return self._get(("vwap", p), lambda: self._vol_weighted(self._hlc3(), p))

        def session():
            out, day, pv, vol = [], None, 0.0, 0.0
            for b, x, v in zip(self._bars, self._hlc3(), self._v):
                d = b["time"] // 86_400_000
                if d != day:
                    day, pv, vol = d, 0.0, 0.0
                pv, vol = pv + x * v, vol + v
                out.append(_ratio(pv, vol, x))
            return out
        return self._get(("vwap_session",), session)

    def volume_sma(self, p): return self._get(("volsma", p), lambda: sma(self._v, p))

    def obv(self):
        def build():
            out, cur = [0.0], 0.0
            for i in range(1, len(self._c)):
                d = self._c[i] - self._c[i - 1]
                cur += self._v[i] * ((d > 0) - (d < 0))
                out.append(cur)
            return out
        return self._get(("obv",), build)

    def mfi(self, p):
        def build():
            x = self._hlc3()
            up, dn = [0.0], [0.0]
            for i in range(1, len(x)):
                up.append(x[i] * self._v[i] if x[i] > x[i - 1] else 0.0)
                dn.append(x[i] * self._v[i] if x[i] < x[i - 1] else 0.0)
            return [_ratio(100 * a, a + b, 50.0) for a, b in zip(_window(up, p, math.fsum), _window(dn, p, math.fsum))]
        return self._get(("mfi", p), build)

    def rsi_at(self, p, off):
        def build():
            d = [b - a for a, b in zip(self._c, self._c[1:])]
            up, dn = rma([max(x, 0.0) for x in d], p), rma([max(-x, 0.0) for x in d], p)
            return [50.0] + [_ratio(100 * a, a + b, 50.0) for a, b in zip(up, dn)]
        return self._get(("rsi", p), build, off)

    def rsi(self, p): return self.rsi_at(p, 0)
    def prev_rsi(self, p): return self.rsi_at(p, 1)

    def _stoch(self, k, smooth):
        def build():
            raw = [_ratio(100 * (c - lo), hi - lo, 50.0)
                   for c, hi, lo in zip(self._c, highest(self._h, k), lowest(self._l, k))]
            return sma(raw, smooth)
        return self._s(("stoch", k, smooth), build)

    def stoch_k(self, k, smooth=1): return self._stoch(k, smooth)[self._i]

    def stoch_d(self, k, smooth=1, d=3):
        return self._get(("stoch_d", k, smooth, d), lambda: sma(self._stoch(k, smooth), d))

    def cci(self, p):
        def one(w):
            m = math.fsum(w) / len(w)
            return _ratio(w[-1] - m, 0.015 * math.fsum(abs(x - m) for x in w) / len(w))
        return self._get(("cci", p), lambda: _window(self._hlc3(), p, one))

    def mom(self, p): return self.close() - self.close_at(p)
    def roc(self, p): return _ratio(100 * self.mom(p), self.close_at(p))

    def willr(self, p):
        hi, lo = self.highest(p), self.lowest(p)
        return _ratio(-100 * (hi - self.close()), hi - lo, -50.0)

    def _macd(self, f, s, sig):
        def build():
            line = [a - b for a, b in zip(ema(self._c, f), ema(self._c, s))]
            # garis sinyal baru diseed setelah EMA lambat valid, seperti Pine
            skip = min(s - 1, len(line))
            signal = line[:skip] + ema(line[skip:], sig)
            return list(zip(line, signal))
        return self._get(("macd", f, s, sig), build)

    def macd(self, f, s, sig): return self._macd(f, s, sig)[0]
    def macd_signal(self, f, s, sig): return self._macd(f, s, sig)[1]
    def macd_hist(self, f, s, sig): return self.macd(f, s, sig) - self.macd_signal(f, s, sig)

    # --- volatilitas, kanal & tren ---
    def _tr(self):
        def build():
            pc = [self._c[0]] + self._c[:-1]
            out = [max(h - l, abs(h - p), abs(l - p)) for h, l, p in zip(self._h, self._l, pc)]
            out[0] = self._h[0] - self._l[0]
            return out
        return self._s(("tr",), build)

    def atr_at(self, p, off): return self._get(("atr", p), lambda: rma(self._tr(), p), off)
    def atr(self, p): return self.atr_at(p, 0)
    def stdev(self, p): return self._get(("stdev", p), lambda: _window(self._c, p, _pstdev))
    def highest_at(self, p, off): return self._get(("hi", p), lambda: highest(self._h, p), off)
    def highest(self, p): return self.highest_at(p, 0)
    def lowest_at(self, p, off): return self._get(("lo", p), lambda: lowest(self._l, p), off)
    def lowest(self, p): return self.lowest_at(p, 0)
    def bb_mid(self, p): return self.sma(p)
    def bb_upper(self, p, mult): return self.sma(p) + mult * self.stdev(p)
    def bb_lower(self, p, mult): return self.sma(p) - mult * self.stdev(p)
    def donchian_upper(self, p): return self.highest(p)
    def donchian_lower(self, p): return self.lowest(p)
    def donchian_mid(self, p): return (self.highest(p) + self.lowest(p)) / 2
    def keltner_upper(self, p, mult): return self.ema(p) + mult * self.atr(p)
    def keltner_lower(self, p, mult): return self.ema(p) - mult * self.atr(p)

    def _supertrend(self, p, mult):
        def build():
            self.atr(p)
            atr = self._cache[("atr", p)]
            out, d, up, lo = [], -1, 0.0, 0.0  # mulai bearish seperti ta.supertrend
            for i, c in enumerate(self._c):
                mid = (self._h[i] + self._l[i]) / 2
                nu, nl = mid + mult * atr[i], mid - mult * atr[i]
                if i:
                    pc = self._c[i - 1]
                    nu = nu if nu < up or pc > up else up
                    nl = nl if nl > lo or pc < lo else lo
                    d = (1 if c > nu else -1) if d < 0 else (-1 if c < nl else 1)
                up, lo = nu, nl
                out.append((lo if d > 0 else up, float(d)))
            return out
        return self._get(("supertrend", p, mult), build)

    def supertrend(self, p, mult): return self._supertrend(p, mult)[0]

    def supertrend_dir(self, p, mult):
        """+1 = bullish, -1 = bearish (kebalikan tanda Pine)."""
        return self._supertrend(p, mult)[1]

    def _dmi(self, p):
        def build():
            plus, minus = [], []
            for i in range(1, len(self._c)):
                u, d = self._h[i] - self._h[i - 1], self._l[i - 1] - self._l[i]
                plus.append(u if u > d and u > 0 else 0.0)
                minus.append(d if d > u and d > 0 else 0.0)
            tr = rma(self._tr()[1:], p)
            pdi = [_ratio(100 * a, t) for a, t in zip(rma(plus, p), tr)]
            mdi = [_ratio(100 * a, t) for a, t in zip(rma(minus, p), tr)]
            dx = [_ratio(100 * abs(a - b), a + b) for a, b in zip(pdi, mdi)]
            skip = min(p - 1, len(dx))  # ADX diseed setelah DI valid, seperti Pine
            adx = dx[:skip] + rma(dx[skip:], p)
            return [(0.0, 0.0, 0.0)] + list(zip(pdi, mdi, adx))
        return self._get(("dmi", p), build)

    def plus_di(self, p): return self._dmi(p)[0]
    def minus_di(self, p): return self._dmi(p)[1]
    def adx(self, p): return self._dmi(p)[2]

    # --- cross & math ---
    def crossover(self, a, b, prev_a, prev_b): return prev_a <= prev_b and a > b
    def crossunder(self, a, b, prev_a, prev_b): return prev_a >= prev_b and a < b
    def crossover_ema(self, f, s): return self.crossover(self.ema(f), self.ema(s), self.prev_ema(f), self.prev_ema(s))
    def crossunder_ema(self, f, s): return self.crossunder(self.ema(f), self.ema(s), self.prev_ema(f), self.prev_ema(s))
    def crossover_sma(self, f, s): return self.crossover(self.sma(f), self.sma(s), self.prev_sma(f), self.prev_sma(s))
    def crossunder_sma(self, f, s): return self.crossunder(self.sma(f), self.sma(s), self.prev_sma(f), self.prev_sma(s))
    def abs(self, x): return abs(x)
    def max(self, a, b): return max(a, b)
    def min(self, a, b): return min(a, b)

    # --- posisi, akun & memori ---
    def position(self): return self._side
    def is_flat(self): return self._side == 0
    def is_long(self): return self._side == 1
    def is_short(self): return self._side == -1
    def entry_price(self): return self._entry
    def bars_in_trade(self): return self._held
    def pnl_pct(self): return 100 * self._side * (self.close() / self._entry - 1) if self._side else 0.0
    def equity(self): return self._equity
    def cash(self): return self._cash
    def set(self, key, val): self._state[key] = val
    def get(self, key, default=0.0): return self._state.get(key, default)

    # --- aksi: dicatat di sini, dieksekusi engine pada open bar berikutnya ---
    def enter_long(self): self._orders.add("enter_long")
    def exit_long(self): self._orders.add("exit_long")
    def exit_short(self): self._orders.add("exit_short")
    def close_all(self): self._orders.update(("exit_long", "exit_short"))

    def enter_short(self):
        if self._allow_short:
            self._orders.add("enter_short")


def load_strategy(path, params=None):
    """Muat on_bar dari file strategi milik sendiri (kode dijalankan apa adanya, bukan sandbox).

    params menimpa konstanta tingkat modul, misalnya {"ADX_MIN": 25.0}; nama yang tidak dikenal ditolak.
    Mengembalikan (on_bar, peringatan). `math` disediakan bila strategi memakainya tanpa import.
    """
    with open(path, encoding="utf-8") as f:
        code = compile(f.read(), str(path), "exec")
    mod = types.ModuleType("strategy")
    mod.math = injected = types.ModuleType("math")
    injected.__dict__.update(math.__dict__)
    exec(code, mod.__dict__)
    if not callable(getattr(mod, "on_bar", None)):
        raise ValueError(f"{path}: tidak punya def on_bar(ctx)")
    for key, val in (params or {}).items():
        if not isinstance(mod.__dict__.get(key), (int, float)):
            raise ValueError(f"{path}: tidak punya konstanta angka {key}")
        setattr(mod, key, val)
    uses = any("math" in c.co_names for c in _codes(code))
    warn = ["memakai math tanpa import; disediakan oleh simulator"] if uses and mod.math is injected else []
    return mod.on_bar, warn


def _codes(code):
    yield code
    for c in code.co_consts:
        if isinstance(c, types.CodeType):
            yield from _codes(c)
