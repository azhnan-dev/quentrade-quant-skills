# Quentrade Signal Bot Strategy — Arnaud Legoux Moving Average (ALMA) Crossover
# Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot) Python 3.11 AST Sandbox.

import math

LENGTH = 9
OFFSET = 0.85
SIGMA = 6.0
SLOW_EMA = 21


def _alma(ctx, shift):
    m = OFFSET * (LENGTH - 1)
    s = float(LENGTH) / SIGMA
    norm = 0.0
    weighted = 0.0
    for i in range(LENGTH):
        dist = float(i) - m
        w = math.exp(-(dist * dist) / (2.0 * s * s))
        px = ctx.close_at(LENGTH - 1 - i + shift)
        weighted += w * px
        norm += w
    if norm <= 1e-12:
        return ctx.close_at(shift)
    return weighted / norm


def on_bar(ctx):
    if ctx.bar_index() < SLOW_EMA + 2:
        return

    alma_now = _alma(ctx, 0)
    alma_prev = _alma(ctx, 1)
    slow_now = ctx.ema(SLOW_EMA)
    slow_prev = ctx.prev_ema(SLOW_EMA)

    if alma_prev <= slow_prev and alma_now > slow_now and ctx.rsi(14) < 72.0:
        if ctx.is_short():
            ctx.exit_short()
        if not ctx.is_long():
            ctx.enter_long()
    elif alma_prev >= slow_prev and alma_now < slow_now and ctx.rsi(14) > 28.0:
        if ctx.is_long():
            ctx.exit_long()
        if not ctx.is_short():
            ctx.enter_short()
