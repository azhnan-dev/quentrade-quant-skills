// Quentrade Signal Bot Strategy — Intraday Activity Profile Breakout (Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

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
        + ctx.volume_at(8))
        / 8.0;

    let vol_ratio = ctx.volume() / avg_vol.max(1e-9);
    let range_ratio = (ctx.high() - ctx.low()) / ctx.atr(14).max(1e-9);
    let activity = 0.5 * (vol_ratio + range_ratio);

    let close = ctx.close();
    let open_px = ctx.open();
    let trend = ctx.ema(21);

    if activity > 1.45 && close > open_px && close > trend {
        if ctx.is_short() > 0.0 {
            ctx.exit_short();
        }
        if ctx.is_long() == 0.0 {
            ctx.enter_long();
        }
    } else if activity > 1.45 && close < open_px && close < trend {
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
