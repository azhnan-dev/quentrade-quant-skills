# Quentrade Signal Bot Strategy — Choppiness Index (CHOP Regime Breakout)
# Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot) Python 3.11 AST Sandbox.

import math

LENGTH = 14


def _chop(ctx, shift, length):
    tr_sum = 0.0
    hi = ctx.high_at(shift)
    lo = ctx.low_at(shift)
    for k in range(length):
        idx_k = shift + k
        hk = ctx.high_at(idx_k)
        lk = ctx.low_at(idx_k)
        pc = ctx.close_at(idx_k + 1)
        tr_k = max(hk - lk, abs(hk - pc), abs(lk - pc))
        tr_sum += tr_k
        if hk > hi:
            hi = hk
        if lk < lo:
            lo = lk
    span = hi - lo
    if span <= 0.0 or tr_sum <= 0.0 or length <= 1:
        return 50.0
    return 100.0 * math.log(tr_sum / span) / math.log(float(length))


def on_bar(ctx):
    if ctx.bar_index() < LENGTH + 2:
        return

    ci = _chop(ctx, 0, LENGTH)
    prev_ci = _chop(ctx, 1, LENGTH)
    ma = ctx.sma(LENGTH)
    prev_ma = ctx.sma_at(LENGTH, 1)
    c = ctx.close()
    prev_c = ctx.close_at(1)

    bull_now = ci < 50.0 and c > ma
    prev_bull = prev_ci < 50.0 and prev_c > prev_ma
    bear_now = ci < 50.0 and c < ma
    prev_bear = prev_ci < 50.0 and prev_c < prev_ma

    long_sig = bull_now and not prev_bull
    short_sig = bear_now and not prev_bear

    if long_sig:
        if ctx.is_short():
            ctx.exit_short()
        if not ctx.is_long():
            ctx.enter_long()
    elif short_sig:
        if ctx.is_long():
            ctx.exit_long()
        if not ctx.is_short():
            ctx.enter_short()
    elif ctx.is_long() and (ci > 61.8 or c < ma):
        ctx.exit_long()
    elif ctx.is_short() and (ci > 61.8 or c > ma):
        ctx.exit_short()
