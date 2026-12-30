# Quentrade Signal Bot Strategy — Aroon Up / Down Crossover
# Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot) Python 3.11 AST Sandbox.

LENGTH = 14


def _aroon_values(ctx, shift):
    best_high = ctx.high_at(shift)
    best_low = ctx.low_at(shift)
    high_bars = 0
    low_bars = 0
    for k in range(1, LENGTH + 1):
        h = ctx.high_at(shift + k)
        l = ctx.low_at(shift + k)
        if h > best_high:
            best_high = h
            high_bars = k
        if l < best_low:
            best_low = l
            low_bars = k
    up = 100.0 * float(LENGTH - high_bars) / float(LENGTH)
    down = 100.0 * float(LENGTH - low_bars) / float(LENGTH)
    return up, down


def on_bar(ctx):
    if ctx.bar_index() < LENGTH + 3:
        return

    up_now, down_now = _aroon_values(ctx, 0)
    up_prev, down_prev = _aroon_values(ctx, 1)

    if up_prev <= down_prev and up_now > down_now and up_now >= 70.0:
        if ctx.is_short():
            ctx.exit_short()
        if not ctx.is_long():
            ctx.enter_long()
    elif down_prev <= up_prev and down_now > up_now and down_now >= 70.0:
        if ctx.is_long():
            ctx.exit_long()
        if not ctx.is_short():
            ctx.enter_short()
    elif ctx.is_long() and up_now < 40.0 and down_now > 60.0:
        ctx.exit_long()
    elif ctx.is_short() and down_now < 40.0 and up_now > 60.0:
        ctx.exit_short()
