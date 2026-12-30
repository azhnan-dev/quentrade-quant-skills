# Quentrade Signal Bot Strategy — Rolling Period High/Low Channel Breakout
# Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot) Python 3.11 AST Sandbox.

LENGTH = 52
EXIT_LEN = 20


def on_bar(ctx):
    if ctx.bar_index() < LENGTH + 2:
        return

    rolling_high = ctx.high_at(1)
    rolling_low = ctx.low_at(1)
    for i in range(2, LENGTH + 1):
        h = ctx.high_at(i)
        l = ctx.low_at(i)
        if h > rolling_high:
            rolling_high = h
        if l < rolling_low:
            rolling_low = l

    close = ctx.close()
    mid_exit = 0.5 * (rolling_high + rolling_low)

    if close > rolling_high:
        if ctx.is_short():
            ctx.exit_short()
        if not ctx.is_long():
            ctx.enter_long()
    elif close < rolling_low:
        if ctx.is_long():
            ctx.exit_long()
        if not ctx.is_short():
            ctx.enter_short()
    elif ctx.is_long() and close < min(mid_exit, ctx.ema(EXIT_LEN)):
        ctx.exit_long()
    elif ctx.is_short() and close > max(mid_exit, ctx.ema(EXIT_LEN)):
        ctx.exit_short()
