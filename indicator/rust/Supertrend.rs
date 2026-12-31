// Quentrade Signal Bot Strategy — Supertrend Trend Flip (Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

const ATR_LEN: i64 = 10;
const FACTOR: f64 = 3.0;

fn on_bar(ctx: &mut StrategyCtx) {
    let dir_now = ctx.supertrend_dir(ATR_LEN, FACTOR);
    let prev_dir = ctx.get("prev_dir", dir_now);
    ctx.set("prev_dir", dir_now);

    if ctx.bar_index() < (ATR_LEN + 1) as f64 {
        return;
    }

    if prev_dir < 0.0 && dir_now > 0.0 {
        if ctx.is_short() > 0.0 {
            ctx.exit_short();
        }
        if ctx.is_long() == 0.0 {
            ctx.enter_long();
        }
    } else if prev_dir > 0.0 && dir_now < 0.0 {
        if ctx.is_long() > 0.0 {
            ctx.exit_long();
        }
        if ctx.is_short() == 0.0 {
            ctx.enter_short();
        }
    }
}
