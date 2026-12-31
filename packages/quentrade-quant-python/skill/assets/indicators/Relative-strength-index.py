# Quentrade Signal Bot Strategy — Relative Strength Index (RSI Reversal)
# Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot) Python 3.11 AST Sandbox.

RSI_LEN = 14
OVERBOUGHT = 70.0
OVERSOLD = 30.0


def on_bar(ctx):
    if ctx.bar_index() < RSI_LEN + 1:
        return

    rsi_now = ctx.rsi(RSI_LEN)
    rsi_prev = ctx.prev_rsi(RSI_LEN)

    long_sig = rsi_prev <= OVERSOLD and rsi_now > OVERSOLD
    short_sig = rsi_prev >= OVERBOUGHT and rsi_now < OVERBOUGHT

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
    elif ctx.is_long() and rsi_now >= OVERBOUGHT:
        ctx.exit_long()
    elif ctx.is_short() and rsi_now <= OVERSOLD:
        ctx.exit_short()
