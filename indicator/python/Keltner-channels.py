# Quentrade Signal Bot Strategy — Keltner Channels Breakout
# Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot) Python 3.11 AST Sandbox.

LENGTH = 20
MULT = 2.0


def on_bar(ctx):
    ma = ctx.ema(LENGTH)
    upper = ctx.keltner_upper(LENGTH, MULT)
    lower = ctx.keltner_lower(LENGTH, MULT)

    prev_upper = ctx.get("prev_upper", upper)
    prev_lower = ctx.get("prev_lower", lower)
    ctx.set("prev_upper", upper)
    ctx.set("prev_lower", lower)

    if ctx.bar_index() < LENGTH + 1:
        return

    c = ctx.close()
    prev_c = ctx.close_at(1)
    long_sig = prev_c <= prev_upper and c > upper
    short_sig = prev_c >= prev_lower and c < lower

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
