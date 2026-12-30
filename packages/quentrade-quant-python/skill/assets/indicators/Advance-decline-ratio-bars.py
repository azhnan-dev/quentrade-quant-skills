# Quentrade Signal Bot Strategy — Advance-Decline Ratio (Bars)
# Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot) Python 3.11 AST Sandbox.

LENGTH = 9
EMA_TREND = 21


def _adr_bars(ctx, shift):
    up = 0
    down = 0
    for i in range(LENGTH):
        idx = i + shift
        if ctx.close_at(idx) >= ctx.open_at(idx):
            up += 1
        else:
            down += 1
    if down == 0:
        return float(up)
    return float(up) / float(down)


def on_bar(ctx):
    if ctx.bar_index() < LENGTH + 2:
        return

    adr_now = _adr_bars(ctx, 0)
    adr_prev = _adr_bars(ctx, 1)
    close = ctx.close()
    trend = ctx.ema(EMA_TREND)

    if adr_prev <= 1.0 and adr_now > 1.0 and close > trend:
        if ctx.is_short():
            ctx.exit_short()
        if not ctx.is_long():
            ctx.enter_long()
    elif adr_prev >= 1.0 and adr_now < 1.0 and close < trend:
        if ctx.is_long():
            ctx.exit_long()
        if not ctx.is_short():
            ctx.enter_short()
    elif ctx.is_long() and adr_now < 0.85:
        ctx.exit_long()
    elif ctx.is_short() and adr_now > 1.15:
        ctx.exit_short()
