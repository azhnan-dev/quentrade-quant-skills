# Quentrade Signal Bot Strategy — Stochastic (%K / %D Oversold-Overbought Cross)
# Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot) Python 3.11 AST Sandbox.

PERIOD_K = 14
SMOOTH_K = 1
PERIOD_D = 3


def _raw_k(ctx, shift):
    hi = ctx.high_at(shift)
    lo = ctx.low_at(shift)
    for k in range(1, PERIOD_K):
        hk = ctx.high_at(shift + k)
        lk = ctx.low_at(shift + k)
        if hk > hi:
            hi = hk
        if lk < lo:
            lo = lk
    span = hi - lo
    if span <= 0.0:
        return 50.0
    return 100.0 * (ctx.close_at(shift) - lo) / span


def _stoch_k(ctx, shift):
    total = 0.0
    for k in range(SMOOTH_K):
        total += _raw_k(ctx, shift + k)
    return total / float(SMOOTH_K)


def _stoch_kd(ctx, shift):
    k_now = _stoch_k(ctx, shift)
    d_sum = k_now
    for m in range(1, PERIOD_D):
        d_sum += _stoch_k(ctx, shift + m)
    return k_now, d_sum / float(PERIOD_D)


def on_bar(ctx):
    if ctx.bar_index() < PERIOD_K + SMOOTH_K + PERIOD_D:
        return

    k_now, d_now = _stoch_kd(ctx, 0)
    k_prev, d_prev = _stoch_kd(ctx, 1)

    cross_up = k_prev <= d_prev and k_now > d_now
    cross_dn = k_prev >= d_prev and k_now < d_now
    long_sig = cross_up and k_prev < 20.0
    short_sig = cross_dn and k_prev > 80.0

    if long_sig:
        if ctx.is_short():
            ctx.exit_short()
        if not ctx.is_long():
            ctx.enter_long()
    elif short_sig:
        if ctx.is_long():
            ctx.exit_long()
        if not ctx.is_short():
            ctx.enter_short()
    elif ctx.is_long() and cross_dn and k_prev > 50.0:
        ctx.exit_long()
    elif ctx.is_short() and cross_up and k_prev < 50.0:
        ctx.exit_short()
