# Quentrade Signal Bot Strategy — On Balance Volume (OBV) Signal Crossover
# Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot) Python 3.11 AST Sandbox.

EMA_LEN = 20


def on_bar(ctx):
    obv_now = ctx.obv()
    alpha = 2.0 / float(EMA_LEN + 1)

    if ctx.bar_index() == 0:
        obv_ema = obv_now
        prev_obv = obv_now
        prev_ema = obv_ema
    else:
        prev_obv = ctx.get("prev_obv", obv_now)
        prev_ema = ctx.get("obv_ema", obv_now)
        obv_ema = alpha * obv_now + (1.0 - alpha) * prev_ema

    ctx.set("prev_obv", obv_now)
    ctx.set("obv_ema", obv_ema)

    if ctx.bar_index() < EMA_LEN + 1:
        return

    if prev_obv <= prev_ema and obv_now > obv_ema:
        if ctx.is_short():
            ctx.exit_short()
        if not ctx.is_long():
            ctx.enter_long()
    elif prev_obv >= prev_ema and obv_now < obv_ema:
        if ctx.is_long():
            ctx.exit_long()
        if not ctx.is_short():
            ctx.enter_short()
