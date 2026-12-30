# Quentrade Signal Bot Strategy — Bollinger Bands Mean-Reversion
# Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot) Python 3.11 AST Sandbox.

LENGTH = 20
MULT = 2.0


def on_bar(ctx):
    basis = ctx.bb_mid(LENGTH)
    upper = ctx.bb_upper(LENGTH, MULT)
    lower = ctx.bb_lower(LENGTH, MULT)

    has_prev = ctx.get("has_prev", 0.0) > 0.0
    prev_upper = ctx.get("prev_upper", upper)
    prev_lower = ctx.get("prev_lower", lower)
    ctx.set("prev_upper", upper)
    ctx.set("prev_lower", lower)
    ctx.set("has_prev", 1.0)

    if ctx.bar_index() < LENGTH + 1 or not has_prev:
        return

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
