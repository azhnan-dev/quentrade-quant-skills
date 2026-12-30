# Quentrade Signal Bot Strategy — Bollinger BandWidth Squeeze Breakout
# Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot) Python 3.11 AST Sandbox.

import math

LENGTH = 20
MULT = 2.0
LOOKBACK = 125


def on_bar(ctx):
    if ctx.bar_index() < LENGTH + LOOKBACK:
        return

    ref_c = ctx.close()
    sum_dx = 0.0
    sum_dx2 = 0.0
    for j in range(LENGTH):
        dx = ctx.close_at(j) - ref_c
        sum_dx += dx
        sum_dx2 += dx * dx

    inv_n = 1.0 / float(LENGTH)
    mean_dx = sum_dx * inv_n
    basis = ref_c + mean_dx
    var_0 = max(0.0, sum_dx2 * inv_n - mean_dx * mean_dx)
    dev_0 = MULT * math.sqrt(var_0)
    upper = basis + dev_0
    lower = basis - dev_0
    bbw_now = ((upper - lower) / basis * 100.0) if basis != 0.0 else 0.0

    bbw_prev = 0.0
    hi_prev = 0.0
    lo_prev = 0.0

    for k in range(1, LOOKBACK + 1):
        drop_dx = ctx.close_at(k - 1) - ref_c
        add_dx = ctx.close_at(k + LENGTH - 1) - ref_c
        sum_dx = sum_dx - drop_dx + add_dx
        sum_dx2 = sum_dx2 - drop_dx * drop_dx + add_dx * add_dx

        m_dx = sum_dx * inv_n
        b_k = ref_c + m_dx
        v_k = max(0.0, sum_dx2 * inv_n - m_dx * m_dx)
        bbw_k = (2.0 * MULT * math.sqrt(v_k) / b_k * 100.0) if b_k != 0.0 else 0.0

        if k == 1:
            bbw_prev = bbw_k
            hi_prev = bbw_k
            lo_prev = bbw_k
        else:
            if bbw_k > hi_prev:
                hi_prev = bbw_k
            if bbw_k < lo_prev:
                lo_prev = bbw_k

    was_squeeze = bbw_prev <= lo_prev + 0.35 * (hi_prev - lo_prev)
    expanding = bbw_now > bbw_prev

    long_sig = was_squeeze and expanding and ref_c > upper
    short_sig = was_squeeze and expanding and ref_c < lower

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
    elif ctx.is_long() and ref_c < basis:
        ctx.exit_long()
    elif ctx.is_short() and ref_c > basis:
        ctx.exit_short()
