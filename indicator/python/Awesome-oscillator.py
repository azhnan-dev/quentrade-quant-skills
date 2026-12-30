# Quentrade Signal Bot Strategy — Awesome Oscillator Zero-Line Crossover
# Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot) Python 3.11 AST Sandbox.

FAST_LEN = 5
SLOW_LEN = 34


def _hl2_sma(ctx, shift, length):
    total = 0.0
    for k in range(length):
        total += 0.5 * (ctx.high_at(shift + k) + ctx.low_at(shift + k))
    return total / float(length)


def _ao(ctx, shift):
    return _hl2_sma(ctx, shift, FAST_LEN) - _hl2_sma(ctx, shift, SLOW_LEN)


def on_bar(ctx):
    if ctx.bar_index() < SLOW_LEN:
        return

    ao_now = _ao(ctx, 0)
    ao_prev = _ao(ctx, 1)

    if ao_prev <= 0.0 and ao_now > 0.0:
        if ctx.is_short():
            ctx.exit_short()
        if not ctx.is_long():
            ctx.enter_long()
    elif ao_prev >= 0.0 and ao_now < 0.0:
        if ctx.is_long():
            ctx.exit_long()
        if not ctx.is_short():
            ctx.enter_short()
