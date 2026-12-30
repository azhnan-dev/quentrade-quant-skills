# Quentrade Signal Bot Strategy — Fisher Transform & Trigger Crossover
# Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot) Python 3.11 AST Sandbox.

import math

LENGTH = 9


def _clamp_val(val):
    if val > 0.99:
        return 0.999
    if val < -0.99:
        return -0.999
    return val


def on_bar(ctx):
    win = min(int(ctx.bar_index()) + 1, LENGTH)
    hl2_now = 0.5 * (ctx.high() + ctx.low())
    hi = hl2_now
    lo = hl2_now
    for k in range(1, win):
        v = 0.5 * (ctx.high_at(k) + ctx.low_at(k))
        if v > hi:
            hi = v
        if v < lo:
            lo = v

    prev_val = ctx.get("val", 0.0)
    span = hi - lo
    norm = ((hl2_now - lo) / span - 0.5) if span > 0.0 else 0.0
    val = _clamp_val(0.66 * norm + 0.67 * prev_val)

    prev_fish1 = ctx.get("fish1", 0.0)
    prev_fish2 = ctx.get("fish2", 0.0)
    fish1 = 0.5 * math.log((1.0 + val) / (1.0 - val)) + 0.5 * prev_fish1
    fish2 = prev_fish1

    ctx.set("val", val)
    ctx.set("fish1", fish1)
    ctx.set("fish2", fish2)

    if ctx.bar_index() < LENGTH + 2:
        return

    if prev_fish1 <= prev_fish2 and fish1 > fish2:
        if ctx.is_short():
            ctx.exit_short()
        if not ctx.is_long():
            ctx.enter_long()
    elif prev_fish1 >= prev_fish2 and fish1 < fish2:
        if ctx.is_long():
            ctx.exit_long()
        if not ctx.is_short():
            ctx.enter_short()
