# Quentrade Signal Bot Strategy — Volatility Cones Contraction Breakout
# Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot) Python 3.11 AST Sandbox.

import math

SHORT_WIN = 10
LONG_WIN = 60


def _realized_vol(ctx, length):
    mean_ret = 0.0
    for i in range(length):
        p1 = max(ctx.close_at(i), 1e-9)
        p0 = max(ctx.close_at(i + 1), 1e-9)
        mean_ret += math.log(p1 / p0)
    mean_ret /= float(length)

    var_sum = 0.0
    for i in range(length):
        p1 = max(ctx.close_at(i), 1e-9)
        p0 = max(ctx.close_at(i + 1), 1e-9)
        r = math.log(p1 / p0) - mean_ret
        var_sum += r * r
    return math.sqrt(max(var_sum / float(length), 0.0))


def on_bar(ctx):
    if ctx.bar_index() < LONG_WIN + 3:
        return

    vol_short = _realized_vol(ctx, SHORT_WIN)
    vol_long = max(_realized_vol(ctx, LONG_WIN), 1e-9)
    cone_ratio = vol_short / vol_long

    close = ctx.close()
    upper = ctx.bb_upper(20, 1.8)
    lower = ctx.bb_lower(20, 1.8)
    mid = ctx.bb_mid(20)

    if cone_ratio < 0.85 and close > upper:
        if ctx.is_short():
            ctx.exit_short()
        if not ctx.is_long():
            ctx.enter_long()
    elif cone_ratio < 0.85 and close < lower:
        if ctx.is_long():
            ctx.exit_long()
        if not ctx.is_short():
            ctx.enter_short()
    elif ctx.is_long() and close < mid:
        ctx.exit_long()
    elif ctx.is_short() and close > mid:
        ctx.exit_short()
