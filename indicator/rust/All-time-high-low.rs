// Quentrade Signal Bot Strategy — High-Low Channel Breakout (Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

fn on_bar(ctx: &mut StrategyCtx) {
    if ctx.bar_index() < 60.0 {
        return;
    }

    let channel_high = ctx.highest(55);
    let channel_low = ctx.lowest(55);
    let mid_exit = ctx.ema(20);
    let close = ctx.close();

    if close >= channel_high && ctx.close_at(1) < channel_high {
        if ctx.is_short() > 0.0 {
            ctx.exit_short();
        }
        if ctx.is_long() == 0.0 {
            ctx.enter_long();
        }
    } else if close <= channel_low && ctx.close_at(1) > channel_low {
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
