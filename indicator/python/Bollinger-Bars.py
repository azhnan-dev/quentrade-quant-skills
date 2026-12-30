# Quentrade Signal Bot Strategy — Bollinger Bars + Basis/Band Momentum
# Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot) Python 3.11 AST Sandbox.

import math

BB_LEN = 20
BB_MULT = 2.0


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


def on_bar(ctx):
    if ctx.bar_index() < BB_LEN:
        return

    basis, upper, lower = _bb_bands(ctx, 0, BB_LEN, BB_MULT)
    prev_basis, prev_upper, prev_lower = _bb_bands(ctx, 1, BB_LEN, BB_MULT)

    c = ctx.close()
    o = ctx.open()
    prev_c = ctx.close_at(1)
    is_bull = c > o
    is_bear = c < o

    long_sig = is_bull and prev_c <= prev_basis and c > basis
    short_sig = is_bear and prev_c >= prev_basis and c < basis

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
    elif ctx.is_long() and (c < basis or (is_bear and prev_c >= prev_upper and c < upper)):
        ctx.exit_long()
    elif ctx.is_short() and (c > basis or (is_bull and prev_c <= prev_lower and c > lower)):
        ctx.exit_short()
