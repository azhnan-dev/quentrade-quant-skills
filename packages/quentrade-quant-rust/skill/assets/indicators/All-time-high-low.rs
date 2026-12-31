// Quentrade Signal Bot Strategy — High-Low Channel Breakout (All-Time Lookback, Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

const BREAKOUT_LEN: i64 = 120;
const EXIT_LEN: i64 = 20;

fn on_bar(ctx: &mut StrategyCtx) {
    if ctx.bar_index() < (BREAKOUT_LEN + 1) as f64 {
        return;
    }

    let prev_high = ctx.highest_at(BREAKOUT_LEN, 1);
    let prev_low = ctx.lowest_at(BREAKOUT_LEN, 1);
    let mid_exit = ctx.ema(EXIT_LEN);
    let close = ctx.close();

    if close > prev_high {
        if ctx.is_short() > 0.0 {
            ctx.exit_short();
        }
        if ctx.is_long() == 0.0 {
            ctx.enter_long();
        }
    } else if close < prev_low {
        if ctx.is_long() > 0.0 {
            ctx.exit_long();
        }
        if ctx.is_short() == 0.0 {
            ctx.enter_short();
        }
    } else if ctx.is_long() > 0.0 && close < mid_exit {
        ctx.exit_long();
    } else if ctx.is_short() > 0.0 && close > mid_exit {
        ctx.exit_short();
    }
}
