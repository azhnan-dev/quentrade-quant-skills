# Quentrade Signal Bot Strategy — Donchian Channels Breakout
# Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot) Python 3.11 AST Sandbox.

LENGTH = 20


def on_bar(ctx):
    if ctx.bar_index() < LENGTH + 1:
        return

    up_1 = ctx.highest_at(LENGTH, 1)
    up_2 = ctx.highest_at(LENGTH, 2)
    lo_1 = ctx.lowest_at(LENGTH, 1)
    lo_2 = ctx.lowest_at(LENGTH, 2)
    basis = 0.5 * (ctx.highest(LENGTH) + ctx.lowest(LENGTH))

    c = ctx.close()
    prev_c = ctx.close_at(1)
    long_sig = prev_c <= up_2 and c > up_1
    short_sig = prev_c >= lo_2 and c < lo_1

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
    elif ctx.is_long() and c < basis:
        ctx.exit_long()
    elif ctx.is_short() and c > basis:
        ctx.exit_short()
