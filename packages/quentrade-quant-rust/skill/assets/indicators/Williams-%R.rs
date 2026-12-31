// Quentrade Signal Bot Strategy — Williams %R Reversal (Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

const LENGTH: i64 = 14;

fn on_bar(ctx: &mut StrategyCtx) {
    let wr_now = ctx.willr(LENGTH);
    let wr_prev = ctx.get("prev_wr", wr_now);
    ctx.set("prev_wr", wr_now);

    if ctx.bar_index() < (LENGTH + 1) as f64 {
        return;
    }

    let long_sig = wr_prev <= -80.0 && wr_now > -80.0;
    let short_sig = wr_prev >= -20.0 && wr_now < -20.0;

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
    } else if ctx.is_long() > 0.0 && wr_now >= -20.0 {
        ctx.exit_long();
    } else if ctx.is_short() > 0.0 && wr_now <= -80.0 {
        ctx.exit_short();
    }
}
