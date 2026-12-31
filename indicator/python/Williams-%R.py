# Quentrade Signal Bot Strategy — Williams %R Reversal
# Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot) Python 3.11 AST Sandbox.

LENGTH = 14


def on_bar(ctx):
    wr_now = ctx.willr(LENGTH)
    wr_prev = ctx.get("prev_wr", wr_now)
    ctx.set("prev_wr", wr_now)

    if ctx.bar_index() < LENGTH + 1:
        return

    long_sig = wr_prev <= -80.0 and wr_now > -80.0
    short_sig = wr_prev >= -20.0 and wr_now < -20.0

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
    elif ctx.is_long() and wr_now >= -20.0:
        ctx.exit_long()
    elif ctx.is_short() and wr_now <= -80.0:
        ctx.exit_short()
