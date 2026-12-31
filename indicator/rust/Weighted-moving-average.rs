// Quentrade Signal Bot Strategy — Weighted Moving Average (WMA) Crossover (Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

const LENGTH: i64 = 20;

fn on_bar(ctx: &mut StrategyCtx) {
    let wma_now = ctx.wma(LENGTH);
    let wma_prev = ctx.get("prev_wma", wma_now);
    ctx.set("prev_wma", wma_now);

    if ctx.bar_index() < (LENGTH + 1) as f64 {
        return;
    }

    let c = ctx.close();
    let prev_c = ctx.close_at(1);

    if prev_c <= wma_prev && c > wma_now {
        if ctx.is_short() > 0.0 {
            ctx.exit_short();
        }
        if ctx.is_long() == 0.0 {
            ctx.enter_long();
        }
    } else if prev_c >= wma_prev && c < wma_now {
        if ctx.is_long() > 0.0 {
            ctx.exit_long();
        }
        if ctx.is_short() == 0.0 {
            ctx.enter_short();
        }
    }
}
