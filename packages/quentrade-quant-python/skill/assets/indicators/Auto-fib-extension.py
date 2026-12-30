# Quentrade Signal Bot Strategy — Auto Fib Extension Breakout & Target
# Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot) Python 3.11 AST Sandbox.

DEPTH = 10
HALF_DEPTH = 5
UPPER_THRESHOLD = 0.236
LOWER_THRESHOLD = 1.0
ENTRY_RATIO = 0.382
TP_RATIO = 1.618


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

    piv_count = int(ctx.get("piv_count", 0.0))
    is_high_last = int(ctx.get("is_high_last", 0.0))
    p0 = ctx.get("p0", 0.0)
    p1 = ctx.get("p1", 0.0)
    p2 = ctx.get("p2", 0.0)
    active_dir = int(ctx.get("active_dir", 0.0))
    fib_base = ctx.get("fib_base", 0.0)
    fib_diff = ctx.get("fib_diff", 0.0)

    has_h, cand_h = _is_pivot_high(ctx, HALF_DEPTH, DEPTH)
    has_l, cand_l = _is_pivot_low(ctx, HALF_DEPTH, DEPTH)

    if is_high_last == 1 and has_h:
        if cand_h > p0:
            p0 = cand_h
        has_h = False
    elif is_high_last == -1 and has_l:
        if cand_l < p0:
            p0 = cand_l
        has_l = False

    if has_h:
        p2 = p1
        p1 = p0
        p0 = cand_h
        is_high_last = 1
        piv_count = min(3, piv_count + 1)

    if has_l:
        p2 = p1
        p1 = p0
        p0 = cand_l
        is_high_last = -1
        piv_count = min(3, piv_count + 1)

    if piv_count >= 3:
        ab = abs(p2 - p1)
        if ab > 0.0:
            if is_high_last < 0:
                retrace = p1 - p0
                if UPPER_THRESHOLD * ab <= retrace <= LOWER_THRESHOLD * ab:
                    active_dir = 1
                    fib_base = p0
                    fib_diff = ab
            elif is_high_last > 0:
                retrace = p0 - p1
                if UPPER_THRESHOLD * ab <= retrace <= LOWER_THRESHOLD * ab:
                    active_dir = -1
                    fib_base = p0
                    fib_diff = -ab

    ctx.set("piv_count", float(piv_count))
    ctx.set("is_high_last", float(is_high_last))
    ctx.set("p0", p0)
    ctx.set("p1", p1)
    ctx.set("p2", p2)
    ctx.set("active_dir", float(active_dir))
    ctx.set("fib_base", fib_base)
    ctx.set("fib_diff", fib_diff)

    if active_dir == 0 or ctx.bar_index() < DEPTH + 1:
        return

    c = ctx.close()
    prev_c = ctx.close_at(1)
    lvl_0 = fib_base
    lvl_entry = fib_base + fib_diff * ENTRY_RATIO
    lvl_tp = fib_base + fib_diff * TP_RATIO

    long_sig = active_dir > 0 and prev_c <= lvl_entry and c > lvl_entry
    short_sig = active_dir < 0 and prev_c >= lvl_entry and c < lvl_entry

    if long_sig:
        if ctx.is_short():
            ctx.exit_short()
        if not ctx.is_long():
            ctx.set("trade_sl", lvl_0)
            ctx.set("trade_tp", lvl_tp)
            ctx.set("has_trade", 1.0)
            ctx.enter_long()
    elif short_sig:
        if ctx.is_long():
            ctx.exit_long()
        if not ctx.is_short():
            ctx.set("trade_sl", lvl_0)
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
