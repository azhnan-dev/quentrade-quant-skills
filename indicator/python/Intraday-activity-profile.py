# Quentrade Signal Bot Strategy — Intraday Activity Profile Breakout
# Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot) Python 3.11 AST Sandbox.

WINDOW = 24
ACTIVITY_MULT = 1.45


def on_bar(ctx):
    if ctx.bar_index() < WINDOW + 2:
        return

    vol_sum = 0.0
    range_sum = 0.0
    for i in range(1, WINDOW + 1):
        vol_sum += ctx.volume_at(i)
        range_sum += ctx.high_at(i) - ctx.low_at(i)

    avg_vol = max(vol_sum / WINDOW, 1e-9)
    avg_range = max(range_sum / WINDOW, 1e-9)
    vol_ratio = ctx.volume() / avg_vol
    range_ratio = (ctx.high() - ctx.low()) / avg_range
    activity_score = 0.5 * (vol_ratio + range_ratio)

    close = ctx.close()
    open_px = ctx.open()
    trend = ctx.ema(21)

    if activity_score > ACTIVITY_MULT and close > open_px and close > trend:
        if ctx.is_short():
            ctx.exit_short()
        if not ctx.is_long():
            ctx.enter_long()
    elif activity_score > ACTIVITY_MULT and close < open_px and close < trend:
        if ctx.is_long():
            ctx.exit_long()
        if not ctx.is_short():
            ctx.enter_short()
    elif ctx.is_long() and close < trend:
        ctx.exit_long()
    elif ctx.is_short() and close > trend:
        ctx.exit_short()
