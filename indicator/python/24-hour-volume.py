# Quentrade Signal Bot Strategy — 24-Hour Volume Surge
# Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot) Python 3.11 AST Sandbox.

LENGTH = 24
VOL_MULT = 1.5
EMA_TREND = 21


def on_bar(ctx):
    if ctx.bar_index() < LENGTH:
        return

    vol_sum = 0.0
    for i in range(LENGTH):
        vol_sum += ctx.volume_at(i)
    avg_vol = vol_sum / LENGTH
    cur_vol = ctx.volume()

    close = ctx.close()
    open_px = ctx.open()
    trend = ctx.ema(EMA_TREND)
    surge = avg_vol > 0.0 and cur_vol > avg_vol * VOL_MULT

    if surge and close > open_px and close > trend and ctx.rsi(14) < 72.0:
        if ctx.is_short():
            ctx.exit_short()
        if not ctx.is_long():
            ctx.enter_long()
    elif surge and close < open_px and close < trend and ctx.rsi(14) > 28.0:
        if ctx.is_long():
            ctx.exit_long()
        if not ctx.is_short():
            ctx.enter_short()
    elif ctx.is_long() and close < trend:
        ctx.exit_long()
    elif ctx.is_short() and close > trend:
        ctx.exit_short()
