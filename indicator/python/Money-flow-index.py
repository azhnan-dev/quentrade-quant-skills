# Quentrade Signal Bot Strategy — Money Flow Index (MFI Reversal)
# Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot) Python 3.11 AST Sandbox.

LENGTH = 14
OVERBOUGHT = 80.0
OVERSOLD = 20.0


def on_bar(ctx):
    mf_now = ctx.mfi(LENGTH)
    mf_prev = ctx.get("prev_mfi", mf_now)
    ctx.set("prev_mfi", mf_now)

    if ctx.bar_index() < LENGTH + 1:
        return

    long_sig = mf_prev <= OVERSOLD and mf_now > OVERSOLD
    short_sig = mf_prev >= OVERBOUGHT and mf_now < OVERBOUGHT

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
    elif ctx.is_long() and mf_now >= OVERBOUGHT:
        ctx.exit_long()
    elif ctx.is_short() and mf_now <= OVERSOLD:
        ctx.exit_short()
