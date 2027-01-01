"""Backtest bar demi bar yang konservatif, satu posisi.

run()          : sinyal sederhana berbasis fraksi stop/target, notional 1x ekuitas, TANPA funding dan likuidasi.
run_strategy() : strategi Quentrade `on_bar(ctx)` dengan komisi, slippage, funding, leverage dan likuidasi.

Untuk run():
bars   : list dict {open, high, low, close}
signal : fungsi(bars_sampai_sekarang) -> None atau {"side": 1|-1, "stop": frac, "target": frac, "max_bars": int}
Sinyal dibaca pada close bar i, diisi di open bar i+1. Bila stop dan target
kena di bar yang sama, stop dianggap lebih dulu.
"""
from strategy_ctx import StrategyCtx


def run(bars, signal, fee=0.0005, slippage=0.0002):
    trades, pos, pending = [], None, None
    for i, bar in enumerate(bars):
        if pending and pos is None:
            side = pending["side"]
            entry = bar["open"] * (1 + side * slippage)
            pos = dict(pending, entry=entry, bars=0, i=i)
            pending = None
        if pos:
            side, entry = pos["side"], pos["entry"]
            stop = entry * (1 - side * pos["stop"])
            target = entry * (1 + side * pos["target"])
            pos["bars"] += 1
            exit_px = why = None
            if (bar["low"] <= stop) if side == 1 else (bar["high"] >= stop):
                # gap melewati stop: isi di open, bukan di harga stop
                exit_px = min(stop, bar["open"]) if side == 1 else max(stop, bar["open"])
                why = "stop"
            elif (bar["high"] >= target) if side == 1 else (bar["low"] <= target):
                exit_px, why = target, "target"
            elif pos["bars"] >= pos.get("max_bars", 10 ** 9) or i == len(bars) - 1:
                exit_px, why = bar["close"], "time" if i < len(bars) - 1 else "end"
            if why:
                exit_px *= 1 - side * slippage
                gross = side * (exit_px - entry) / entry
                net = gross - fee - fee * exit_px / entry
                trades.append({"entry_i": pos["i"], "exit_i": i, "side": side, "ret": net, "why": why})
                pos = None
        if pos is None and i < len(bars) - 1:
            pending = signal(bars[: i + 1])
    return trades


def liquidation_price(side, entry, qty, margin, mmr):
    """Harga saat margin + PnL = mmr * notional (isolated, one-way). None bila tidak mungkin tercapai."""
    px = (qty * entry - margin) / (qty * (1 - mmr)) if side == 1 else (qty * entry + margin) / (qty * (1 + mmr))
    return px if px > 0 else None


