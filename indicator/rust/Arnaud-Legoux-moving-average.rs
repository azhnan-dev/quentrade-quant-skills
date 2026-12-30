// Quentrade Signal Bot Strategy — Arnaud Legoux Moving Average (ALMA, Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

// Normalized Gaussian ALMA(length=9, offset=0.85, sigma=6.0) weights
fn on_bar(ctx: &mut StrategyCtx) {
    if ctx.bar_index() < 24.0 {
        return;
    }

    let alma_now = 0.000010 * ctx.close_at(8)
        + 0.000172 * ctx.close_at(7)
        + 0.001814 * ctx.close_at(6)
        + 0.012267 * ctx.close_at(5)
        + 0.053173 * ctx.close_at(4)
        + 0.147788 * ctx.close_at(3)
        + 0.263369 * ctx.close_at(2)
        + 0.300933 * ctx.close_at(1)
        + 0.220474 * ctx.close();

    let alma_prev = 0.000010 * ctx.close_at(9)
        + 0.000172 * ctx.close_at(8)
        + 0.001814 * ctx.close_at(7)
        + 0.012267 * ctx.close_at(6)
        + 0.053173 * ctx.close_at(5)
        + 0.147788 * ctx.close_at(4)
        + 0.263369 * ctx.close_at(3)
        + 0.300933 * ctx.close_at(2)
        + 0.220474 * ctx.close_at(1);

    let slow_now = ctx.ema(21);
    let slow_prev = ctx.prev_ema(21);

    if alma_prev <= slow_prev && alma_now > slow_now && ctx.rsi(14) < 72.0 {
        if ctx.is_short() > 0.0 {
            ctx.exit_short();
        }
        if ctx.is_long() == 0.0 {
            ctx.enter_long();
        }
    } else if alma_prev >= slow_prev && alma_now < slow_now && ctx.rsi(14) > 28.0 {
        if ctx.is_long() > 0.0 {
            ctx.exit_long();
        }
        if ctx.is_short() == 0.0 {
            ctx.enter_short();
        }
    }
}
