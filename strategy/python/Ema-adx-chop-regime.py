# Quentrade Signal Bot Strategy — EMA ADX Volume Regime (Multi-Indicator + Risk Management)
# Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot) Python 3.11 AST Sandbox.

FAST_LEN = 21
SLOW_LEN = 55
ADX_LEN = 14
ADX_MIN = 22.0
VOL_LEN = 20
VOL_MULT = 1.1
ATR_LEN = 14
SL_MULT = 1.5
TP_R = 2.5


def on_bar(ctx):
    if ctx.bar_index() < SLOW_LEN + 2:
        return

    fast_ema = ctx.ema(FAST_LEN)
    prev_fast = ctx.ema_at(FAST_LEN, 1)
    slow_ema = ctx.ema(SLOW_LEN)
    prev_slow = ctx.ema_at(SLOW_LEN, 1)
    adx_val = ctx.adx(ADX_LEN)
    vol_ma = ctx.volume_sma(VOL_LEN)
    atr_val = ctx.atr(ATR_LEN)
    c = ctx.close()

    vol_ok = ctx.volume() > vol_ma * VOL_MULT
    bull_x = ctx.crossover(fast_ema, slow_ema, prev_fast, prev_slow)
    bear_x = ctx.crossunder(fast_ema, slow_ema, prev_fast, prev_slow)
    long_sig = bull_x and adx_val >= ADX_MIN and vol_ok
    short_sig = bear_x and adx_val >= ADX_MIN and vol_ok

    entry_px = ctx.get("entry_px", 0.0)
    risk_amt = ctx.get("risk_amt", 0.0)
    sl = ctx.get("sl", 0.0)
    tp = ctx.get("tp", 0.0)

    exit_long_hit = ctx.is_long() and (c <= sl or c >= tp or fast_ema < slow_ema)
    exit_short_hit = ctx.is_short() and (c >= sl or c <= tp or fast_ema > slow_ema)

    # Exit di atas memakai stop dari bar sebelumnya; geseran stop bar ini baru berlaku di bar berikutnya.
    if ctx.is_long() and entry_px > 0.0 and ctx.high() >= entry_px + risk_amt:
        if entry_px > sl:
            sl = entry_px
            ctx.set("sl", sl)
    elif ctx.is_short() and entry_px > 0.0 and ctx.low() <= entry_px - risk_amt:
        if entry_px < sl:
            sl = entry_px
            ctx.set("sl", sl)

    # Exit menang atas sinyal masuk yang searah dengan posisi.
    if long_sig and not exit_long_hit:
        if ctx.is_short():
            ctx.exit_short()
        if not ctx.is_long():
            risk = max(SL_MULT * atr_val, c * 0.002)
            ctx.set("entry_px", c)
            ctx.set("risk_amt", risk)
            ctx.set("sl", c - risk)
            ctx.set("tp", c + TP_R * risk)
            ctx.enter_long()
    elif short_sig and not exit_short_hit:
        if ctx.is_long():
            ctx.exit_long()
        if not ctx.is_short():
            risk = max(SL_MULT * atr_val, c * 0.002)
            ctx.set("entry_px", c)
            ctx.set("risk_amt", risk)
            ctx.set("sl", c + risk)
            ctx.set("tp", c - TP_R * risk)
            ctx.enter_short()
    else:
        if exit_long_hit:
            ctx.exit_long()
        if exit_short_hit:
            ctx.exit_short()
