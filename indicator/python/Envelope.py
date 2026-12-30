# Quentrade Signal Bot Strategy — Moving Average Envelope Mean-Reversion
# Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot) Python 3.11 AST Sandbox.

LENGTH = 20
PERCENT = 10.0


def on_bar(ctx):
    if ctx.bar_index() < LENGTH:
        return

    k = PERCENT / 100.0
    basis = ctx.sma(LENGTH)
    prev_basis = ctx.sma_at(LENGTH, 1)
    upper = basis * (1.0 + k)
    lower = basis * (1.0 - k)
    prev_upper = prev_basis * (1.0 + k)
    prev_lower = prev_basis * (1.0 - k)

    c = ctx.close()
    prev_c = ctx.close_at(1)
    long_sig = prev_c <= prev_lower and c > lower
    short_sig = prev_c >= prev_upper and c < upper

    if long_sig:
        if ctx.is_short():
            ctx.exit_short()
        if not ctx.is_long():
            ctx.enter_long()
    elif short_sig:
        if ctx.is_long():
            ctx.exit_long()
        if not ctx.is_short():
            ctx.enter_short()
    elif ctx.is_long() and c >= basis:
        ctx.exit_long()
    elif ctx.is_short() and c <= basis:
        ctx.exit_short()
