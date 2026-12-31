# Quentrade Signal Bot Strategy — Triple EMA (TEMA) Crossover
# Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot) Python 3.11 AST Sandbox.

LENGTH = 9


def on_bar(ctx):
    tema_now = ctx.tema(LENGTH)
    tema_prev = ctx.get("prev_tema", tema_now)
    ctx.set("prev_tema", tema_now)

    if ctx.bar_index() < LENGTH * 3:
        return

    c = ctx.close()
    prev_c = ctx.close_at(1)

    if prev_c <= tema_prev and c > tema_now:
        if ctx.is_short():
            ctx.exit_short()
        if not ctx.is_long():
            ctx.enter_long()
    elif prev_c >= tema_prev and c < tema_now:
        if ctx.is_long():
            ctx.exit_long()
        if not ctx.is_short():
            ctx.enter_short()
