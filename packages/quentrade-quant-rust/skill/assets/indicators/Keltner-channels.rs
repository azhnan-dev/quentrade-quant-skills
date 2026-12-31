// Quentrade Signal Bot Strategy — Keltner Channels Breakout (Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

const LENGTH: i64 = 20;
const MULT: f64 = 2.0;

fn on_bar(ctx: &mut StrategyCtx) {
    let ma = ctx.ema(LENGTH);
    let upper = ctx.keltner_upper(LENGTH, MULT);
    let lower = ctx.keltner_lower(LENGTH, MULT);

    let prev_upper = ctx.get("prev_upper", upper);
    let prev_lower = ctx.get("prev_lower", lower);
    ctx.set("prev_upper", upper);
    ctx.set("prev_lower", lower);

    if ctx.bar_index() < (LENGTH + 1) as f64 {
        return;
    }

    let c = ctx.close();
    let prev_c = ctx.close_at(1);
    let long_sig = prev_c <= prev_upper && c > upper;
    let short_sig = prev_c >= prev_lower && c < lower;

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
    } else if ctx.is_long() > 0.0 && c < ma {
        ctx.exit_long();
    } else if ctx.is_short() > 0.0 && c > ma {
        ctx.exit_short();
    }
}
