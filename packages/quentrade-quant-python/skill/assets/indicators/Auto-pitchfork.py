# Quentrade Signal Bot Strategy — Auto Pitchfork Median Channel
# Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot) Python 3.11 AST Sandbox.

DEPTH = 10
HALF_DEPTH = 5
PRONG_INNER = 0.5
PRONG_OUTER = 1.0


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
    p0_i = ctx.get("p0_i", 0.0)
    p0_y = ctx.get("p0_y", 0.0)
    p1_i = ctx.get("p1_i", 0.0)
    p1_y = ctx.get("p1_y", 0.0)
    p2_i = ctx.get("p2_i", 0.0)
    p2_y = ctx.get("p2_y", 0.0)
    pitch_ready = int(ctx.get("pitch_ready", 0.0))
    mid_i = ctx.get("mid_i", 0.0)
    mid_y = ctx.get("mid_y", 0.0)
    slope = ctx.get("slope", 0.0)
    half_width = ctx.get("half_width", 0.0)

    bar_idx = float(ctx.bar_index())
    piv_idx = bar_idx - float(HALF_DEPTH)
    has_h, cand_h = _is_pivot_high(ctx, HALF_DEPTH, DEPTH)
    has_l, cand_l = _is_pivot_low(ctx, HALF_DEPTH, DEPTH)

    if is_high_last == 1 and has_h:
        if cand_h > p0_y:
            p0_i = piv_idx
            p0_y = cand_h
        has_h = False
    elif is_high_last == -1 and has_l:
        if cand_l < p0_y:
            p0_i = piv_idx
            p0_y = cand_l
        has_l = False

    if has_h:
        p2_i, p2_y = p1_i, p1_y
        p1_i, p1_y = p0_i, p0_y
        p0_i, p0_y = piv_idx, cand_h
        is_high_last = 1
        piv_count = min(3, piv_count + 1)

    if has_l:
        p2_i, p2_y = p1_i, p1_y
        p1_i, p1_y = p0_i, p0_y
        p0_i, p0_y = piv_idx, cand_l
        is_high_last = -1
        piv_count = min(3, piv_count + 1)

    if piv_count >= 3:
        cand_mid_i = 0.5 * (p1_i + p0_i)
        cand_mid_y = 0.5 * (p1_y + p0_y)
        den = cand_mid_i - p2_i
        if abs(den) > 0.0:
            cand_slope = (cand_mid_y - p2_y) / den
            cand_hw = abs((p1_y + cand_slope * (cand_mid_i - p1_i)) - cand_mid_y)
            if cand_hw > 0.0:
                mid_i = cand_mid_i
                mid_y = cand_mid_y
                slope = cand_slope
                half_width = cand_hw
                pitch_ready = 1

    ctx.set("piv_count", float(piv_count))
    ctx.set("is_high_last", float(is_high_last))
    ctx.set("p0_i", p0_i)
    ctx.set("p0_y", p0_y)
    ctx.set("p1_i", p1_i)
    ctx.set("p1_y", p1_y)
    ctx.set("p2_i", p2_i)
    ctx.set("p2_y", p2_y)
    ctx.set("pitch_ready", float(pitch_ready))
    ctx.set("mid_i", mid_i)
    ctx.set("mid_y", mid_y)
    ctx.set("slope", slope)
    ctx.set("half_width", half_width)

    if pitch_ready == 0 or ctx.bar_index() < DEPTH + 1:
        return

    cur_median = mid_y + slope * (bar_idx - mid_i)
    prev_median = mid_y + slope * (bar_idx - 1.0 - mid_i)
    cur_upper = cur_median + half_width * PRONG_OUTER
    cur_lower = cur_median - half_width * PRONG_OUTER
    stop_long = cur_median - half_width * PRONG_INNER
    stop_short = cur_median + half_width * PRONG_INNER

    c = ctx.close()
    prev_c = ctx.close_at(1)

    long_sig = slope > 0.0 and prev_c <= prev_median and c > cur_median and c < cur_upper
    short_sig = slope < 0.0 and prev_c >= prev_median and c < cur_median and c > cur_lower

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
    elif ctx.is_long() and (c >= cur_upper or c < stop_long):
        ctx.exit_long()
    elif ctx.is_short() and (c <= cur_lower or c > stop_short):
        ctx.exit_short()
