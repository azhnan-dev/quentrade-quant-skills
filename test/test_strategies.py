"""Uji logika posisi kelima strategi di strategy/{python,rust,pine-script}.

Nilai indikator dipasok dari skenario, jadi yang diuji adalah keputusan entry/exit, bukan rumus indikator bawaan
Quentrade atau TradingView, dan bukan keuntungan strategi.

- Python: on_bar(ctx) dijalankan langsung.
- Rust  : sumber asli dikompilasi dengan rustc; helper diberi parameter ctx karena DSL memakainya secara implisit.
- Pine  : bagian keputusan diterjemahkan baris demi baris ke Python (TradingView tidak bisa dipanggil dari CI).
"""
import math
import os
import pathlib
import random
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[1] / "strategy"
TREND, SQUEEZE, VWAP, ICHI, EMA = NAMES = [
    "Trend-breakout-atr",
    "Volatility-squeeze-momentum",
    "Vwap-rsi-mean-reversion",
    "Ichimoku-supertrend-flow",
    "Ema-adx-chop-regime",
]
WARMUP = 90
FLAT = {"high": 100.5, "low": 99.5, "close": 100.0, "volume": 100.0, "atr:14": 1.0}
BB_U, BB_L, KC_U, KC_L = "bb_upper:20,2.0", "bb_lower:20,2.0", "keltner_upper:20,1.5", "keltner_lower:20,1.5"
HIST, ST = "macd_hist:12,26,9", "supertrend_dir:10,3.0"

# Nilai netral tiap strategi: tidak menghasilkan sinyal apa pun.
NEUTRAL = {
    TREND: {"adx:14": 0.0, "plus_di:14": 20.0, "minus_di:14": 20.0},
    SQUEEZE: {"ema:50": 100.0, BB_U: 104.0, BB_L: 96.0, KC_U: 103.0, KC_L: 97.0, HIST: 0.0},
    VWAP: {"vwap:24": 100.0, "stdev:24": 2.0, "rsi:14": 50.0},
    ICHI: {ST: 1.0, "mfi:14": 50.0},
    EMA: {"ema:21": 100.0, "ema:55": 100.0, "adx:14": 30.0, "volume_sma:20": 100.0},
}
# Kunci yang bertukar atau berbalik saat skenario long dicerminkan menjadi short.
SWAP = {"high": "low", "plus_di:14": "minus_di:14", BB_U: BB_L, KC_U: KC_L}
SWAP.update({v: k for k, v in list(SWAP.items())})
MIRROR_AROUND = {"rsi:14": 100.0, "mfi:14": 100.0, HIST: 0.0, ST: 0.0}
UNCHANGED = {"volume", "atr:14", "adx:14", "stdev:24", "volume_sma:20", "plus_di:14", "minus_di:14"}


def mirror(bar):
    out = {}
    for k, v in bar.items():
        out[SWAP.get(k, k)] = v if k in UNCHANGED else MIRROR_AROUND.get(k, 200.0) - v
    return out


def flip(action):
    return action.replace("long", "#").replace("short", "long").replace("#", "short")


# --- Python -------------------------------------------------------------------------------------------------------
class Ctx:
    def __init__(self, bars):
        self.bars, self.i, self.pos, self.entry_bar, self.mem, self.acts = bars, 0, 0, 0, {}, []

    def _at(self, key, off=0):
        assert off >= 0, f"look-ahead: {key}"
        return self.bars[self.i - off][key]

    def __getattr__(self, name):
        if name in ("close", "high", "low", "volume"):
            return lambda: self._at(name)
        if name in ("close_at", "high_at", "low_at", "volume_at"):
            return lambda off: self._at(name[:-3], off)
        if name in ("enter_long", "exit_long", "enter_short", "exit_short"):
            return lambda: self.acts.append(name)
        return lambda *args: self._at(name + ":" + ",".join(map(repr, args)))

    bar_index = lambda self: self.i
    ema_at = lambda self, p, off: self._at(f"ema:{p}", off)
    prev_rsi = lambda self, p: self._at(f"rsi:{p}", 1)
    highest_at = lambda self, p, off: max(self._at("high", off + k) for k in range(p))
    lowest_at = lambda self, p, off: min(self._at("low", off + k) for k in range(p))
    crossover = staticmethod(lambda a, b, pa, pb: pa <= pb and a > b)
    crossunder = staticmethod(lambda a, b, pa, pb: pa >= pb and a < b)
    get = lambda self, k, d=None: self.mem.get(k, d)
    set = lambda self, k, v: self.mem.__setitem__(k, v)
    is_long = lambda self: self.pos > 0
    is_short = lambda self: self.pos < 0
    bars_in_trade = lambda self: self.i - self.entry_bar if self.pos else 0


