# Quentrade Signal Bot Strategy — Advance-Decline Ratio (OHLCV Return Breadth Proxy)
# Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot) Python 3.11 AST Sandbox.

LENGTH = 14
BULL_THRESHOLD = 1.35
BEAR_THRESHOLD = 0.74


def on_bar(ctx):
    if ctx.bar_index() < LENGTH + 2:
        return

    gain_sum = 0.0
    loss_sum = 0.0
    for i in range(LENGTH):
        ret = ctx.close_at(i) - ctx.close_at(i + 1)
        if ret >= 0.0:
            gain_sum += ret
        else:
            loss_sum += -ret

    adr = gain_sum / max(loss_sum, 1e-9)
    close = ctx.close()
    trend = ctx.ema(21)

    if adr > BULL_THRESHOLD and close > trend and ctx.rsi(14) < 74.0:
        if ctx.is_short():
            ctx.exit_short()
        if not ctx.is_long():
            ctx.enter_long()
    elif adr < BEAR_THRESHOLD and close < trend and ctx.rsi(14) > 26.0:
        if ctx.is_long():
            ctx.exit_long()
        if not ctx.is_short():
            ctx.enter_short()
    elif ctx.is_long() and adr < 0.95:
        ctx.exit_long()
    elif ctx.is_short() and adr > 1.05:
        ctx.exit_short()
