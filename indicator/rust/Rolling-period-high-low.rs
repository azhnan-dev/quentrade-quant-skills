// Quentrade Signal Bot Strategy — Rolling Period High/Low Breakout (Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

fn on_bar(ctx: &mut StrategyCtx) {
    if ctx.bar_index() < 54.0 {
        return;
    }

    let rh = ctx.highest(52);
    let rl = ctx.lowest(52);
    let mid = 0.5 * (rh + rl);
    let exit_ema = ctx.ema(20);
    let close = ctx.close();

    if close >= rh && ctx.close_at(1) < rh {
        if ctx.is_short() > 0.0 {
            ctx.exit_short();
        }
        if ctx.is_long() == 0.0 {
            ctx.enter_long();
        }
    } else if close <= rl && ctx.close_at(1) > rl {
        if ctx.is_long() > 0.0 {
            ctx.exit_long();
        }
        if ctx.is_short() == 0.0 {
            ctx.enter_short();
        }
    } else if ctx.is_long() > 0.0 && close < mid.min(exit_ema) {
        ctx.exit_long();
    } else if ctx.is_short() > 0.0 && close > mid.max(exit_ema) {
        ctx.exit_short();
    }
}
