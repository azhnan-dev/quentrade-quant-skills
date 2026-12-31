# Quentrade Signal Bot Strategy — VWAP Crossover & Fair Value Anchor
# Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot) Python 3.11 AST Sandbox.

SIG_LEN = 20


def on_bar(ctx):
    vwap_val = ctx.vwap(0)
    prev_vwap = ctx.get("prev_vwap", vwap_val)
    ctx.set("prev_vwap", vwap_val)

    if ctx.bar_index() < SIG_LEN + 1:
        return

    ema_sig = ctx.ema(SIG_LEN)
    c = ctx.close()
    prev_c = ctx.close_at(1)
    long_sig = prev_c <= prev_vwap and c > vwap_val and c > ema_sig
    short_sig = prev_c >= prev_vwap and c < vwap_val and c < ema_sig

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
    elif ctx.is_long() and c < vwap_val:
        ctx.exit_long()
    elif ctx.is_short() and c > vwap_val:
        ctx.exit_short()
