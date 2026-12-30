# Quentrade Signal Bot Strategy — Detrended Price Oscillator (DPO) Crossover
# Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot) Python 3.11 AST Sandbox.

PERIOD = 21
BARSBACK = PERIOD // 2 + 1


def on_bar(ctx):
    if ctx.bar_index() < PERIOD + BARSBACK:
        return

    dpo_now = ctx.close() - ctx.sma_at(PERIOD, BARSBACK)
    dpo_prev = ctx.close_at(1) - ctx.sma_at(PERIOD, BARSBACK + 1)

    if dpo_prev <= 0.0 and dpo_now > 0.0:
        if ctx.is_short():
            ctx.exit_short()
        if not ctx.is_long():
            ctx.enter_long()
    elif dpo_prev >= 0.0 and dpo_now < 0.0:
        if ctx.is_long():
            ctx.exit_long()
        if not ctx.is_short():
            ctx.enter_short()
