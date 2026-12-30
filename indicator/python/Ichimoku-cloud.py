# Quentrade Signal Bot Strategy — Ichimoku Cloud (TK Cross + Kumo Filter)
# Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot) Python 3.11 AST Sandbox.

CONVERSION_PERIODS = 9
BASE_PERIODS = 26
SPAN_B_PERIODS = 52
DISPLACEMENT = 26


def _donchian(ctx, shift, length):
    hi = ctx.high_at(shift)
    lo = ctx.low_at(shift)
    for k in range(1, length):
        h = ctx.high_at(shift + k)
        l = ctx.low_at(shift + k)
        if h > hi:
            hi = h
        if l < lo:
            lo = l
    return 0.5 * (hi + lo)


def on_bar(ctx):
    if ctx.bar_index() < SPAN_B_PERIODS + DISPLACEMENT:
        return

    tenkan = _donchian(ctx, 0, CONVERSION_PERIODS)
    kijun = _donchian(ctx, 0, BASE_PERIODS)
    prev_tenkan = _donchian(ctx, 1, CONVERSION_PERIODS)
    prev_kijun = _donchian(ctx, 1, BASE_PERIODS)

    cloud_shift = DISPLACEMENT - 1
    span_a = 0.5 * (_donchian(ctx, cloud_shift, CONVERSION_PERIODS) + _donchian(ctx, cloud_shift, BASE_PERIODS))
    span_b = _donchian(ctx, cloud_shift, SPAN_B_PERIODS)
    kumo_top = max(span_a, span_b)
    kumo_bot = min(span_a, span_b)

    prev_span_a = 0.5 * (_donchian(ctx, cloud_shift + 1, CONVERSION_PERIODS) + _donchian(ctx, cloud_shift + 1, BASE_PERIODS))
    prev_span_b = _donchian(ctx, cloud_shift + 1, SPAN_B_PERIODS)
    prev_kumo_top = max(prev_span_a, prev_span_b)
    prev_kumo_bot = min(prev_span_a, prev_span_b)

    c = ctx.close()
    prev_c = ctx.close_at(1)
    bull_now = tenkan > kijun and c > kumo_top
    prev_bull = prev_tenkan > prev_kijun and prev_c > prev_kumo_top
    bear_now = tenkan < kijun and c < kumo_bot
    prev_bear = prev_tenkan < prev_kijun and prev_c < prev_kumo_bot
    long_sig = bull_now and not prev_bull
    short_sig = bear_now and not prev_bear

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
    elif ctx.is_long() and c < kijun:
        ctx.exit_long()
    elif ctx.is_short() and c > kijun:
        ctx.exit_short()
