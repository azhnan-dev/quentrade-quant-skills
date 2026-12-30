# Quentrade Signal Bot Strategy — Advance-Decline Line (OHLCV Breadth Proxy)
# Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot) Python 3.11 AST Sandbox.

import math

WINDOW = 20
EMA_LEN = 21


def _signed_sqrt_step(diff):
    if diff > 0.0:
        return math.sqrt(diff)
    return -math.sqrt(-diff)


def on_bar(ctx):
    if ctx.bar_index() < WINDOW + 2:
        return

    adl_now = 0.0
    adl_prev = 0.0
    for i in range(WINDOW):
        range_now = max(ctx.high_at(i) - ctx.low_at(i), 1e-9)
        spread_now = (ctx.close_at(i) - ctx.open_at(i)) / range_now
        adl_now += _signed_sqrt_step(spread_now)

        range_prev = max(ctx.high_at(i + 1) - ctx.low_at(i + 1), 1e-9)
        spread_prev = (ctx.close_at(i + 1) - ctx.open_at(i + 1)) / range_prev
        adl_prev += _signed_sqrt_step(spread_prev)

    trend = ctx.ema(EMA_LEN)
    close = ctx.close()

    if adl_now > 1.5 and adl_now > adl_prev and close > trend:
        if ctx.is_short():
            ctx.exit_short()
        if not ctx.is_long():
            ctx.enter_long()
    elif adl_now < -1.5 and adl_now < adl_prev and close < trend:
        if ctx.is_long():
            ctx.exit_long()
        if not ctx.is_short():
            ctx.enter_short()
    elif ctx.is_long() and adl_now < 0.0:
        ctx.exit_long()
    elif ctx.is_short() and adl_now > 0.0:
        ctx.exit_short()
