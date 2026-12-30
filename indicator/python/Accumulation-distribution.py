# Quentrade Signal Bot Strategy — Accumulation/Distribution Flow
# Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot) Python 3.11 AST Sandbox.

LOOKBACK = 20
EMA_LEN = 34


def _ad_bar(ctx, offset):
    high = ctx.high_at(offset)
    low = ctx.low_at(offset)
    close = ctx.close_at(offset)
    vol = ctx.volume_at(offset)
    span = high - low
    if span <= 1e-12:
        return 0.0
    clv = (2.0 * close - low - high) / span
    return clv * vol


def on_bar(ctx):
    if ctx.bar_index() < LOOKBACK + 2:
        return

    ad_now = 0.0
    ad_prev = 0.0
    for i in range(LOOKBACK):
        ad_now += _ad_bar(ctx, i)
        ad_prev += _ad_bar(ctx, i + 1)

    close = ctx.close()
    trend = ctx.ema(EMA_LEN)

    if ad_now > 0.0 and ad_now > ad_prev and close > trend:
        if ctx.is_short():
            ctx.exit_short()
        if not ctx.is_long():
            ctx.enter_long()
    elif ad_now < 0.0 and ad_now < ad_prev and close < trend:
        if ctx.is_long():
            ctx.exit_long()
        if not ctx.is_short():
            ctx.enter_short()
    elif ctx.is_long() and ad_now < 0.0:
        ctx.exit_long()
    elif ctx.is_short() and ad_now > 0.0:
        ctx.exit_short()
