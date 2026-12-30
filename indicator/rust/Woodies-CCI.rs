// Quentrade Signal Bot Strategy — Woodies CCI (Zero-Line Cross & +100/-100 Hook) (Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

const CCI_TURBO_LEN: i64 = 6;
const CCI_14_LEN: i64 = 14;

fn cci_close(ctx: &mut StrategyCtx, shift: i64, length: i64) -> f64 {
    let mut total = 0.0;
    for k in 0..length {
        total += ctx.close_at(shift + k);
    }
    let mean = total / (length as f64);
    let mut dev_sum = 0.0;
    for k in 0..length {
        dev_sum += (ctx.close_at(shift + k) - mean).abs();
    }
    let mean_dev = dev_sum / (length as f64);
    if mean_dev == 0.0 {
        return 0.0;
    }
    (ctx.close_at(shift) - mean) / (0.015 * mean_dev)
}

fn on_bar(ctx: &mut StrategyCtx) {
    if ctx.bar_index() < (CCI_14_LEN + 5) as f64 {
        return;
    }

    let cci_turbo = cci_close(ctx, 0, CCI_TURBO_LEN);
    let prev_turbo = cci_close(ctx, 1, CCI_TURBO_LEN);
    let cci14 = cci_close(ctx, 0, CCI_14_LEN);
    let cci14_1 = cci_close(ctx, 1, CCI_14_LEN);
    let cci14_2 = cci_close(ctx, 2, CCI_14_LEN);
    let cci14_3 = cci_close(ctx, 3, CCI_14_LEN);
    let cci14_4 = cci_close(ctx, 4, CCI_14_LEN);
    let cci14_5 = cci_close(ctx, 5, CCI_14_LEN);

    let last5_up = cci14_5 > 0.0 && cci14_4 > 0.0 && cci14_3 > 0.0 && cci14_2 > 0.0 && cci14_1 > 0.0;
    let last5_dn = cci14_5 < 0.0 && cci14_4 < 0.0 && cci14_3 < 0.0 && cci14_2 < 0.0 && cci14_1 < 0.0;

    let long_sig = cci14_1 <= 0.0 && cci14 > 0.0 && cci_turbo > 0.0;
    let short_sig = cci14_1 >= 0.0 && cci14 < 0.0 && cci_turbo < 0.0;

    if long_sig {
        if ctx.is_short() > 0.0 {
            ctx.exit_short();
        }
        if ctx.is_long() == 0.0 {
            ctx.enter_long();
        }
    } else if short_sig {
        if ctx.is_long() > 0.0 {
            ctx.exit_long();
        }
        if ctx.is_short() == 0.0 {
            ctx.enter_short();
        }
    } else if ctx.is_long() > 0.0 {
        let hook_exit_l = last5_up && cci14_1 > 100.0 && prev_turbo >= 100.0 && cci_turbo < 100.0;
        if cci14 < 0.0 || hook_exit_l {
            ctx.exit_long();
        }
    } else if ctx.is_short() > 0.0 {
        let hook_exit_s = last5_dn && cci14_1 < -100.0 && prev_turbo <= -100.0 && cci_turbo > -100.0;
        if cci14 > 0.0 || hook_exit_s {
            ctx.exit_short();
        }
    }
}
