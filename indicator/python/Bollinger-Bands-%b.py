# Quentrade Signal Bot Strategy — Bollinger Bands %b Reversion & Breakout
# Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot) Python 3.11 AST Sandbox.

BB_LENGTH = 20
BB_MULT = 2.0


def on_bar(ctx):
    if ctx.bar_index() < BB_LENGTH + 2:
        return

    upper = ctx.bb_upper(BB_LENGTH, BB_MULT)
    lower = ctx.bb_lower(BB_LENGTH, BB_MULT)
    mid = ctx.bb_mid(BB_LENGTH)
    close = ctx.close()
    band_width = max(upper - lower, 1e-9)
    bbr = (close - lower) / band_width
    rsi = ctx.rsi(14)

    if bbr < 0.05 and rsi < 36.0 and ctx.is_flat():
        ctx.enter_long()
    elif bbr > 0.95 and rsi > 64.0 and ctx.is_flat():
        ctx.enter_short()
    elif ctx.is_long() and (close >= mid or bbr >= 0.85):
        ctx.exit_long()
    elif ctx.is_short() and (close <= mid or bbr <= 0.15):
        ctx.exit_short()
