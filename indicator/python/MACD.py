# Quentrade Signal Bot Strategy — MACD Signal Line Crossover
# Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot) Python 3.11 AST Sandbox.

FAST_LEN = 12
SLOW_LEN = 26
SIG_LEN = 9


def on_bar(ctx):
    macd_now = ctx.macd(FAST_LEN, SLOW_LEN, SIG_LEN)
    sig_now = ctx.macd_signal(FAST_LEN, SLOW_LEN, SIG_LEN)
    prev_macd = ctx.get("prev_macd", macd_now)
    prev_sig = ctx.get("prev_sig", sig_now)
    ctx.set("prev_macd", macd_now)
    ctx.set("prev_sig", sig_now)

    if ctx.bar_index() < SLOW_LEN + SIG_LEN:
        return

    if prev_macd <= prev_sig and macd_now > sig_now:
        if ctx.is_short():
            ctx.exit_short()
        if not ctx.is_long():
            ctx.enter_long()
    elif prev_macd >= prev_sig and macd_now < sig_now:
        if ctx.is_long():
            ctx.exit_long()
        if not ctx.is_short():
            ctx.enter_short()
