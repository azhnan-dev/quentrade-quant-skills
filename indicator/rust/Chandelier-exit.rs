// Quentrade Signal Bot Strategy — Chandelier Exit Breakout & Trailing Stop (Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

const LENGTH: i64 = 22;
const ATR_LEN: i64 = 22;
const ATR_MULT: f64 = 3.0;

fn on_bar(ctx: &mut StrategyCtx) {
    let atr_val = ctx.atr(ATR_LEN);
    let long_ce = ctx.highest(LENGTH) - ATR_MULT * atr_val;
    let short_ce = ctx.lowest(LENGTH) + ATR_MULT * atr_val;

    let has_prev = ctx.get("has_prev", 0.0) > 0.0;
    let prev_long_ce = ctx.get("prev_long_ce", long_ce);
    let prev_short_ce = ctx.get("prev_short_ce", short_ce);
    ctx.set("prev_long_ce", long_ce);
    ctx.set("prev_short_ce", short_ce);
    ctx.set("has_prev", 1.0);

    let mut warmup = ATR_LEN;
    if LENGTH > ATR_LEN {
        warmup = LENGTH;
    }
    if ctx.bar_index() < warmup as f64 || !has_prev {
        return;
    }

    let c = ctx.close();
    let prev_c = ctx.close_at(1);
    let long_sig = prev_c <= prev_short_ce && c > short_ce;
    let short_sig = prev_c >= prev_long_ce && c < long_ce;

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
    }
}
