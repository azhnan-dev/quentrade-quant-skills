# Quentrade Signal Bot Strategy — Commodity Channel Index (CCI + Smoothing MA Cross)
# Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot) Python 3.11 AST Sandbox.

LENGTH = 20
MA_LEN = 14


def _cci_at(ctx, shift, length):
    total = 0.0
    for k in range(length):
        idx_k = shift + k
        total += (ctx.high_at(idx_k) + ctx.low_at(idx_k) + ctx.close_at(idx_k)) / 3.0
    mean = total / float(length)
    dev_sum = 0.0
    for k in range(length):
        idx_k = shift + k
        tp = (ctx.high_at(idx_k) + ctx.low_at(idx_k) + ctx.close_at(idx_k)) / 3.0
        dev_sum += abs(tp - mean)
    mean_dev = dev_sum / float(length)
    if mean_dev <= 1e-12:
        return 0.0
    tp0 = (ctx.high_at(shift) + ctx.low_at(shift) + ctx.close_at(shift)) / 3.0
    return (tp0 - mean) / (0.015 * mean_dev)


def on_bar(ctx):
    if ctx.bar_index() < LENGTH + MA_LEN:
        return

    cci_now = _cci_at(ctx, 0, LENGTH)
    cci_prev = 0.0
    ma_sum_now = cci_now
    for m in range(1, MA_LEN):
        v = _cci_at(ctx, m, LENGTH)
        if m == 1:
            cci_prev = v
        ma_sum_now += v
    cci_tail = _cci_at(ctx, MA_LEN, LENGTH)
    sig_now = ma_sum_now / float(MA_LEN)
    sig_prev = (ma_sum_now - cci_now + cci_tail) / float(MA_LEN)

    if cci_prev <= sig_prev and cci_now > sig_now:
        if ctx.is_short():
            ctx.exit_short()
        if not ctx.is_long():
            ctx.enter_long()
    elif cci_prev >= sig_prev and cci_now < sig_now:
        if ctx.is_long():
            ctx.exit_long()
        if not ctx.is_short():
            ctx.enter_short()
