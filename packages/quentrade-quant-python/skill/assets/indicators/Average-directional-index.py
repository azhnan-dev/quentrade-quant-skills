# Quentrade Signal Bot Strategy — Average Directional Index (ADX + DI Crossover)
# Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot) Python 3.11 AST Sandbox.

ADX_LEN = 14
DI_LEN = 14
ADX_THRESH = 20.0


def on_bar(ctx):
    plus_di = ctx.plus_di(DI_LEN)
    minus_di = ctx.minus_di(DI_LEN)
    adx_val = ctx.adx(ADX_LEN)

    has_prev = ctx.get("has_prev", 0.0) > 0.0
    prev_plus = ctx.get("prev_plus", plus_di)
    prev_minus = ctx.get("prev_minus", minus_di)
    ctx.set("prev_plus", plus_di)
    ctx.set("prev_minus", minus_di)
    ctx.set("has_prev", 1.0)

    if ctx.bar_index() < DI_LEN + ADX_LEN or not has_prev:
        return

    long_sig = prev_plus <= prev_minus and plus_di > minus_di and adx_val >= ADX_THRESH
    short_sig = prev_minus <= prev_plus and minus_di > plus_di and adx_val >= ADX_THRESH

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
    elif ctx.is_long() and (plus_di < minus_di or adx_val < ADX_THRESH * 0.75):
        ctx.exit_long()
    elif ctx.is_short() and (minus_di < plus_di or adx_val < ADX_THRESH * 0.75):
        ctx.exit_short()
