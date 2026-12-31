# Quentrade Signal Bot Strategy — Rate of Change (ROC) Crossover
# Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot) Python 3.11 AST Sandbox.

LENGTH = 9


def on_bar(ctx):
    roc_now = ctx.roc(LENGTH)
    roc_prev = ctx.get("prev_roc", roc_now)
    ctx.set("prev_roc", roc_now)

    if ctx.bar_index() < LENGTH + 1:
        return

    if roc_prev <= 0.0 and roc_now > 0.0:
        if ctx.is_short():
            ctx.exit_short()
        if not ctx.is_long():
            ctx.enter_long()
    elif roc_prev >= 0.0 and roc_now < 0.0:
        if ctx.is_long():
            ctx.exit_long()
        if not ctx.is_short():
            ctx.enter_short()
