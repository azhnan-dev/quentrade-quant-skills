# Quentrade Signal Bot Strategy — Elder's Force Index (EFI) Crossover
# Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot) Python 3.11 AST Sandbox.

LENGTH = 13


def on_bar(ctx):
    if ctx.bar_index() == 0:
        return

    raw_fi = (ctx.close() - ctx.close_at(1)) * ctx.volume()
    alpha = 2.0 / float(LENGTH + 1)

    if ctx.get("has_efi", 0.0) == 0.0:
        efi = raw_fi
        prev_efi = efi
        ctx.set("has_efi", 1.0)
    else:
        prev_efi = ctx.get("efi", 0.0)
        efi = alpha * raw_fi + (1.0 - alpha) * prev_efi

    ctx.set("efi", efi)

    if ctx.bar_index() < LENGTH + 1:
        return

    if prev_efi <= 0.0 and efi > 0.0:
        if ctx.is_short():
            ctx.exit_short()
        if not ctx.is_long():
            ctx.enter_long()
    elif prev_efi >= 0.0 and efi < 0.0:
        if ctx.is_long():
            ctx.exit_long()
        if not ctx.is_short():
            ctx.enter_short()
