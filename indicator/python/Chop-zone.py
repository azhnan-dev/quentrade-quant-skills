# Quentrade Signal Bot Strategy — Chop Zone Angle Trend & Chop Filter
# Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot) Python 3.11 AST Sandbox.

import math

PERIODS = 30
EMA_LEN = 34


def on_bar(ctx):
    ema34 = ctx.ema(EMA_LEN)
    has_prev = ctx.get("has_prev", 0.0) > 0.0
    prev_ema = ctx.get("prev_ema", ema34)
    ctx.set("prev_ema", ema34)
    ctx.set("has_prev", 1.0)

    hi = ctx.highest(PERIODS)
    lo = ctx.lowest(PERIODS)
    hl_range = hi - lo
    span = (25.0 / hl_range * lo) if hl_range > 0.0 else 0.0
    avg = ctx.hlc3()
    y2 = ((prev_ema - ema34) / avg * span) if (has_prev and avg != 0.0) else 0.0
    c_len = math.sqrt(1.0 + y2 * y2)
    angle_abs = float(round(180.0 * math.acos(1.0 / c_len) / math.pi)) if c_len > 0.0 else 0.0
    angle = -angle_abs if y2 > 0.0 else angle_abs

    has_prev_ang = ctx.get("has_prev_ang", 0.0) > 0.0
    prev_angle = ctx.get("prev_angle", angle)
    ctx.set("prev_angle", angle)
    ctx.set("has_prev_ang", 1.0)

    if ctx.bar_index() < max(PERIODS, EMA_LEN) + 1 or not has_prev_ang:
        return

    long_sig = prev_angle < 5.0 and angle >= 5.0
    short_sig = prev_angle > -5.0 and angle <= -5.0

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
    elif ctx.is_long() and angle < 0.71:
        ctx.exit_long()
    elif ctx.is_short() and angle > -0.71:
        ctx.exit_short()
