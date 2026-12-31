// Quentrade Signal Bot Strategy — Rate of Change (ROC) Crossover (Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

const LENGTH: i64 = 9;

fn on_bar(ctx: &mut StrategyCtx) {
    let roc_now = ctx.roc(LENGTH);
    let roc_prev = ctx.get("prev_roc", roc_now);
    ctx.set("prev_roc", roc_now);

    if ctx.bar_index() < (LENGTH + 1) as f64 {
        return;
    }

    if roc_prev <= 0.0 && roc_now > 0.0 {
        if ctx.is_short() > 0.0 {
            ctx.exit_short();
        }
        if ctx.is_long() == 0.0 {
            ctx.enter_long();
        }
    } else if roc_prev >= 0.0 && roc_now < 0.0 {
        if ctx.is_long() > 0.0 {
            ctx.exit_long();
        }
        if ctx.is_short() == 0.0 {
            ctx.enter_short();
        }
    }
}
