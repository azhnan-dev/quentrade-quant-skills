// Quentrade Signal Bot Strategy — Chop Zone Angle Trend & Chop Filter (Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

const PERIODS: i64 = 30;
const EMA_LEN: i64 = 34;
const TAN_4_5: f64 = 0.07870170682463464;
const TAN_0_5: f64 = 0.00872686779075879;

fn on_bar(ctx: &mut StrategyCtx) {
    let ema34 = ctx.ema(EMA_LEN);
    let has_prev = ctx.get("has_prev", 0.0) > 0.0;
    let prev_ema = ctx.get("prev_ema", ema34);
    ctx.set("prev_ema", ema34);
    ctx.set("has_prev", 1.0);

    let hi = ctx.highest(PERIODS);
    let lo = ctx.lowest(PERIODS);
    let hl_range = hi - lo;
    let span = if hl_range > 0.0 { 25.0 / hl_range * lo } else { 0.0 };
    let avg = ctx.hlc3();
    let norm_slope = if has_prev && avg != 0.0 {
        (ema34 - prev_ema) / avg * span
    } else {
        0.0
    };

    let has_prev_slope = ctx.get("has_prev_slope", 0.0) > 0.0;
    let prev_slope = ctx.get("prev_slope", norm_slope);
    ctx.set("prev_slope", norm_slope);
    ctx.set("has_prev_slope", 1.0);

    let warmup = if PERIODS > EMA_LEN { PERIODS } else { EMA_LEN } + 1;
    if ctx.bar_index() < warmup as f64 || !has_prev_slope {
        return;
    }

    let long_sig = prev_slope < TAN_4_5 && norm_slope >= TAN_4_5;
    let short_sig = prev_slope > -TAN_4_5 && norm_slope <= -TAN_4_5;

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
    } else if ctx.is_long() > 0.0 && norm_slope < TAN_0_5 {
        ctx.exit_long();
    } else if ctx.is_short() > 0.0 && norm_slope > -TAN_0_5 {
        ctx.exit_short();
    }
}
