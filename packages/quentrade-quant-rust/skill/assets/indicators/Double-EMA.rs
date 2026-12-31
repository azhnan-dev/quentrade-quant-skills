// Quentrade Signal Bot Strategy — Double EMA (DEMA) Crossover (Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

const LENGTH: i64 = 9;

fn on_bar(ctx: &mut StrategyCtx) {
    let dema_now = ctx.dema(LENGTH);
    let dema_prev = ctx.get("prev_dema", dema_now);
    ctx.set("prev_dema", dema_now);

    if ctx.bar_index() < (LENGTH * 2) as f64 {
        return;
    }

    let c = ctx.close();
    let prev_c = ctx.close_at(1);

    if prev_c <= dema_prev && c > dema_now {
        if ctx.is_short() > 0.0 {
            ctx.exit_short();
        }
        if ctx.is_long() == 0.0 {
            ctx.enter_long();
        }
    } else if prev_c >= dema_prev && c < dema_now {
        if ctx.is_long() > 0.0 {
            ctx.exit_long();
        }
        if ctx.is_short() == 0.0 {
            ctx.enter_short();
        }
    }
}