def settle(state, i, acts, log):
    """Aksi baru berlaku setelah bar selesai."""
    for a in acts:
        log.append(f"{i}:{a}")
        state.pos = {"enter_long": 1, "enter_short": -1}.get(a, 0)
        if a.startswith("enter"):
            state.entry_bar = i


def run_python(name, bars):
    ns = {}
    exec(compile((ROOT / f"python/{name}.py").read_text(), f"{name}.py", "exec"), ns)
    ctx, log = Ctx(bars), []
    for ctx.i in range(len(bars)):
        ctx.acts = []
        ns["on_bar"](ctx)
        settle(ctx, ctx.i, ctx.acts, log)
    return log


# --- Pine ---------------------------------------------------------------------------------------------------------
class Strategy:
    long, short = 1, -1

    def __init__(self):
        self.pos, self.entry_bar, self.orders = 0, 0, []

    position_size = property(lambda self: self.pos)
    close = lambda self, oid: self.orders.append({"L": "exit_long", "S": "exit_short"}[oid])
    entry = lambda self, oid, side: self.orders.append("enter_long" if side > 0 else "enter_short")


class Alert:
    freq_once_per_bar_close = None

    def __init__(self):
        self.sent = []

    def __call__(self, msg, freq):
        self.sent.append(msg.replace("entry", "enter"))


def translate_pine(src):
    out, started = [], False
    for line in src.splitlines():
        started = started or line.startswith("var ")
        if not (started or line.startswith("bool ")) or not line.strip() or line.startswith(("plot(", "//")):
            continue
        indent, code = re.match(r"(\s*)(.*)", line).groups()
        var = re.match(r"var \w+ (\w+)\s*= na$", code)
        if var:
            out.append(f"{var[1]} = env.get('{var[1]}', nan)")
            continue
        code = re.sub(r"^(bool|float|int) ", "", code).replace(":=", "=")
        code = re.sub(r"\b(\w+)\[1\]", r"prev['\1']", code)
        code = re.sub(r"^(\w+\s*=) (.+) \? (.+) : (.+)$", r"\1 (\3) if (\2) else (\4)", code)
        code = re.sub(r"\bna\b(?!\()", "nan", code).replace("else if ", "elif ")
        if re.match(r"(if|elif|else)\b", code):
            code += ":"
        out.append(indent + code)
    return "\n".join(out)


def pine_inputs(name, bars, i):
    """Nilai indikator dengan nama variabel Pine; default input() sama dengan konstanta Python/Rust."""
    b = bars[i]
    hi = lambda n, off: max(x["high"] for x in bars[i - off - n + 1 : i - off + 1])
    lo = lambda n, off: min(x["low"] for x in bars[i - off - n + 1 : i - off + 1])
    mid = lambda n, off: (hi(n, off) + lo(n, off)) * 0.5
    env = {k: b[k] for k in ("high", "low", "close", "volume")}
    env.update(bar_index=i, atrVal=b["atr:14"])
    if name == TREND:
        win = bars[i - 19 : i + 1]
        mfv = sum((2 * x["close"] - x["low"] - x["high"]) / (x["high"] - x["low"]) * x["volume"] for x in win)
        env.update(adxVal=b["adx:14"], plusDI=b["plus_di:14"], minusDI=b["minus_di:14"], donchHi=hi(20, 1),
                   donchLo=lo(20, 1), cmfVal=mfv / sum(x["volume"] for x in win))
    elif name == SQUEEZE:
        env.update(emaBias=b["ema:50"], bbU=b[BB_U], bbL=b[BB_L], kcU=b[KC_U], kcL=b[KC_L], hist=b[HIST])
    elif name == VWAP:
        tr = sum(max(bars[k]["high"], bars[k - 1]["close"]) - min(bars[k]["low"], bars[k - 1]["close"])
                 for k in range(i - 13, i + 1))
        vw, sd = b["vwap:24"], b["stdev:24"]
        env.update(chopVal=100 * math.log10(tr / (hi(14, 0) - lo(14, 0))) / math.log10(14), vw=vw,
                   upperB=vw + 1.5 * sd, lowerB=vw - 1.5 * sd, rsiVal=b["rsi:14"])
    elif name == ICHI:
        a, s = (mid(9, 26) + mid(26, 26)) * 0.5, mid(52, 26)
        env.update(cloudTop=max(a, s), cloudBot=min(a, s), tvStDir=-b[ST], mfiVal=b["mfi:14"])
    else:
        env.update(fastEma=b["ema:21"], slowEma=b["ema:55"], adxVal=b["adx:14"], volMa=b["volume_sma:20"])
    return env


