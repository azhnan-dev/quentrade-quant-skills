// Quentrade Signal Bot Strategy — Intraday Activity Profile Breakout (Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

const WINDOW: i64 = 24;
const ACTIVITY_MULT: f64 = 1.45;

fn on_bar(ctx: &mut StrategyCtx) {
    if ctx.bar_index() < (WINDOW + 2) as f64 {
        return;
    }

    let mut vol_sum = 0.0;
    let mut range_sum = 0.0;
    for i in 1..=WINDOW {
        vol_sum += ctx.volume_at(i);
        range_sum += ctx.high_at(i) - ctx.low_at(i);
    }

    let avg_vol = (vol_sum / (WINDOW as f64)).max(1e-9);
    let avg_range = (range_sum / (WINDOW as f64)).max(1e-9);
    let vol_ratio = ctx.volume() / avg_vol;
    let range_ratio = (ctx.high() - ctx.low()) / avg_range;
    let activity_score = 0.5 * (vol_ratio + range_ratio);

    let close = ctx.close();
    let open_px = ctx.open();
    let trend = ctx.ema(21);

    if activity_score > ACTIVITY_MULT && close > open_px && close > trend {
        if ctx.is_short() > 0.0 {
            ctx.exit_short();
        }
        if ctx.is_long() == 0.0 {
            ctx.enter_long();
        }
    } else if activity_score > ACTIVITY_MULT && close < open_px && close < trend {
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
