# Quentrade Signal Bot Strategy — Average True Range (ATR) Impulse Breakout
# Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot) Python 3.11 AST Sandbox.

LENGTH = 14
ATR_MULT = 1.2


def on_bar(ctx):
    if ctx.bar_index() < LENGTH + 1:
        return

    prev_atr = ctx.atr_at(LENGTH, 1)
    ma = ctx.sma(LENGTH)
    c = ctx.close()
    prev_c = ctx.close_at(1)

    long_sig = c > prev_c + ATR_MULT * prev_atr and c > ma
    short_sig = c < prev_c - ATR_MULT * prev_atr and c < ma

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
    elif ctx.is_long() and c < ma:
        ctx.exit_long()
    elif ctx.is_short() and c > ma:
        ctx.exit_short()