def pine_defaults(src):
    pat = r'^(\w+)\s*= input\.(?:int|float)\(([\d.]+),'
    return {k: float(v) if "." in v else int(v) for k, v in re.findall(pat, src, re.M)}


def run_pine(name, bars, market="futures"):
    src = (ROOT / f"pine-script/{name}.pine").read_text()
    code = compile(translate_pine(src), f"{name}.pine", "exec")
    strat, log = Strategy(), []
    base = pine_defaults(src)
    base.update(nan=math.nan, na=lambda x: x != x, nz=lambda x, d=0: d if x != x else x, true=True, false=False,
                barstate=type("B", (), {"isconfirmed": True}), strategy=strat, qtMarket=market,
                f_qt_msg=lambda action, *_: action,
                math=type("M", (), {"max": staticmethod(max), "min": staticmethod(min)}))
    env = {}
    for i in range(80, len(bars)):  # sebelum bar 80 riwayat Ichimoku belum lengkap
        prev = env
        env = {**prev, **base, **pine_inputs(name, bars, i)}
        prev = {**{k: math.nan for k in re.findall(r"(\w+)\[1\]", src)}, **prev}
        strat.orders, alert = [], Alert()
        env.update(prev=prev, env=env, alert=alert)
        exec(code, env)
        env.pop("prev")
        env.pop("env")
        assert strat.orders == alert.sent, f"{name}: order Pine {strat.orders} beda dengan alert {alert.sent}"
        settle(strat, i, strat.orders, log)
    return log


# --- Rust ---------------------------------------------------------------------------------------------------------
def rust_module(name):
    src = (ROOT / f"rust/{name}.rs").read_text()
    for fn in re.findall(r"^fn (\w+)\(", src, re.M):
        if fn != "on_bar":
            src = re.sub(rf"\b{fn}\(", f"{fn}(ctx, ", src)
            src = src.replace(f"fn {fn}(ctx, ", f"fn {fn}(ctx: &mut StrategyCtx, ")
    return src.replace("fn on_bar(", "pub fn on_bar(")


def run_rust(cases):
    mods = "".join(f"mod s{i} {{ use super::*;\n{rust_module(n)}\n}}\n" for i, n in enumerate(NAMES))
    arms = "".join(f'"{n}" => s{i}::on_bar(ctx),' for i, n in enumerate(NAMES))
    harness = (pathlib.Path(__file__).parent / "strategy_harness.rs").read_text()
    run = f"fn run(name: &str, ctx: &mut StrategyCtx) {{ match name {{ {arms} _ => panic!() }} }}"
    with tempfile.TemporaryDirectory() as tmp:
        tmp = pathlib.Path(tmp)
        (tmp / "main.rs").write_text(harness.replace("/*STRATEGIES*/", mods + run))
        subprocess.run(["rustc", "--edition", "2021", "-o", str(tmp / "main"), str(tmp / "main.rs")], check=True)
        with open(tmp / "cases.txt", "w") as f:
            for name, bars in cases:
                keys = list(bars[0])
                print(f"{name} {len(bars)}", " ".join(keys), sep="\n", file=f)
                for b in bars:
                    print(*(repr(b[k]) for k in keys), file=f)
        out = subprocess.run([str(tmp / "main"), str(tmp / "cases.txt")], check=True, capture_output=True, text=True)
    return [line.split() for line in out.stdout.split("\n")[: len(cases)]]


# --- Skenario (ditulis untuk long; versi short dibuat dengan cermin) --------------------------------------------------
def px(close, high=None, low=None, **kw):
    return {"close": close, "high": close if high is None else high, "low": close - 1 if low is None else low, **kw}


UP = {"adx:14": 30.0, "plus_di:14": 30.0, "minus_di:14": 10.0, "volume": 1000.0}  # Trend: syarat breakout naik
SQZ = {BB_U: 102.0, BB_L: 98.0}
OVERSOLD = [px(97.0, 97.5, 96.5, **{"rsi:14": 30.0}), px(97.0, 97.5, 96.5, **{"rsi:14": 40.0})]
CROSS = {"ema:21": 101.0, "volume": 200.0}
HELD = {"ema:21": 101.0}
FLOW = {"mfi:14": 60.0}


def down(bar):
    """Bar entry berlawanan arah (untuk skenario balik arah)."""
    return mirror(bar)


