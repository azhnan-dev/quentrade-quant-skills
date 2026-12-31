# Quentrade Signal Bot Strategy — Weighted Moving Average (WMA) Crossover
# Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot) Python 3.11 AST Sandbox.

LENGTH = 20


def on_bar(ctx):
    wma_now = ctx.wma(LENGTH)
    wma_prev = ctx.get("prev_wma", wma_now)
    ctx.set("prev_wma", wma_now)

    if ctx.bar_index() < LENGTH + 1:
        return

    c = ctx.close()
    prev_c = ctx.close_at(1)

    if prev_c <= wma_prev and c > wma_now:
        if ctx.is_short():
            ctx.exit_short()
        if not ctx.is_long():
            ctx.enter_long()
    elif prev_c >= wma_prev and c < wma_now:
        if ctx.is_long():
            ctx.exit_long()
        if not ctx.is_short():
            ctx.enter_short()
