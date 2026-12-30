# Quentrade Signal Bot Strategy — BBTrend Zero-Line Crossover
# Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot) Python 3.11 AST Sandbox.

import math

SHORT_LEN = 20
LONG_LEN = 50
STDDEV_MULT = 2.0


def _bb_bands(ctx, shift, length, mult):
    total = 0.0
    for k in range(length):
        total += ctx.close_at(shift + k)
    mid = total / float(length)
    var_acc = 0.0
    for k in range(length):
        d = ctx.close_at(shift + k) - mid
        var_acc += d * d
    sd = math.sqrt(var_acc / float(length)) * mult
    return mid, mid + sd, mid - sd


def _bb_trend(ctx, shift):
    s_mid, s_up, s_lo = _bb_bands(ctx, shift, SHORT_LEN, STDDEV_MULT)
    _, l_up, l_lo = _bb_bands(ctx, shift, LONG_LEN, STDDEV_MULT)
    if s_mid == 0.0:
        return 0.0
    return (abs(s_lo - l_lo) - abs(s_up - l_up)) / s_mid * 100.0


def on_bar(ctx):
    if ctx.bar_index() < max(SHORT_LEN, LONG_LEN):
        return

    bbt_now = _bb_trend(ctx, 0)
    bbt_prev = _bb_trend(ctx, 1)

    if bbt_prev <= 0.0 and bbt_now > 0.0:
        if ctx.is_short():
            ctx.exit_short()
        if not ctx.is_long():
            ctx.enter_long()
    elif bbt_prev >= 0.0 and bbt_now < 0.0:
        if ctx.is_long():
            ctx.exit_long()
        if not ctx.is_short():
            ctx.enter_short()