# (strategi, nama, bar setelah warm-up, aksi yang diharapkan; indeks relatif terhadap bar pertama setelah warm-up)
SCENARIOS = [
    # Cacat 1: exit wajib jalan walau sinyal masuk searah masih aktif.
    (TREND, "TP saat breakout masih aktif", [px(102.0, **UP), px(110.0, **UP)], ["0:enter_long", "1:exit_long"]),
    (SQUEEZE, "TP saat squeeze menyala lagi",
     [SQZ, px(102.0, **{HIST: 1.0}), px(103.0, **SQZ, **{HIST: 1.0}), px(108.0, **{HIST: 2.0})],
     ["1:enter_long", "3:exit_long"]),
    (VWAP, "time stop saat sinyal RSI muncul lagi",
     OVERSOLD + [px(97.0, 97.5, 96.5)] * 10 + OVERSOLD, ["1:enter_long", "13:exit_long"]),
    (ICHI, "stop saat harga baru keluar dari awan",
     [px(100.0, 125.0, 99.5)] + [{}] * 19 + [px(110.0, **FLOW)] + [px(108.0, 108.5, 95.0)] * 57 + [px(107.0, **FLOW)],
     ["20:enter_long", "78:exit_long"]),
    (EMA, "TP saat EMA menyilang lagi",
     [px(100.0, **CROSS), px(101.0), px(104.0, **CROSS)], ["0:enter_long", "2:exit_long"]),
    # Cacat 2: stop yang digeser pada bar ini baru berlaku pada bar berikutnya.
    (TREND, "trailing stop berlaku bar berikutnya",
     [px(102.0, **UP), px(105.0, 108.0, 103.0), px(105.5, 106.0, 105.0)], ["0:enter_long", "2:exit_long"]),
    (EMA, "break-even berlaku bar berikutnya",
     [px(100.0, **CROSS), px(99.8, 102.0, 99.0, **HELD), px(99.9, 100.0, 99.5, **HELD)],
     ["0:enter_long", "2:exit_long"]),
    # Perilaku dasar yang tidak boleh berubah.
    (TREND, "stop awal", [px(102.0, **UP), px(99.9)], ["0:enter_long", "1:exit_long"]),
    (TREND, "TP tanpa sinyal", [px(102.0, **UP), px(109.0)], ["0:enter_long", "1:exit_long"]),
    (TREND, "tidak menambah posisi", [px(102.0, **UP), px(103.0, **UP)], ["0:enter_long"]),
    (TREND, "balik arah", [px(102.0, **UP), down(px(103.0, **{**UP, "volume": 5000.0}))],
     ["0:enter_long", "1:exit_long", "1:enter_short"]),
    (SQUEEZE, "stop", [SQZ, px(102.0, **{HIST: 1.0}), px(100.1)], ["1:enter_long", "2:exit_long"]),
    (SQUEEZE, "momentum habis", [SQZ, px(102.0, **{HIST: 1.0}), px(102.0, **{HIST: -1.0})],
     ["1:enter_long", "2:exit_long"]),
    (SQUEEZE, "balik arah", [SQZ, px(102.0, **{HIST: 1.0}), px(102.0, **SQZ), down(px(102.0, **{HIST: 1.0}))],
     ["1:enter_long", "3:exit_long", "3:enter_short"]),
    (VWAP, "TP di VWAP", OVERSOLD + [px(100.0)], ["1:enter_long", "2:exit_long"]),
    (VWAP, "stop", OVERSOLD + [px(94.9)], ["1:enter_long", "2:exit_long"]),
    (VWAP, "time stop", OVERSOLD + [px(97.0)] * 13, ["1:enter_long", "13:exit_long"]),
    (ICHI, "Supertrend berbalik", [px(103.0, **FLOW), px(103.0, **{ST: -1.0})], ["0:enter_long", "1:exit_long"]),
    (ICHI, "stop", [px(103.0, **FLOW), px(100.4)], ["0:enter_long", "1:exit_long"]),
    (ICHI, "balik arah", [px(103.0, **FLOW), down(px(103.0, **FLOW, **{ST: 1.0}))],
     ["0:enter_long", "1:exit_long", "1:enter_short"]),
    (EMA, "stop", [px(100.0, **CROSS), px(98.4, **HELD)], ["0:enter_long", "1:exit_long"]),
    (EMA, "TP", [px(100.0, **CROSS), px(103.8, **HELD)], ["0:enter_long", "1:exit_long"]),
    (EMA, "balik arah", [px(100.0, **CROSS), down(px(100.0, **CROSS))],
     ["0:enter_long", "1:exit_long", "1:enter_short"]),
]


