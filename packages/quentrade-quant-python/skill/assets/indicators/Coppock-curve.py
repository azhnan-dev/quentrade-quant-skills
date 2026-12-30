# Quentrade Signal Bot Strategy — Coppock Curve Zero-Line Crossover
# Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot) Python 3.11 AST Sandbox.

WMA_LEN = 10
LONG_ROC_LEN = 14
SHORT_ROC_LEN = 11


def _roc_at(ctx, shift, length):
    prev = ctx.close_at(shift + length)
    if prev == 0.0:
        return 0.0
    return 100.0 * (ctx.close_at(shift) - prev) / prev


def _coppock(ctx, shift):
    num = 0.0
    den = float(WMA_LEN * (WMA_LEN + 1) // 2)
    for k in range(WMA_LEN):
        w = float(WMA_LEN - k)
        roc_sum = _roc_at(ctx, shift + k, LONG_ROC_LEN) + _roc_at(ctx, shift + k, SHORT_ROC_LEN)
        num += w * roc_sum
    return num / den


def on_bar(ctx):
    warmup = max(LONG_ROC_LEN, SHORT_ROC_LEN) + WMA_LEN
    if ctx.bar_index() < warmup:
        return

    curve_now = _coppock(ctx, 0)
    curve_prev = _coppock(ctx, 1)

    if curve_prev <= 0.0 and curve_now > 0.0:
        if ctx.is_short():
            ctx.exit_short()
        if not ctx.is_long():
            ctx.enter_long()
    elif curve_prev >= 0.0 and curve_now < 0.0:
        if ctx.is_long():
            ctx.exit_long()
        if not ctx.is_short():
            ctx.enter_short()
