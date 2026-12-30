# Quentrade Signal Bot Strategy — Woodies CCI (Zero-Line Cross & +100/-100 Hook)
# Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot) Python 3.11 AST Sandbox.

CCI_TURBO_LEN = 6
CCI_14_LEN = 14


def _cci_close(ctx, shift, length):
    total = 0.0
    for k in range(length):
        total += ctx.close_at(shift + k)
    mean = total / float(length)
    dev_sum = 0.0
    for k in range(length):
        dev_sum += abs(ctx.close_at(shift + k) - mean)
    mean_dev = dev_sum / float(length)
    if mean_dev == 0.0:
        return 0.0
    return (ctx.close_at(shift) - mean) / (0.015 * mean_dev)


def on_bar(ctx):
    if ctx.bar_index() < CCI_14_LEN + 5:
        return

    cci_turbo = _cci_close(ctx, 0, CCI_TURBO_LEN)
    prev_turbo = _cci_close(ctx, 1, CCI_TURBO_LEN)
    cci14 = _cci_close(ctx, 0, CCI_14_LEN)
    cci14_1 = _cci_close(ctx, 1, CCI_14_LEN)
    cci14_2 = _cci_close(ctx, 2, CCI_14_LEN)
    cci14_3 = _cci_close(ctx, 3, CCI_14_LEN)
    cci14_4 = _cci_close(ctx, 4, CCI_14_LEN)
    cci14_5 = _cci_close(ctx, 5, CCI_14_LEN)

    last5_up = cci14_5 > 0.0 and cci14_4 > 0.0 and cci14_3 > 0.0 and cci14_2 > 0.0 and cci14_1 > 0.0
    last5_dn = cci14_5 < 0.0 and cci14_4 < 0.0 and cci14_3 < 0.0 and cci14_2 < 0.0 and cci14_1 < 0.0

    long_sig = cci14_1 <= 0.0 and cci14 > 0.0 and cci_turbo > 0.0
    short_sig = cci14_1 >= 0.0 and cci14 < 0.0 and cci_turbo < 0.0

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
    elif ctx.is_long():
        hook_exit_l = last5_up and cci14_1 > 100.0 and prev_turbo >= 100.0 and cci_turbo < 100.0
        if cci14 < 0.0 or hook_exit_l:
            ctx.exit_long()
    elif ctx.is_short():
        hook_exit_s = last5_dn and cci14_1 < -100.0 and prev_turbo <= -100.0 and cci_turbo > -100.0
        if cci14 > 0.0 or hook_exit_s:
            ctx.exit_short()
