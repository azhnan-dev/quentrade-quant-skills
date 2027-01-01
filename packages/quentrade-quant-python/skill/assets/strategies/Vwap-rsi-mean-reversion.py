# Quentrade Signal Bot Strategy — VWAP RSI Mean Reversion (Multi-Indicator + Risk Management)
# Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot) Python 3.11 AST Sandbox.

import math

CHOP_LEN = 14
CHOP_MIN = 45.0
VWAP_LEN = 24
BAND_MULT = 1.5
RSI_LEN = 14
RSI_OS = 35.0
RSI_OB = 65.0
ATR_LEN = 14
SL_MULT = 2.0
MAX_BARS = 12


def chop(ctx, length):
    tr_sum = 0.0
    hi = ctx.high()
    lo = ctx.low()
    for k in range(length):
        hk = ctx.high_at(k)
        lk = ctx.low_at(k)
        pc = ctx.close_at(k + 1)
        tr_k = max(hk - lk, abs(hk - pc), abs(lk - pc))
        tr_sum += tr_k
        if hk > hi:
            hi = hk
        if lk < lo:
            lo = lk
    span = hi - lo
    if span <= 0.0 or tr_sum <= 0.0 or length <= 1:
        return 50.0
    return 100.0 * math.log10(tr_sum / span) / math.log10(length)


def on_bar(ctx):
    if ctx.bar_index() < max(VWAP_LEN, CHOP_LEN) + 2:
        return

    chop_val = chop(ctx, CHOP_LEN)
    vw = ctx.vwap(VWAP_LEN)
    sd = ctx.stdev(VWAP_LEN)
    upper_b = vw + BAND_MULT * sd
    lower_b = vw - BAND_MULT * sd
    r = ctx.rsi(RSI_LEN)
    pr = ctx.prev_rsi(RSI_LEN)
    atr_val = ctx.atr(ATR_LEN)
    c = ctx.close()

    long_sig = chop_val > CHOP_MIN and min(ctx.low(), ctx.low_at(1)) <= lower_b and pr < RSI_OS and r >= RSI_OS
    short_sig = chop_val > CHOP_MIN and max(ctx.high(), ctx.high_at(1)) >= upper_b and pr > RSI_OB and r <= RSI_OB

    sl = ctx.get("sl", 0.0)
    held = ctx.bars_in_trade()
    exit_long_hit = ctx.is_long() and (c >= vw or c <= sl or held >= MAX_BARS)
    exit_short_hit = ctx.is_short() and (c <= vw or c >= sl or held >= MAX_BARS)

    # Exit menang atas sinyal masuk yang searah dengan posisi.
    if long_sig and not exit_long_hit:
        if ctx.is_short():
            ctx.exit_short()
        if not ctx.is_long():
            risk = max(SL_MULT * atr_val, c * 0.002)
            ctx.set("sl", c - risk)
            ctx.enter_long()
    elif short_sig and not exit_short_hit:
        if ctx.is_long():
            ctx.exit_long()
        if not ctx.is_short():
            risk = max(SL_MULT * atr_val, c * 0.002)
            ctx.set("sl", c + risk)
            ctx.enter_short()
    else:
        if exit_long_hit:
            ctx.exit_long()
        if exit_short_hit:
            ctx.exit_short()
