# Quentrade Signal Bot Strategy — Supertrend Trend Flip
# Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot) Python 3.11 AST Sandbox.

ATR_LEN = 10
FACTOR = 3.0


def on_bar(ctx):
    dir_now = ctx.supertrend_dir(ATR_LEN, FACTOR)
    prev_dir = ctx.get("prev_dir", dir_now)
    ctx.set("prev_dir", dir_now)

    if ctx.bar_index() < ATR_LEN + 1:
        return

    if prev_dir < 0 and dir_now > 0:
        if ctx.is_short():
            ctx.exit_short()
        if not ctx.is_long():
            ctx.enter_long()
    elif prev_dir > 0 and dir_now < 0:
        if ctx.is_long():
            ctx.exit_long()
        if not ctx.is_short():
            ctx.enter_short()
