# Quentrade Signal Bot Strategy — Stochastic RSI Crossover
# Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot) Python 3.11 AST Sandbox.

RSI_LEN = 14
STOCH_LEN = 14
SMOOTH_K = 3
SMOOTH_D = 3


def _stoch_rsi_raw(ctx, shift):
    cur = ctx.rsi_at(RSI_LEN, shift)
    hi = cur
    lo = cur
    for i in range(1, STOCH_LEN):
        v = ctx.rsi_at(RSI_LEN, shift + i)
        if v > hi:
            hi = v
        if v < lo:
            lo = v
    span = hi - lo
    if span <= 0.0:
        return 50.0
    return 100.0 * (cur - lo) / span


def _stoch_k(ctx, shift):
    total = 0.0
    for j in range(SMOOTH_K):
        total += _stoch_rsi_raw(ctx, shift + j)
    return total / float(SMOOTH_K)


def on_bar(ctx):
    if ctx.bar_index() < RSI_LEN + STOCH_LEN + SMOOTH_K + SMOOTH_D:
        return

    k_now = _stoch_k(ctx, 0)
    k_1 = _stoch_k(ctx, 1)
    k_2 = _stoch_k(ctx, 2)
    k_3 = _stoch_k(ctx, 3)

    d_now = (k_now + k_1 + k_2) / float(SMOOTH_D)
    d_prev = (k_1 + k_2 + k_3) / float(SMOOTH_D)

    cross_up = k_1 <= d_prev and k_now > d_now
    cross_dn = k_1 >= d_prev and k_now < d_now

    if cross_up and k_1 < 20.0:
        if ctx.is_short():
            ctx.exit_short()
        if not ctx.is_long():
            ctx.enter_long()
    elif cross_dn and k_1 > 80.0:
        if ctx.is_long():
            ctx.exit_long()
        if not ctx.is_short():
            ctx.enter_short()
    elif ctx.is_long() and cross_dn and k_1 > 50.0:
        ctx.exit_long()
    elif ctx.is_short() and cross_up and k_1 < 50.0:
        ctx.exit_short()
