// Quentrade Signal Bot Strategy — Rolling Period High/Low Channel Breakout (Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

const LENGTH: i64 = 52;
const EXIT_LEN: i64 = 20;

fn on_bar(ctx: &mut StrategyCtx) {
    if ctx.bar_index() < (LENGTH + 2) as f64 {
        return;
    }

    let rolling_high = ctx.highest_at(LENGTH, 1);
    let rolling_low = ctx.lowest_at(LENGTH, 1);
    let mid_exit = 0.5 * (rolling_high + rolling_low);
    let exit_ema = ctx.ema(EXIT_LEN);
    let close = ctx.close();

    if close > rolling_high {
        if ctx.is_short() > 0.0 {
            ctx.exit_short();
        }
        if ctx.is_long() == 0.0 {
            ctx.enter_long();
        }
    } else if close < rolling_low {
        if ctx.is_long() > 0.0 {
            ctx.exit_long();
        }
        if ctx.is_short() == 0.0 {
            ctx.enter_short();
        }
    } else if ctx.is_long() > 0.0 && close < mid_exit.min(exit_ema) {
        ctx.exit_long();
    } else if ctx.is_short() > 0.0 && close > mid_exit.max(exit_ema) {
        ctx.exit_short();
    }
}
