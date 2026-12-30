// Quentrade Signal Bot Strategy — Moving Average Envelope Mean-Reversion (Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

const LENGTH: i64 = 20;
const PERCENT: f64 = 10.0;

fn on_bar(ctx: &mut StrategyCtx) {
    if ctx.bar_index() < LENGTH as f64 {
        return;
    }

    let k = PERCENT / 100.0;
    let basis = ctx.sma(LENGTH);
    let prev_basis = ctx.sma_at(LENGTH, 1);
    let upper = basis * (1.0 + k);
    let lower = basis * (1.0 - k);
    let prev_upper = prev_basis * (1.0 + k);
    let prev_lower = prev_basis * (1.0 - k);

    let c = ctx.close();
    let prev_c = ctx.close_at(1);
    let long_sig = prev_c <= prev_lower && c > lower;
    let short_sig = prev_c >= prev_upper && c < upper;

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
    } else if ctx.is_long() > 0.0 && c >= basis {
        ctx.exit_long();
    } else if ctx.is_short() > 0.0 && c <= basis {
        ctx.exit_short();
    }
}
