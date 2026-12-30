# Quentrade Signal Bot Strategy — Chaikin Oscillator Zero-Line Crossover
# Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot) Python 3.11 AST Sandbox.

FAST_LEN = 3
SLOW_LEN = 10


def on_bar(ctx):
    h = ctx.high()
    l = ctx.low()
    c = ctx.close()
    v = ctx.volume()
    mfm = ((2.0 * c - l - h) / (h - l)) if h != l else 0.0
    ad = ctx.get("ad_cum", 0.0) + mfm * v

    if ctx.bar_index() == 0:
        ema_fast = ad
        ema_slow = ad
    else:
        af = 2.0 / float(FAST_LEN + 1)
        as_ = 2.0 / float(SLOW_LEN + 1)
        ema_fast = af * ad + (1.0 - af) * ctx.get("ema_fast", ad)
        ema_slow = as_ * ad + (1.0 - as_) * ctx.get("ema_slow", ad)

    osc = ema_fast - ema_slow
    prev_osc = ctx.get("prev_osc", osc)

    ctx.set("ad_cum", ad)
    ctx.set("ema_fast", ema_fast)
    ctx.set("ema_slow", ema_slow)
    ctx.set("prev_osc", osc)

    if ctx.bar_index() < max(FAST_LEN, SLOW_LEN):
        return

    if prev_osc <= 0.0 and osc > 0.0:
        if ctx.is_short():
            ctx.exit_short()
        if not ctx.is_long():
            ctx.enter_long()
    elif prev_osc >= 0.0 and osc < 0.0:
        if ctx.is_long():
            ctx.exit_long()
        if not ctx.is_short():
            ctx.enter_short()
