# Quentrade Signal Bot Strategy — High-Low Channel Breakout (All-Time Lookback)
# Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot) Python 3.11 AST Sandbox.

BREAKOUT_LEN = 120
EXIT_LEN = 20


def on_bar(ctx):
    if ctx.bar_index() < BREAKOUT_LEN + 1:
        return

    prev_high = ctx.high_at(1)
    prev_low = ctx.low_at(1)
    for i in range(2, BREAKOUT_LEN + 1):
        h = ctx.high_at(i)
        l = ctx.low_at(i)
        if h > prev_high:
            prev_high = h
        if l < prev_low:
            prev_low = l

    close = ctx.close()
    mid_exit = ctx.ema(EXIT_LEN)

    if close > prev_high:
        if ctx.is_short():
            ctx.exit_short()
        if not ctx.is_long():
            ctx.enter_long()
    elif close < prev_low:
        if ctx.is_long():
            ctx.exit_long()
        if not ctx.is_short():
            ctx.enter_short()
    elif ctx.is_long() and close < mid_exit:
        ctx.exit_long()
    elif ctx.is_short() and close > mid_exit:
        ctx.exit_short()