def fuzz_bars(name, n, rng):
    """Jalan acak dengan indikator acak: hanya untuk membandingkan keputusan ketiga bahasa."""
    bars, c = [{**FLAT, **NEUTRAL[name]} for _ in range(WARMUP)], 100.0
    for _ in range(n):
        o, c = c, c + rng.gauss((100 - c) * 0.02, 1.0)
        u = rng.uniform
        b = {"high": max(o, c) + u(0.01, 0.5), "low": min(o, c) - u(0.01, 0.5), "close": c, "volume": u(50, 300),
             "atr:14": u(0.3, 1.2)}
        b.update({
            TREND: lambda: {"adx:14": u(15, 50), "plus_di:14": u(5, 40), "minus_di:14": u(5, 40)},
            SQUEEZE: lambda: {"ema:50": u(97, 103), BB_U: u(102, 104), BB_L: u(96, 98), KC_U: 103.5, KC_L: 96.5,
                              HIST: u(-1, 1)},
            VWAP: lambda: {"vwap:24": 100.0 + u(-1, 1), "stdev:24": u(0.5, 2), "rsi:14": u(20, 80)},
            ICHI: lambda: {ST: rng.choice([1.0, 1.0, -1.0]) * (1 if c > 100 else -1), "mfi:14": u(30, 70)},
            EMA: lambda: {"ema:21": rng.choice([99.0, 100.0, 101.0]), "ema:55": 100.0, "adx:14": u(15, 50),
                          "volume_sma:20": 100.0},
        }[name]())
        bars.append(b)
    return bars


def main():
    cases, labels, expected = [], [], []
    for name, label, steps, want in SCENARIOS:
        neutral = {**FLAT, **NEUTRAL[name]}
        bars = [neutral] * WARMUP + [{**neutral, **s} for s in steps]
        want = [(int(w.split(":")[0]) + WARMUP, w.split(":")[1]) for w in want]
        for side in ("long", "short"):
            short = side == "short"
            cases.append((name, [mirror(b) for b in bars] if short else bars))
            labels.append(f"{name} / {label} / {side}")
            expected.append([f"{i}:{flip(a) if short else a}" for i, a in want])
    rng = random.Random(7)
    for name in NAMES:
        cases.append((name, fuzz_bars(name, 3000, rng)))
        labels.append(f"{name} / acak")
        expected.append(None)

    runners = {"python": lambda: [attempt(run_python, c) for c in cases],
               "pine": lambda: [attempt(run_pine, c) for c in cases]}
    if shutil.which("rustc"):
        runners["rust"] = lambda: run_rust(cases)
    elif os.environ.get("CI"):
        sys.exit("rustc wajib ada di CI untuk menguji strategi Rust")
    else:
        print("PERINGATAN: rustc tidak ada, strategi Rust TIDAK diuji")
    results = {lang: fn() for lang, fn in runners.items()}

    failures = []
    for i, label in enumerate(labels):
        want = expected[i]
        if want is None:
            want = results["pine"][i]
            seen = {a.split(":")[1] for a in want}
            if len(seen) != 4 or len(want) < 100:
                failures.append(f"{label}: data acak kurang menjangkau aksi ({len(want)} aksi, {seen})")
        for lang, res in results.items():
            if res[i] != want:
                got = res[i]
                k = 0
                if isinstance(got, list):  # tampilkan mulai dari perbedaan pertama
                    k = next((k for k, (a, b) in enumerate(zip(got, want)) if a != b), min(len(got), len(want)))
                    got = got[k : k + 3]
                failures.append(f"[{lang}] {label}: harap {want[k : k + 3]}, dapat {got}")
    for name in NAMES:  # dua galat kompilasi yang dilaporkan validator TradingView
        src = (ROOT / f"pine-script/{name}.pine").read_text()
        header = src[src.index("strategy(") : src.index("\n)\n")]
        if re.search(r"^\s*timeframe(_gaps)?=", header, re.M):
            failures.append(f"[pine] {name}: strategy() tidak menerima argumen timeframe/timeframe_gaps")
        for var in re.findall(r"nz\((\w+)\[1\]", src):
            if re.search(rf"^bool {var}\b", src, re.M):
                failures.append(f"[pine] {name}: nz() tidak menerima bool ({var}) di Pine v6")
    for name, bars in cases[-len(NAMES):]:
        if any("enter_short" in a for a in run_pine(name, bars, "spot")):
            failures.append(f"[pine] {name}: membuka short di pasar spot")
    print("\n".join(failures))
    if failures:
        sys.exit(f"{len(failures)} kegagalan")
    print(f"strategi ok: {len(cases)} kasus x {', '.join(results)}")


def attempt(fn, case):
    try:
        return fn(*case)
    except NameError as e:
        return f"NameError: {e}"


if __name__ == "__main__":
    main()
