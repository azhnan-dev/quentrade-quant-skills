# Quentrade Signal Bot Strategy — Hull Moving Average (HMA) Slope Turn
# Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot) Python 3.11 AST Sandbox.

LENGTH = 9


def on_bar(ctx):
    hma = ctx.hma(LENGTH)
    hma_1 = ctx.get("hma_1", hma)
    hma_2 = ctx.get("hma_2", hma_1)
    ctx.set("hma_2", hma_1)
    ctx.set("hma_1", hma)

    if ctx.bar_index() < LENGTH + 5:
        return

    if hma_1 <= hma_2 and hma > hma_1:
        if ctx.is_short():
            ctx.exit_short()
        if not ctx.is_long():
            ctx.enter_long()
    elif hma_1 >= hma_2 and hma < hma_1:
        if ctx.is_long():
            ctx.exit_long()
        if not ctx.is_short():
            ctx.enter_short()
