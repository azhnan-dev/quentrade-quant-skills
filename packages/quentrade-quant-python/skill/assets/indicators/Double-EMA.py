# Quentrade Signal Bot Strategy — Double EMA (DEMA) Crossover
# Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot) Python 3.11 AST Sandbox.

LENGTH = 9


def on_bar(ctx):
    dema_now = ctx.dema(LENGTH)
    dema_prev = ctx.get("prev_dema", dema_now)
    ctx.set("prev_dema", dema_now)

    if ctx.bar_index() < LENGTH * 2:
        return

    c = ctx.close()
    prev_c = ctx.close_at(1)

    if prev_c <= dema_prev and c > dema_now:
        if ctx.is_short():
            ctx.exit_short()
        if not ctx.is_long():
            ctx.enter_long()
    elif prev_c >= dema_prev and c < dema_now:
        if ctx.is_long():
            ctx.exit_long()
        if not ctx.is_short():
            ctx.enter_short()
