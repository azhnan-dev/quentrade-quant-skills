# Quentrade Signal Bot Strategy — Chande Momentum Oscillator (CMO) Zero-Line Cross
# Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot) Python 3.11 AST Sandbox.

LENGTH = 9


def _cmo(ctx, shift, length):
    sm1 = 0.0
    sm2 = 0.0
    for k in range(length):
        diff = ctx.close_at(shift + k) - ctx.close_at(shift + k + 1)
        if diff >= 0.0:
            sm1 += diff
        else:
            sm2 += -diff
    denom = sm1 + sm2
    if denom == 0.0:
        return 0.0
    return 100.0 * (sm1 - sm2) / denom


def on_bar(ctx):
    if ctx.bar_index() < LENGTH + 1:
        return

    cmo_now = _cmo(ctx, 0, LENGTH)
    cmo_prev = _cmo(ctx, 1, LENGTH)

    if cmo_prev <= 0.0 and cmo_now > 0.0:
        if ctx.is_short():
            ctx.exit_short()
        if not ctx.is_long():
            ctx.enter_long()
    elif cmo_prev >= 0.0 and cmo_now < 0.0:
        if ctx.is_long():
            ctx.exit_long()
        if not ctx.is_short():
            ctx.enter_short()
