// Quentrade Signal Bot Strategy — Advance-Decline Line (OHLCV Breadth Proxy, Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

fn on_bar(ctx: &mut StrategyCtx) {
    if ctx.bar_index() < 24.0 {
        return;
    }

    let b0 = (ctx.close() - ctx.open()) / (ctx.high() - ctx.low()).max(1e-9);
    let b1 = (ctx.close_at(1) - ctx.open_at(1)) / (ctx.high_at(1) - ctx.low_at(1)).max(1e-9);
    let b2 = (ctx.close_at(2) - ctx.open_at(2)) / (ctx.high_at(2) - ctx.low_at(2)).max(1e-9);
    let b3 = (ctx.close_at(3) - ctx.open_at(3)) / (ctx.high_at(3) - ctx.low_at(3)).max(1e-9);
    let b4 = (ctx.close_at(4) - ctx.open_at(4)) / (ctx.high_at(4) - ctx.low_at(4)).max(1e-9);

    let adl_now = b0 + b1 + b2 + b3;
    let adl_prev = b1 + b2 + b3 + b4;
    let trend = ctx.ema(21);
    let close = ctx.close();

    if adl_now > 1.2 && adl_now > adl_prev && close > trend {
        if ctx.is_short() > 0.0 {
            ctx.exit_short();
        }
        if ctx.is_long() == 0.0 {
            ctx.enter_long();
        }
    } else if adl_now < -1.2 && adl_now < adl_prev && close < trend {
        if ctx.is_long() > 0.0 {
            ctx.exit_long();
        }
        if ctx.is_short() == 0.0 {
            ctx.enter_short();
        }
    } else if ctx.is_long() > 0.0 && adl_now < 0.0 {
        ctx.exit_long();
    } else if ctx.is_short() > 0.0 && adl_now > 0.0 {
        ctx.exit_short();
    }
}
