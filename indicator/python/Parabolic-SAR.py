# Quentrade Signal Bot Strategy — Parabolic SAR Reversal
# Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot) Python 3.11 AST Sandbox.

SAR_START = 0.02
SAR_INC = 0.02
SAR_MAX = 0.2


def on_bar(ctx):
    h = ctx.high()
    l = ctx.low()
    idx = ctx.bar_index()

    if idx == 0:
        ctx.set("is_up", 1.0)
        ctx.set("sar", l)
        ctx.set("ep", h)
        ctx.set("af", SAR_START)
        return

    is_up = ctx.get("is_up", 1.0) > 0.5
    sar = ctx.get("sar", l)
    ep = ctx.get("ep", h)
    af = ctx.get("af", SAR_START)

    sar_next = sar + af * (ep - sar)
    h1 = ctx.high_at(1)
    l1 = ctx.low_at(1)
    h2 = ctx.high_at(2) if idx >= 2 else h1
    l2 = ctx.low_at(2) if idx >= 2 else l1

    flipped_up = False
    flipped_dn = False

    if is_up:
        sar_next = min(sar_next, l1, l2)
        if l < sar_next:
            is_up = False
            sar_next = max(ep, h)
            ep = l
            af = SAR_START
            flipped_dn = True
        else:
            if h > ep:
                ep = h
                af = min(SAR_MAX, af + SAR_INC)
    else:
        sar_next = max(sar_next, h1, h2)
        if h > sar_next:
            is_up = True
            sar_next = min(ep, l)
            ep = h
            af = SAR_START
            flipped_up = True
        else:
            if l < ep:
                ep = l
                af = min(SAR_MAX, af + SAR_INC)

    ctx.set("is_up", 1.0 if is_up else 0.0)
    ctx.set("sar", sar_next)
    ctx.set("ep", ep)
    ctx.set("af", af)

    if idx < 3:
        return

    if flipped_up:
        if ctx.is_short():
            ctx.exit_short()
        if not ctx.is_long():
            ctx.enter_long()
    elif flipped_dn:
        if ctx.is_long():
            ctx.exit_long()
        if not ctx.is_short():
            ctx.enter_short()
