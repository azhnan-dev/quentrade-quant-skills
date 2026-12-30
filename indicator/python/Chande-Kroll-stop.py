# Quentrade Signal Bot Strategy — Chande Kroll Stop Breakout & Trailing Stop
# Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot) Python 3.11 AST Sandbox.

P_LEN = 10
X_COEFF = 1.0
Q_LEN = 9


def _chande_kroll(ctx):
    stop_short = ctx.highest_at(P_LEN, 0) - X_COEFF * ctx.atr_at(P_LEN, 0)
    stop_long = ctx.lowest_at(P_LEN, 0) + X_COEFF * ctx.atr_at(P_LEN, 0)
    for k in range(1, Q_LEN):
        atr_k = ctx.atr_at(P_LEN, k)
        fhs = ctx.highest_at(P_LEN, k) - X_COEFF * atr_k
        fls = ctx.lowest_at(P_LEN, k) + X_COEFF * atr_k
        if fhs > stop_short:
            stop_short = fhs
        if fls < stop_long:
            stop_long = fls
    return stop_short, stop_long


def on_bar(ctx):
    stop_short, stop_long = _chande_kroll(ctx)
    has_prev = ctx.get("has_prev", 0.0) > 0.0
    prev_stop_short = ctx.get("prev_stop_short", stop_short)
    prev_stop_long = ctx.get("prev_stop_long", stop_long)
    ctx.set("prev_stop_short", stop_short)
    ctx.set("prev_stop_long", stop_long)
    ctx.set("has_prev", 1.0)

    if ctx.bar_index() < P_LEN + Q_LEN or not has_prev:
        return

    c = ctx.close()
    prev_c = ctx.close_at(1)
    long_sig = prev_c <= prev_stop_short and c > stop_short
    short_sig = prev_c >= prev_stop_long and c < stop_long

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
    elif ctx.is_long() and c < stop_long:
        ctx.exit_long()
    elif ctx.is_short() and c > stop_short:
        ctx.exit_short()
