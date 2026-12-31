# Quentrade Signal Bot Strategy — True Strength Index (TSI) Signal Cross
# Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot) Python 3.11 AST Sandbox.

LONG_LEN = 25
SHORT_LEN = 13
SIG_LEN = 13


def on_bar(ctx):
    if ctx.bar_index() == 0:
        return

    pc = ctx.close() - ctx.close_at(1)
    abs_pc = abs(pc)

    a1 = 2.0 / float(LONG_LEN + 1)
    a2 = 2.0 / float(SHORT_LEN + 1)
    a_sig = 2.0 / float(SIG_LEN + 1)

    if ctx.get("has_tsi", 0.0) == 0.0:
        e1_pc, e2_pc = pc, pc
        e1_abs, e2_abs = abs_pc, abs_pc
        tsi_val = 100.0 * (e2_pc / e2_abs) if e2_abs > 1e-12 else 0.0
        sig_val = tsi_val
        prev_tsi, prev_sig = tsi_val, sig_val
        ctx.set("has_tsi", 1.0)
    else:
        e1_pc = a1 * pc + (1.0 - a1) * ctx.get("e1_pc", 0.0)
        e2_pc = a2 * e1_pc + (1.0 - a2) * ctx.get("e2_pc", 0.0)
        e1_abs = a1 * abs_pc + (1.0 - a1) * ctx.get("e1_abs", 0.0)
        e2_abs = a2 * e1_abs + (1.0 - a2) * ctx.get("e2_abs", 0.0)
        tsi_val = 100.0 * (e2_pc / e2_abs) if e2_abs > 1e-12 else 0.0
        prev_tsi = ctx.get("prev_tsi", tsi_val)
        prev_sig = ctx.get("prev_sig", tsi_val)
        sig_val = a_sig * tsi_val + (1.0 - a_sig) * prev_sig

    ctx.set("e1_pc", e1_pc)
    ctx.set("e2_pc", e2_pc)
    ctx.set("e1_abs", e1_abs)
    ctx.set("e2_abs", e2_abs)
    ctx.set("prev_tsi", tsi_val)
    ctx.set("prev_sig", sig_val)

    if ctx.bar_index() < LONG_LEN + SHORT_LEN + SIG_LEN:
        return

    if prev_tsi <= prev_sig and tsi_val > sig_val:
        if ctx.is_short():
            ctx.exit_short()
        if not ctx.is_long():
            ctx.enter_long()
    elif prev_tsi >= prev_sig and tsi_val < sig_val:
        if ctx.is_long():
            ctx.exit_long()
        if not ctx.is_short():
            ctx.enter_short()
