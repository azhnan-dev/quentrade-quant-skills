// Quentrade Signal Bot Strategy — Bollinger Bands Mean-Reversion (Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

const LENGTH: i64 = 20;
const MULT: f64 = 2.0;

fn on_bar(ctx: &mut StrategyCtx) {
    let basis = ctx.bb_mid(LENGTH);
    let upper = ctx.bb_upper(LENGTH, MULT);
    let lower = ctx.bb_lower(LENGTH, MULT);

    let has_prev = ctx.get("has_prev", 0.0) > 0.0;
    let prev_upper = ctx.get("prev_upper", upper);
    let prev_lower = ctx.get("prev_lower", lower);
    ctx.set("prev_upper", upper);
    ctx.set("prev_lower", lower);
    ctx.set("has_prev", 1.0);

    if ctx.bar_index() < (LENGTH + 1) as f64 || !has_prev {
        return;
    }

    let c = ctx.close();
    let prev_c = ctx.close_at(1);
    let long_sig = prev_c <= prev_lower && c > lower;
    let short_sig = prev_c >= prev_upper && c < upper;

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
    } else if ctx.is_long() > 0.0 && c >= basis {
        ctx.exit_long();
    } else if ctx.is_short() > 0.0 && c <= basis {
        ctx.exit_short();
    }
}
