# Quentrade Signal Bot Strategy — Balance of Power (BOP SMA Crossover)
# Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot) Python 3.11 AST Sandbox.

SMA_LEN = 14


def _bop_sma(ctx, shift, length):
    total = 0.0
    for k in range(length):
        h = ctx.high_at(shift + k)
        l = ctx.low_at(shift + k)
        rng = h - l
        if rng != 0.0:
            total += (ctx.close_at(shift + k) - ctx.open_at(shift + k)) / rng
    return total / float(length)


def on_bar(ctx):
    if ctx.bar_index() < SMA_LEN:
        return

    bop_now = _bop_sma(ctx, 0, SMA_LEN)
    bop_prev = _bop_sma(ctx, 1, SMA_LEN)

    if bop_prev <= 0.0 and bop_now > 0.0:
        if ctx.is_short():
            ctx.exit_short()
        if not ctx.is_long():
            ctx.enter_long()
    elif bop_prev >= 0.0 and bop_now < 0.0:
        if ctx.is_long():
            ctx.exit_long()
        if not ctx.is_short():
            ctx.enter_short()
