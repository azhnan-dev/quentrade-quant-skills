// Quentrade Signal Bot Strategy — Pearson Correlation Coefficient (Trend Linearity) (Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

const LENGTH: i64 = 20;
const ENTRY_THRESH: f64 = 0.5;

fn trend_corr(ctx: &mut StrategyCtx, shift: i64, length: i64) -> f64 {
    let ref_x = ctx.close_at(shift);
    let n = length as f64;
    let mean_y = -0.5 * ((length - 1) as f64);
    let mut sum_dx = 0.0;
    for k in 0..length {
        sum_dx += ctx.close_at(shift + k) - ref_x;
    }
    let mean_dx = sum_dx / n;

    let mut cov = 0.0;
    let mut var_x = 0.0;
    let mut var_y = 0.0;
    for k in 0..length {
        let dx = (ctx.close_at(shift + k) - ref_x) - mean_dx;
        let dy = -(k as f64) - mean_y;
        cov += dx * dy;
        var_x += dx * dx;
        var_y += dy * dy;
    }
    let denom = (var_x * var_y).sqrt();
    if denom <= 1e-12 {
        return 0.0;
    }
    cov / denom
}

fn on_bar(ctx: &mut StrategyCtx) {
    if ctx.bar_index() < (LENGTH + 1) as f64 {
        return;
    }

    let r_now = trend_corr(ctx, 0, LENGTH);
    let r_prev = trend_corr(ctx, 1, LENGTH);

    let long_sig = r_prev <= ENTRY_THRESH && r_now > ENTRY_THRESH;
    let short_sig = r_prev >= -ENTRY_THRESH && r_now < -ENTRY_THRESH;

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
    } else if ctx.is_long() > 0.0 && r_now < 0.0 {
        ctx.exit_long();
    } else if ctx.is_short() > 0.0 && r_now > 0.0 {
        ctx.exit_short();
    }
}
