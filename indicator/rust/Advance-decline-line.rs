// Quentrade Signal Bot Strategy — Advance-Decline Line (OHLCV Breadth Proxy, Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

const WINDOW: i64 = 20;
const EMA_LEN: i64 = 21;

fn signed_sqrt_step(diff: f64) -> f64 {
    if diff > 0.0 {
        return diff.sqrt();
    }
    -(-diff).sqrt()
}

fn on_bar(ctx: &mut StrategyCtx) {
    if ctx.bar_index() < (WINDOW + 2) as f64 {
        return;
    }

    let mut adl_now = 0.0;
    let mut adl_prev = 0.0;
    for i in 0..WINDOW {
        let range_now = (ctx.high_at(i) - ctx.low_at(i)).max(1e-9);
        let spread_now = (ctx.close_at(i) - ctx.open_at(i)) / range_now;
        adl_now += signed_sqrt_step(spread_now);

        let range_prev = (ctx.high_at(i + 1) - ctx.low_at(i + 1)).max(1e-9);
        let spread_prev = (ctx.close_at(i + 1) - ctx.open_at(i + 1)) / range_prev;
        adl_prev += signed_sqrt_step(spread_prev);
    }

    let trend = ctx.ema(EMA_LEN);
    let close = ctx.close();

    if adl_now > 1.5 && adl_now > adl_prev && close > trend {
        if ctx.is_short() > 0.0 {
            ctx.exit_short();
        }
        if ctx.is_long() == 0.0 {
            ctx.enter_long();
        }
    } else if adl_now < -1.5 && adl_now < adl_prev && close < trend {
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
