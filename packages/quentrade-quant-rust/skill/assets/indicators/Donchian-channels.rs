// Quentrade Signal Bot Strategy — Donchian Channels Breakout (Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

const LENGTH: i64 = 20;

fn on_bar(ctx: &mut StrategyCtx) {
    if ctx.bar_index() < (LENGTH + 1) as f64 {
        return;
    }

    let up_1 = ctx.highest_at(LENGTH, 1);
    let up_2 = ctx.highest_at(LENGTH, 2);
    let lo_1 = ctx.lowest_at(LENGTH, 1);
    let lo_2 = ctx.lowest_at(LENGTH, 2);
    let basis = 0.5 * (ctx.highest(LENGTH) + ctx.lowest(LENGTH));

    let c = ctx.close();
    let prev_c = ctx.close_at(1);
    let long_sig = prev_c <= up_2 && c > up_1;
    let short_sig = prev_c >= lo_2 && c < lo_1;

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
    } else if ctx.is_long() > 0.0 && c < basis {
        ctx.exit_long();
    } else if ctx.is_short() > 0.0 && c > basis {
        ctx.exit_short();
    }
}
