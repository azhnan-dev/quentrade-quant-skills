# Quentrade Signal Bot Strategy — Ichimoku Supertrend Flow (Multi-Indicator + Risk Management)
# Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot) Python 3.11 AST Sandbox.

TENKAN_LEN = 9
KIJUN_LEN = 26
SENKOU_LEN = 52
KUMO_OFFSET = 26
ST_PERIOD = 10
ST_MULT = 3.0
MFI_LEN = 14
MFI_BULL = 52.0
MFI_BEAR = 48.0
ATR_LEN = 14
SL_MULT = 2.5


def donch_avg_at(ctx, length, shift):
    return (ctx.highest_at(length, shift) + ctx.lowest_at(length, shift)) * 0.5


def on_bar(ctx):
    if ctx.bar_index() < SENKOU_LEN + KUMO_OFFSET + 2:
        return

    span_a = (donch_avg_at(ctx, TENKAN_LEN, KUMO_OFFSET) + donch_avg_at(ctx, KIJUN_LEN, KUMO_OFFSET)) * 0.5
    span_b = donch_avg_at(ctx, SENKOU_LEN, KUMO_OFFSET)
    cloud_top = max(span_a, span_b)
    cloud_bot = min(span_a, span_b)

    st_dir = ctx.supertrend_dir(ST_PERIOD, ST_MULT)
    mfi_val = ctx.mfi(MFI_LEN)
    atr_val = ctx.atr(ATR_LEN)
    c = ctx.close()
    prev_c = ctx.close_at(1)

    prev_st_dir = ctx.get("prev_st_dir", st_dir)
    prev_ct = ctx.get("prev_ct", cloud_top)
    prev_cb = ctx.get("prev_cb", cloud_bot)
    ctx.set("prev_st_dir", st_dir)
    ctx.set("prev_ct", cloud_top)
    ctx.set("prev_cb", cloud_bot)

    long_trig = prev_st_dir < 0.0 or prev_c <= prev_ct
    short_trig = prev_st_dir > 0.0 or prev_c >= prev_cb
    long_sig = c > cloud_top and st_dir > 0.0 and mfi_val > MFI_BULL and long_trig
    short_sig = c < cloud_bot and st_dir < 0.0 and mfi_val < MFI_BEAR and short_trig

    sl = ctx.get("sl", 0.0)
    exit_long_hit = ctx.is_long() and (st_dir < 0.0 or c <= sl)
    exit_short_hit = ctx.is_short() and (st_dir > 0.0 or c >= sl)

    # Exit menang atas sinyal masuk yang searah dengan posisi.
    if long_sig and not exit_long_hit:
        if ctx.is_short():
            ctx.exit_short()
        if not ctx.is_long():
            risk = max(SL_MULT * atr_val, c * 0.002)
            ctx.set("sl", c - risk)
            ctx.enter_long()
    elif short_sig and not exit_short_hit:
        if ctx.is_long():
            ctx.exit_long()
        if not ctx.is_short():
            risk = max(SL_MULT * atr_val, c * 0.002)
            ctx.set("sl", c + risk)
            ctx.enter_short()
    else:
        if exit_long_hit:
            ctx.exit_long()
        if exit_short_hit:
            ctx.exit_short()
