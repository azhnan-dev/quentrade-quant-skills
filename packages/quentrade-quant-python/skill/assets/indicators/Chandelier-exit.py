# Quentrade Signal Bot Strategy — Chandelier Exit Breakout & Trailing Stop
# Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot) Python 3.11 AST Sandbox.

LENGTH = 22
ATR_LEN = 22
ATR_MULT = 3.0


def on_bar(ctx):
    atr_val = ctx.atr(ATR_LEN)
    long_ce = ctx.highest(LENGTH) - ATR_MULT * atr_val
    short_ce = ctx.lowest(LENGTH) + ATR_MULT * atr_val

    has_prev = ctx.get("has_prev", 0.0) > 0.0
    prev_long_ce = ctx.get("prev_long_ce", long_ce)
    prev_short_ce = ctx.get("prev_short_ce", short_ce)
    ctx.set("prev_long_ce", long_ce)
    ctx.set("prev_short_ce", short_ce)
    ctx.set("has_prev", 1.0)

    if ctx.bar_index() < max(LENGTH, ATR_LEN) or not has_prev:
        return

    c = ctx.close()
    prev_c = ctx.close_at(1)
    long_sig = prev_c <= prev_short_ce and c > short_ce
    short_sig = prev_c >= prev_long_ce and c < long_ce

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
