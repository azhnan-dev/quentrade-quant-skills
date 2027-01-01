# Quentrade Signal Bot Strategy — Trend Breakout ATR (Multi-Indicator + Risk Management)
# Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot) Python 3.11 AST Sandbox.

ADX_LEN = 14
ADX_MIN = 20.0
DONCH_LEN = 20
CMF_LEN = 20
CMF_THRESH = 0.05
ATR_LEN = 14
TRAIL_MULT = 2.0
TP_R = 3.5


def cmf(ctx, length):
    ad_sum = 0.0
    vol_sum = 0.0
    for k in range(length):
        h = ctx.high_at(k)
        l = ctx.low_at(k)
        c = ctx.close_at(k)
        v = ctx.volume_at(k)
        if h != l:
            ad_sum += ((2.0 * c - l - h) / (h - l)) * v
        vol_sum += v
    if vol_sum == 0.0:
        return 0.0
    return ad_sum / vol_sum


def on_bar(ctx):
    if ctx.bar_index() < DONCH_LEN + ADX_LEN + 2:
        return

    adx_val = ctx.adx(ADX_LEN)
    pdi = ctx.plus_di(ADX_LEN)
    mdi = ctx.minus_di(ADX_LEN)
    donch_hi = ctx.highest_at(DONCH_LEN, 1)
    donch_lo = ctx.lowest_at(DONCH_LEN, 1)
    cmf_val = cmf(ctx, CMF_LEN)
    atr_val = ctx.atr(ATR_LEN)
    c = ctx.close()

    long_sig = adx_val >= ADX_MIN and pdi > mdi and c > donch_hi and cmf_val > CMF_THRESH
    short_sig = adx_val >= ADX_MIN and mdi > pdi and c < donch_lo and cmf_val < -CMF_THRESH

    l_trail = ctx.get("l_trail", 0.0)
    l_tp = ctx.get("l_tp", 1e18)
    s_trail = ctx.get("s_trail", 1e18)
    s_tp = ctx.get("s_tp", 0.0)

    exit_long_hit = ctx.is_long() and (c <= l_trail or c >= l_tp)
    exit_short_hit = ctx.is_short() and (c >= s_trail or c <= s_tp)

    # Exit di atas memakai stop dari bar sebelumnya; geseran stop bar ini baru berlaku di bar berikutnya.
    if ctx.is_long():
        cur_trail = ctx.get("l_trail", 0.0)
        cand = ctx.high() - TRAIL_MULT * atr_val
        if cand > cur_trail:
            cur_trail = cand
            ctx.set("l_trail", cur_trail)
    elif ctx.is_short():
        cur_trail = ctx.get("s_trail", 1e18)
        cand = ctx.low() + TRAIL_MULT * atr_val
        if cand < cur_trail:
            cur_trail = cand
            ctx.set("s_trail", cur_trail)

    # Exit menang atas sinyal masuk yang searah dengan posisi.
    if long_sig and not exit_long_hit:
        if ctx.is_short():
            ctx.exit_short()
        if not ctx.is_long():
            risk = max(TRAIL_MULT * atr_val, c * 0.002)
            ctx.set("l_trail", c - risk)
            ctx.set("l_tp", c + TP_R * risk)
            ctx.enter_long()
    elif short_sig and not exit_short_hit:
        if ctx.is_long():
            ctx.exit_long()
        if not ctx.is_short():
            risk = max(TRAIL_MULT * atr_val, c * 0.002)
            ctx.set("s_trail", c + risk)
            ctx.set("s_tp", c - TP_R * risk)
            ctx.enter_short()
    else:
        if exit_long_hit:
            ctx.exit_long()
        if exit_short_hit:
            ctx.exit_short()
