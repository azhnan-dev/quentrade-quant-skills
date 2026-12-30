# Quentrade Signal Bot Strategy — Ease of Movement (EOM) Zero-Line Crossover
# Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot) Python 3.11 AST Sandbox.

LENGTH = 14
DIVISOR = 10000.0


def _eom(ctx, shift, length):
    total = 0.0
    for k in range(length):
        idx_k = shift + k
        hk = ctx.high_at(idx_k)
        lk = ctx.low_at(idx_k)
        vk = ctx.volume_at(idx_k)
        if vk != 0.0:
            hl2_now = 0.5 * (hk + lk)
            hl2_prev = 0.5 * (ctx.high_at(idx_k + 1) + ctx.low_at(idx_k + 1))
            total += DIVISOR * (hl2_now - hl2_prev) * (hk - lk) / vk
    return total / float(length)


def on_bar(ctx):
    if ctx.bar_index() < LENGTH + 1:
        return

    eom_now = _eom(ctx, 0, LENGTH)
    eom_prev = _eom(ctx, 1, LENGTH)

    if eom_prev <= 0.0 and eom_now > 0.0:
        if ctx.is_short():
            ctx.exit_short()
        if not ctx.is_long():
            ctx.enter_long()
    elif eom_prev >= 0.0 and eom_now < 0.0:
        if ctx.is_long():
            ctx.exit_long()
        if not ctx.is_short():
            ctx.enter_short()
