# Quentrade Signal Bot Strategy — Volatility Squeeze Momentum (Multi-Indicator + Risk Management)
# Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot) Python 3.11 AST Sandbox.

EMA_BIAS_LEN = 50
BB_LEN = 20
BB_MULT = 2.0
KC_MULT = 1.5
MACD_FAST = 12
MACD_SLOW = 26
MACD_SIG = 9
ATR_LEN = 14
SL_MULT = 1.8
TP_R = 3.0


def on_bar(ctx):
    ema_bias = ctx.ema(EMA_BIAS_LEN)
    bb_u = ctx.bb_upper(BB_LEN, BB_MULT)
    bb_l = ctx.bb_lower(BB_LEN, BB_MULT)
    kc_u = ctx.keltner_upper(BB_LEN, KC_MULT)
    kc_l = ctx.keltner_lower(BB_LEN, KC_MULT)
    hist = ctx.macd_hist(MACD_FAST, MACD_SLOW, MACD_SIG)
    atr_val = ctx.atr(ATR_LEN)
    c = ctx.close()

    sqz_now = bb_u < kc_u and bb_l > kc_l
    prev_sqz = ctx.get("prev_sqz", 0.0) > 0.5
    prev_hist = ctx.get("prev_hist", hist)
    ctx.set("prev_sqz", 1.0 if sqz_now else 0.0)
    ctx.set("prev_hist", hist)

    warmup = max(EMA_BIAS_LEN, MACD_SLOW + MACD_SIG) + 2
    if ctx.bar_index() < warmup:
        return

    sqz_fire = prev_sqz and not sqz_now
    long_sig = sqz_fire and c > ema_bias and hist > 0.0 and hist > prev_hist
    short_sig = sqz_fire and c < ema_bias and hist < 0.0 and hist < prev_hist

    sl = ctx.get("sl", 0.0)
    tp = ctx.get("tp", 0.0)

    exit_long_hit = ctx.is_long() and (c <= sl or c >= tp or (hist < 0.0 and hist < prev_hist))
    exit_short_hit = ctx.is_short() and (c >= sl or c <= tp or (hist > 0.0 and hist > prev_hist))

    # Exit menang atas sinyal masuk yang searah dengan posisi.
    if long_sig and not exit_long_hit:
        if ctx.is_short():
            ctx.exit_short()
        if not ctx.is_long():
            risk = max(SL_MULT * atr_val, c * 0.002)
            ctx.set("sl", c - risk)
            ctx.set("tp", c + TP_R * risk)
            ctx.enter_long()
    elif short_sig and not exit_short_hit:
        if ctx.is_long():
            ctx.exit_long()
        if not ctx.is_short():
            risk = max(SL_MULT * atr_val, c * 0.002)
            ctx.set("sl", c + risk)
            ctx.set("tp", c - TP_R * risk)
            ctx.enter_short()
    else:
        if exit_long_hit:
            ctx.exit_long()
        if exit_short_hit:
            ctx.exit_short()
