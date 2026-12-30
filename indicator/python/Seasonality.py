# Quentrade Signal Bot Strategy — Cyclical Seasonality Persistence & Drift
# Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot) Python 3.11 AST Sandbox.

import math

CYCLE_LEN = 24
CYCLES = 4


def on_bar(ctx):
    if ctx.bar_index() < CYCLE_LEN * CYCLES + 2:
        return

    pos_cycles = 0
    drift_sum = 0.0
    for c in range(CYCLES):
        off_now = c * CYCLE_LEN
        off_prev = (c + 1) * CYCLE_LEN
        p_now = max(ctx.close_at(off_now), 1e-9)
        p_prev = max(ctx.close_at(off_prev), 1e-9)
        ret = math.log(p_now / p_prev)
        drift_sum += ret
        if ret > 0.0:
            pos_cycles += 1

    hit_rate = float(pos_cycles) / float(CYCLES)
    trend = ctx.ema(34)
    close = ctx.close()

    if hit_rate >= 0.75 and drift_sum > 0.02 and close > trend:
        if ctx.is_short():
            ctx.exit_short()
        if not ctx.is_long():
            ctx.enter_long()
    elif hit_rate <= 0.25 and drift_sum < -0.02 and close < trend:
        if ctx.is_long():
            ctx.exit_long()
        if not ctx.is_short():
            ctx.enter_short()
    elif ctx.is_long() and close < trend:
        ctx.exit_long()
    elif ctx.is_short() and close > trend:
        ctx.exit_short()
