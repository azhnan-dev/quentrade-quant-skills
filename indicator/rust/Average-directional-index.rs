// Quentrade Signal Bot Strategy — Average Directional Index (Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

const ADX_LEN: i64 = 14;
const DI_LEN: i64 = 14;
const ADX_THRESH: f64 = 20.0;

fn on_bar(ctx: &mut StrategyCtx) {
    let plus_di = ctx.plus_di(DI_LEN);
    let minus_di = ctx.minus_di(DI_LEN);
    let adx_val = ctx.adx(ADX_LEN);

    let has_prev = ctx.get("has_prev", 0.0) > 0.0;
    let prev_plus = ctx.get("prev_plus", plus_di);
    let prev_minus = ctx.get("prev_minus", minus_di);
    ctx.set("prev_plus", plus_di);
    ctx.set("prev_minus", minus_di);
    ctx.set("has_prev", 1.0);

    if ctx.bar_index() < (DI_LEN + ADX_LEN) as f64 || !has_prev {
        return;
    }

    let long_sig = prev_plus <= prev_minus && plus_di > minus_di && adx_val >= ADX_THRESH;
    let short_sig = prev_minus <= prev_plus && minus_di > plus_di && adx_val >= ADX_THRESH;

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
    } else if ctx.is_long() > 0.0 && (plus_di < minus_di || adx_val < ADX_THRESH * 0.75) {
        ctx.exit_long();
    } else if ctx.is_short() > 0.0 && (minus_di < plus_di || adx_val < ADX_THRESH * 0.75) {
        ctx.exit_short();
    }
}
