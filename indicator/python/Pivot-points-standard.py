# Quentrade Signal Bot Strategy — Pivot Points Standard (Classic P/R1/S1 Breakout)
# Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot) Python 3.11 AST Sandbox.

PIVOT_BARS = 24


def on_bar(ctx):
    idx = int(ctx.bar_index())
    h = ctx.high()
    l = ctx.low()
    c = ctx.close()

    if idx == 0:
        ctx.set("cur_h", h)
        ctx.set("cur_l", l)
        ctx.set("cur_c", c)
        return

    cur_h = ctx.get("cur_h", h)
    cur_l = ctx.get("cur_l", l)
    cur_c = ctx.get("cur_c", c)
    piv_ready = ctx.get("piv_ready", 0.0) > 0.0
    pp = ctx.get("pp", 0.0)
    r1 = ctx.get("r1", 0.0)
    s1 = ctx.get("s1", 0.0)
    prev_r1 = r1
    prev_s1 = s1

    if idx % PIVOT_BARS == 0:
        pp = (cur_h + cur_l + cur_c) / 3.0
        r1 = 2.0 * pp - cur_l
        s1 = 2.0 * pp - cur_h
        piv_ready = True
        cur_h = h
        cur_l = l
        cur_c = c
    else:
        cur_h = max(cur_h, h)
        cur_l = min(cur_l, l)
        cur_c = c

    ctx.set("cur_h", cur_h)
    ctx.set("cur_l", cur_l)
    ctx.set("cur_c", cur_c)
    ctx.set("pp", pp)
    ctx.set("r1", r1)
    ctx.set("s1", s1)
    ctx.set("piv_ready", 1.0 if piv_ready else 0.0)

    has_prev_piv = ctx.get("has_prev_piv", 0.0) > 0.0
    ctx.set("has_prev_piv", 1.0 if piv_ready else 0.0)
    if not piv_ready or not has_prev_piv:
        return

    prev_c = ctx.close_at(1)
    long_sig = prev_c <= prev_r1 and c > r1
    short_sig = prev_c >= prev_s1 and c < s1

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
    elif ctx.is_long() and c < pp:
        ctx.exit_long()
    elif ctx.is_short() and c > pp:
        ctx.exit_short()
