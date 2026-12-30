# Quentrade Signal Bot Strategy — Trend Volume Profile (Rolling VWAP & Signal)
# Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot) Python 3.11 AST Sandbox.

VWAP_LEN = 33
SIGNAL_LEN = 21


def _rolling_vwap(ctx, shift):
    vol_sum = 0.0
    pv_sum = 0.0
    for i in range(VWAP_LEN):
        idx = i + shift
        hlc3 = (ctx.high_at(idx) + ctx.low_at(idx) + ctx.close_at(idx)) / 3.0
        vol = ctx.volume_at(idx)
        vol_sum += vol
        pv_sum += hlc3 * vol
    if vol_sum <= 1e-12:
        return ctx.close_at(shift)
    return pv_sum / vol_sum


def on_bar(ctx):
    if ctx.bar_index() < VWAP_LEN + SIGNAL_LEN:
        return

    vwap_now = _rolling_vwap(ctx, 0)
    vwap_prev = _rolling_vwap(ctx, 1)
    sig_now = ctx.ema(SIGNAL_LEN)
    sig_prev = ctx.prev_ema(SIGNAL_LEN)

    if vwap_prev <= sig_prev and vwap_now > sig_now and ctx.close() > vwap_now:
        if ctx.is_short():
            ctx.exit_short()
        if not ctx.is_long():
            ctx.enter_long()
    elif vwap_prev >= sig_prev and vwap_now < sig_now and ctx.close() < vwap_now:
        if ctx.is_long():
            ctx.exit_long()
        if not ctx.is_short():
            ctx.enter_short()
