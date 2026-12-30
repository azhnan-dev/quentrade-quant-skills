# Quentrade Signal Bot Strategy — Historical Volatility (HV Expansion Breakout)
# Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot) Python 3.11 AST Sandbox.

import math

LENGTH = 10
HV_MA_LEN = 20
ANNUAL = 365.0


def _hv(ctx, length):
    rets_sum = 0.0
    rets_sq = 0.0
    n = float(length)
    for k in range(length):
        c0 = ctx.close_at(k)
        c1 = ctx.close_at(k + 1)
        r = math.log(c0 / c1) if (c0 > 0.0 and c1 > 0.0) else 0.0
        rets_sum += r
        rets_sq += r * r
    mean = rets_sum / n
    var = max(0.0, rets_sq / n - mean * mean)
    return 100.0 * math.sqrt(var) * math.sqrt(ANNUAL)


def on_bar(ctx):
    if ctx.bar_index() < LENGTH + 1:
        return

    hv = _hv(ctx, LENGTH)
    alpha = 2.0 / float(HV_MA_LEN + 1)
    if ctx.get("has_hv", 0.0) == 0.0:
        hv_ma = hv
        prev_hv = hv
        prev_hv_ma = hv_ma
        ctx.set("has_hv", 1.0)
    else:
        prev_hv = ctx.get("prev_hv", hv)
        prev_hv_ma = ctx.get("hv_ma", hv)
        hv_ma = alpha * hv + (1.0 - alpha) * prev_hv_ma

    ctx.set("prev_hv", hv)
    ctx.set("hv_ma", hv_ma)

    if ctx.bar_index() < LENGTH + HV_MA_LEN + 1:
        return

    ma = ctx.sma(LENGTH)
    prev_ma = ctx.sma_at(LENGTH, 1)
    c = ctx.close()
    prev_c = ctx.close_at(1)

    bull_now = hv > hv_ma and c > ma
    prev_bull = prev_hv > prev_hv_ma and prev_c > prev_ma
    bear_now = hv > hv_ma and c < ma
    prev_bear = prev_hv > prev_hv_ma and prev_c < prev_ma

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
    elif ctx.is_long() and c < ma:
        ctx.exit_long()
    elif ctx.is_short() and c > ma:
        ctx.exit_short()