def run_strategy(bars, on_bar, fee=0.0005, slippage=0.0002, funding=(), leverage=1.0, size_pct=0.95,
                 mmr=0.005, capital=1000.0, market="futures"):
    """Jalankan on_bar(ctx) pada setiap close; order diisi di open bar berikutnya.

    bars    : dict {time (ms, waktu open), open, high, low, close, volume[, mark_open, mark_high, mark_low]}
    funding : iterable (time_ms, rate) terurut. rate > 0 berarti long membayar short.
    fee, slippage, mmr : fraksi per sisi, misalnya 0.0005 = 5 bps.
    margin  = size_pct * ekuitas (dipangkas agar fee entry tetap terbayar); notional = margin * leverage.

    Urutan di dalam bar: funding tepat di open -> cek gap likuidasi -> isi order -> funding di tengah bar
    -> cek likuidasi intrabar -> on_bar di close. Funding dinilai dengan mark open bar tersebut.
    Likuidasi menghanguskan seluruh margin isolated; `ret` adalah PnL bersih / ekuitas sebelum entry.
    Mengembalikan {"trades": [...], "equity": [ekuitas mark-to-market tiap close]}.
    """
    if market not in ("futures", "spot"):
        raise ValueError("market harus futures atau spot")
    futures = market == "futures"
    if not futures and (leverage != 1 or funding):
        raise ValueError("spot tidak memakai leverage atau funding")
    if min(fee, slippage) < 0 or not 0 <= mmr < 1 or not 0 < size_pct <= 1 or capital <= 0 or leverage < 1:
        raise ValueError("parameter biaya/ukuran tidak valid")
    if futures and 1 / leverage <= mmr:
        raise ValueError("leverage terlalu tinggi untuk mmr ini: posisi langsung terlikuidasi")
    times = [b.get("time") for b in bars]
    funding = list(funding)
    if funding and None in times:
        raise ValueError("bar wajib punya 'time' bila funding dipakai")
    for seq in (times if None not in times else [], [t for t, _ in funding]):
        if any(b <= a for a, b in zip(seq, seq[1:])):
            raise ValueError("bar dan funding harus terurut waktu tanpa duplikat")

    ctx = StrategyCtx(bars, allow_short=futures)
    trades, curve, equity, pos = [], [], float(capital), None
    leave, enter, f = False, 0, 0
    last = len(bars) - 1

    def settle(i, raw, why):
        """Tutup posisi pada harga pasar `raw`. Identitas: pnl = gross - slippage - fee + funding - liquidation_fee."""
        nonlocal equity, pos
        side, qty = pos["side"], pos["qty"]
        liquidated = why == "liquidation"
        px = raw if liquidated else raw * (1 - side * slippage)
        exit_fee = 0.0 if liquidated else fee * qty * px
        realized = side * qty * (px - pos["entry"])
        # sisa margin diambil bursa; negatif berarti kerugian di luar margin ditanggung insurance fund
        liq_fee = pos["margin"] + pos["funding"] + realized if liquidated else 0.0
        pnl = realized - pos["entry_fee"] - exit_fee + pos["funding"] - liq_fee
        before = equity
        equity += pnl
        trades.append({
            "entry_i": pos["i"], "exit_i": i, "entry_time": bars[pos["i"]].get("time"), "exit_time": bars[i].get("time"),
            "side": side, "qty": qty, "entry": pos["entry"], "exit": px, "why": why,
            "gross": side * qty * (raw - pos["raw"]),
            "slippage": qty * (abs(pos["entry"] - pos["raw"]) + abs(px - raw)),
            "fee": pos["entry_fee"] + exit_fee, "funding": pos["funding"], "liquidation_fee": liq_fee,
            "pnl": pnl, "ret": pnl / before, "equity": equity,
        })
        pos = None

    def liq_px(credit):
        return liquidation_price(pos["side"], pos["entry"], pos["qty"], pos["margin"] + credit, mmr)

    def hit(px, level):
        return level is not None and pos["side"] * (px - level) <= 0

    for i, bar in enumerate(bars):
        o = bar["open"]
        m_open = bar.get("mark_open", o)
        m_worst = {1: bar.get("mark_low", bar["low"]), -1: bar.get("mark_high", bar["high"])}
        t = times[i]

        # 1. funding sampai tepat di open ditanggung posisi yang dibawa dari bar sebelumnya
        while f < len(funding) and funding[f][0] <= t:
            if pos:
                pos["funding"] -= pos["side"] * funding[f][1] * pos["qty"] * m_open
            f += 1
        # 2. gap melewati harga likuidasi terjadi sebelum order sempat terisi
        if pos and futures and hit(m_open, liq_px(pos["funding"])):
            settle(i, o, "liquidation")
            leave = False
        # 3. isi order dari close sebelumnya
        if pos and leave:
            settle(i, o, "signal")
        if enter and pos is None and equity > 0:
            entry = o * (1 + enter * slippage)
            margin = min(size_pct * equity, equity / (1 + leverage * fee))
            qty = margin * leverage / entry
            pos = {"side": enter, "qty": qty, "entry": entry, "raw": o, "margin": margin, "i": i,
                   "entry_fee": fee * qty * entry, "funding": 0.0}
        # 4. funding di tengah bar; kredit yang belum tentu datang lebih dulu tidak dipakai menolak likuidasi
        if pos:
            worst_credit = pos["funding"]
            end = times[i + 1] if i < last else (t + (t - times[i - 1]) if funding and i else None)
            g = f
            while end is not None and g < len(funding) and funding[g][0] < end:
                pos["funding"] -= pos["side"] * funding[g][1] * pos["qty"] * m_open
                worst_credit = min(worst_credit, pos["funding"])
                g += 1
            f = g
            level = liq_px(worst_credit) if futures else None
            if hit(m_worst[pos["side"]], level):
                settle(i, level, "liquidation")
        # 5. bar terakhir ditutup paksa supaya semua biaya terhitung
        if pos and i == last:
            settle(i, bar["close"], "end")

        value = equity
        if pos:
            value += pos["side"] * pos["qty"] * (bar["close"] - pos["entry"]) - pos["entry_fee"] + pos["funding"]
        curve.append(value)
        leave, enter = False, 0
        if i < last:
            ctx._begin(i, pos["side"] if pos else 0, pos["entry"] if pos else 0.0, i - pos["i"] + 1 if pos else 0,
                       value, equity - (pos["margin"] + pos["entry_fee"] if pos else 0.0))
            on_bar(ctx)
            leave, enter = ctx._decision()
    return {"trades": trades, "equity": curve}


def walk_forward(n, train, test, embargo=0):
    """Hasilkan (range_train, range_test) berurutan dengan jeda embargo."""
    if min(train, test) <= 0 or embargo < 0:
        raise ValueError("train/test harus > 0 dan embargo >= 0")
    start = 0
    while start + train + embargo + test <= n:
        first = start + train + embargo
        yield range(start, start + train), range(first, first + test)
        start += test
