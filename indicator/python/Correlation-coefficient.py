# Quentrade Signal Bot Strategy — Pearson Correlation Coefficient (Trend Linearity)
# Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot) Python 3.11 AST Sandbox.

import math

LENGTH = 20
ENTRY_THRESH = 0.5


def _trend_corr(ctx, shift, length):
    ref_x = ctx.close_at(shift)
    n = float(length)
    mean_y = -0.5 * float(length - 1)
    sum_dx = 0.0
    for k in range(length):
        sum_dx += ctx.close_at(shift + k) - ref_x
    mean_dx = sum_dx / n

    cov = 0.0
    var_x = 0.0
    var_y = 0.0
    for k in range(length):
        dx = (ctx.close_at(shift + k) - ref_x) - mean_dx
        dy = (-float(k)) - mean_y
        cov += dx * dy
        var_x += dx * dx
        var_y += dy * dy
    denom = math.sqrt(var_x * var_y)
    if denom <= 1e-12:
        return 0.0
    return cov / denom


def on_bar(ctx):
    if ctx.bar_index() < LENGTH + 1:
        return

    r_now = _trend_corr(ctx, 0, LENGTH)
    r_prev = _trend_corr(ctx, 1, LENGTH)

    long_sig = r_prev <= ENTRY_THRESH and r_now > ENTRY_THRESH
    short_sig = r_prev >= -ENTRY_THRESH and r_now < -ENTRY_THRESH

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
    elif ctx.is_long() and r_now < 0.0:
        ctx.exit_long()
    elif ctx.is_short() and r_now > 0.0:
        ctx.exit_short()
