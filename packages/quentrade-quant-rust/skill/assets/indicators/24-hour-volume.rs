// Quentrade Signal Bot Strategy — 24-Hour Volume Surge (Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

const LENGTH: i64 = 24;
const VOL_MULT: f64 = 1.5;
const EMA_TREND: i64 = 21;

fn on_bar(ctx: &mut StrategyCtx) {
    if ctx.bar_index() < LENGTH as f64 {
        return;
    }

    let mut vol_sum = 0.0;
    for i in 0..LENGTH {
        vol_sum += ctx.volume_at(i);
    }
    let avg_vol = vol_sum / (LENGTH as f64);
    let cur_vol = ctx.volume();

    let close = ctx.close();
    let open_px = ctx.open();
    let trend = ctx.ema(EMA_TREND);
    let surge = avg_vol > 0.0 && cur_vol > avg_vol * VOL_MULT;

    if surge && close > open_px && close > trend && ctx.rsi(14) < 72.0 {
        if ctx.is_short() > 0.0 {
            ctx.exit_short();
        }
        if ctx.is_long() == 0.0 {
            ctx.enter_long();
        }
    } else if surge && close < open_px && close < trend && ctx.rsi(14) > 28.0 {
        if ctx.is_long() > 0.0 {
            ctx.exit_long();
        }
        if ctx.is_short() == 0.0 {
            ctx.enter_short();
        }
    } else if ctx.is_long() > 0.0 && close < trend {
        ctx.exit_long();
    } else if ctx.is_short() > 0.0 && close > trend {
        ctx.exit_short();
    }
}
