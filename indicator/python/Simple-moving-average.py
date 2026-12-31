# Quentrade Signal Bot Strategy — Simple Moving Average (SMA) Crossover
# Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot) Python 3.11 AST Sandbox.

LENGTH = 20


def on_bar(ctx):
    if ctx.bar_index() < LENGTH + 1:
        return

    sma_now = ctx.sma(LENGTH)
    sma_prev = ctx.sma_at(LENGTH, 1)
    c = ctx.close()
    prev_c = ctx.close_at(1)

    if prev_c <= sma_prev and c > sma_now:
        if ctx.is_short():
            ctx.exit_short()
        if not ctx.is_long():
            ctx.enter_long()
    elif prev_c >= sma_prev and c < sma_now:
        if ctx.is_long():
            ctx.exit_long()
        if not ctx.is_short():
            ctx.enter_short()
