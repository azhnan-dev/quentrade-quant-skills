# Quentrade Signal Bot Strategy — Auto Fib Retracement Bounce & Target
# Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot) Python 3.11 AST Sandbox.

DEVIATION = 3.0
DEPTH = 10
HALF_DEPTH = 5
ENTRY_RATIO = 0.5
SL_RATIO = 0.786
TP_RATIO = 0.0


def _is_pivot_high(ctx, half_len, full_len):
    cand = ctx.high_at(half_len)
    for i in range(full_len + 1):
        if ctx.high_at(i) > cand:
            return False, cand
    return True, cand


def _is_pivot_low(ctx, half_len, full_len):
    cand = ctx.low_at(half_len)
    for i in range(full_len + 1):
        if ctx.low_at(i) < cand:
            return False, cand
    return True, cand


def on_bar(ctx):
    if ctx.bar_index() < DEPTH:
        return

    atr10 = ctx.atr(10)
    c = ctx.close()
    if atr10 <= 0.0 or c <= 0.0:
        return

    zz_dir = int(ctx.get("zz_dir", 0.0))
    p_start = ctx.get("p_start", 0.0)
    p_end = ctx.get("p_end", 0.0)
    has_leg = int(ctx.get("has_leg", 0.0))

    has_h, cand_h = _is_pivot_high(ctx, HALF_DEPTH, DEPTH)
    has_l, cand_l = _is_pivot_low(ctx, HALF_DEPTH, DEPTH)
    dev_req = (atr10 / c) * DEVIATION

    if zz_dir == 0:
        if has_h:
            p_end = cand_h
            zz_dir = 1
        elif has_l:
            p_end = cand_l
            zz_dir = -1
    elif zz_dir == 1:
        if has_h and cand_h > p_end:
            p_end = cand_h
        if has_l and cand_l < p_end and p_end > 0.0 and (p_end - cand_l) / p_end >= dev_req:
            p_start = p_end
            p_end = cand_l
            zz_dir = -1
            has_leg = 1
    else:
        if has_l and cand_l < p_end:
            p_end = cand_l
        if has_h and cand_h > p_end and p_end > 0.0 and (cand_h - p_end) / p_end >= dev_req:
            p_start = p_end
            p_end = cand_h
            zz_dir = 1
            has_leg = 1

    ctx.set("zz_dir", float(zz_dir))
    ctx.set("p_start", p_start)
    ctx.set("p_end", p_end)
    ctx.set("has_leg", float(has_leg))

    if has_leg == 0 or ctx.bar_index() < DEPTH + 1:
        return

    fib_start = p_end
    fib_height = (-1.0 if p_end > p_start else 1.0) * abs(p_start - p_end)
    if abs(fib_height) <= 0.0:
        return

    lvl_entry = fib_start + fib_height * ENTRY_RATIO
    lvl_sl = fib_start + fib_height * SL_RATIO
    lvl_tp = fib_start + fib_height * TP_RATIO
    prev_c = ctx.close_at(1)

    long_sig = zz_dir > 0 and prev_c <= lvl_entry and c > lvl_entry
    short_sig = zz_dir < 0 and prev_c >= lvl_entry and c < lvl_entry

    if long_sig:
        if ctx.is_short():
            ctx.exit_short()
        if not ctx.is_long():
            ctx.set("trade_sl", lvl_sl)
            ctx.set("trade_tp", lvl_tp)
            ctx.set("has_trade", 1.0)
            ctx.enter_long()
    elif short_sig:
        if ctx.is_long():
            ctx.exit_long()
        if not ctx.is_short():
            ctx.set("trade_sl", lvl_sl)
            ctx.set("trade_tp", lvl_tp)
            ctx.set("has_trade", 1.0)
            ctx.enter_short()
    elif ctx.get("has_trade", 0.0) > 0.0:
        trade_sl = ctx.get("trade_sl", 0.0)
        trade_tp = ctx.get("trade_tp", 0.0)
        if ctx.is_long() and (c >= trade_tp or c < trade_sl):
            ctx.exit_long()
            ctx.set("has_trade", 0.0)
        elif ctx.is_short() and (c <= trade_tp or c > trade_sl):
            ctx.exit_short()
            ctx.set("has_trade", 0.0)
