# Quentrade Signal Bot Strategy — Chaikin Money Flow (CMF) Crossover
# Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot) Python 3.11 AST Sandbox.

LENGTH = 20


def _cmf(ctx, shift, length):
    ad_sum = 0.0
    vol_sum = 0.0
    for k in range(length):
        h = ctx.high_at(shift + k)
        l = ctx.low_at(shift + k)
        c = ctx.close_at(shift + k)
        v = ctx.volume_at(shift + k)
        if h != l:
            ad_sum += ((2.0 * c - l - h) / (h - l)) * v
        vol_sum += v
    if vol_sum == 0.0:
        return 0.0
    return ad_sum / vol_sum


def on_bar(ctx):
    if ctx.bar_index() < LENGTH:
        return

    mf_now = _cmf(ctx, 0, LENGTH)
    mf_prev = _cmf(ctx, 1, LENGTH)

    if mf_prev <= 0.0 and mf_now > 0.0:
        if ctx.is_short():
            ctx.exit_short()
        if not ctx.is_long():
            ctx.enter_long()
    elif mf_prev >= 0.0 and mf_now < 0.0:
        if ctx.is_long():
            ctx.exit_long()
        if not ctx.is_short():
            ctx.enter_short()
