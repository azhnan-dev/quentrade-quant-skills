// Quentrade Signal Bot Strategy — 24-Hour Volume Surge (Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

const VOL_MULT: f64 = 1.5;

fn on_bar(ctx: &mut StrategyCtx) {
    if ctx.bar_index() < 24.0 {
        return;
    }

    let avg_vol = (ctx.volume_at(1)
        + ctx.volume_at(2)
        + ctx.volume_at(3)
        + ctx.volume_at(4)
        + ctx.volume_at(5)
        + ctx.volume_at(6)
        + ctx.volume_at(7)
        + ctx.volume_at(8)
        + ctx.volume_at(9)
        + ctx.volume_at(10)
        + ctx.volume_at(11)
        + ctx.volume_at(12))
        / 12.0;

    let close = ctx.close();
    let open_px = ctx.open();
    let trend = ctx.ema(21);
    let rsi = ctx.rsi(14);
    let surge = avg_vol > 0.0 && ctx.volume() > avg_vol * VOL_MULT;

    if surge && close > open_px && close > trend && rsi < 72.0 {
        if ctx.is_short() > 0.0 {
            ctx.exit_short();
        }
        if ctx.is_long() == 0.0 {
            ctx.enter_long();
        }
    } else if surge && close < open_px && close < trend && rsi > 28.0 {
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
