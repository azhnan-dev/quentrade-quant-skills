// Quentrade Signal Bot Strategy — Simple Moving Average (SMA) Crossover (Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

const LENGTH: i64 = 20;

fn on_bar(ctx: &mut StrategyCtx) {
    if ctx.bar_index() < (LENGTH + 1) as f64 {
        return;
    }

    let sma_now = ctx.sma(LENGTH);
    let sma_prev = ctx.sma_at(LENGTH, 1);
    let c = ctx.close();
    let prev_c = ctx.close_at(1);

    if prev_c <= sma_prev && c > sma_now {
        if ctx.is_short() > 0.0 {
            ctx.exit_short();
        }
        if ctx.is_long() == 0.0 {
            ctx.enter_long();
        }
    } else if prev_c >= sma_prev && c < sma_now {
        if ctx.is_long() > 0.0 {
            ctx.exit_long();
        }
        if ctx.is_short() == 0.0 {
            ctx.enter_short();
        }
    }
}
