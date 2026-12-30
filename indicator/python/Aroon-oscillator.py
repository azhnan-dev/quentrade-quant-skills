# Quentrade Signal Bot Strategy — Aroon Oscillator Crossover
# Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot) Python 3.11 AST Sandbox.

LENGTH = 14


def _aroon_osc(ctx, shift):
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
    aroon_up = 100.0 * float(LENGTH - high_bars) / float(LENGTH)
    aroon_dn = 100.0 * float(LENGTH - low_bars) / float(LENGTH)
    return aroon_up - aroon_dn


def on_bar(ctx):
    if ctx.bar_index() < LENGTH + 3:
        return

    osc_now = _aroon_osc(ctx, 0)
    osc_prev = _aroon_osc(ctx, 1)

    if osc_prev <= 0.0 and osc_now > 0.0:
        if ctx.is_short():
            ctx.exit_short()
        if not ctx.is_long():
            ctx.enter_long()
    elif osc_prev >= 0.0 and osc_now < 0.0:
        if ctx.is_long():
            ctx.exit_long()
        if not ctx.is_short():
            ctx.enter_short()
