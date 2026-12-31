// Quentrade Signal Bot Strategy — Advance-Decline Ratio (Bars, Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

const LENGTH: i64 = 9;
const EMA_TREND: i64 = 21;

fn adr_bars(shift: i64, length: i64) -> f64 {
    let mut up = 0.0;
    let mut down = 0.0;
    for i in 0..length {
        let idx = i + shift;
        if ctx.close_at(idx) >= ctx.open_at(idx) {
            up += 1.0;
        } else {
            down += 1.0;
        }
    }
    if down == 0.0 {
        return up;
    }
    up / down
}

fn on_bar(ctx: &mut StrategyCtx) {
    if ctx.bar_index() < (LENGTH + 2) as f64 {
        return;
    }

    let adr_now = adr_bars(0, LENGTH);
    let adr_prev = adr_bars(1, LENGTH);
    let close = ctx.close();
    let trend = ctx.ema(EMA_TREND);

    if adr_prev <= 1.0 && adr_now > 1.0 && close > trend {
        if ctx.is_short() > 0.0 {
            ctx.exit_short();
        }
        if ctx.is_long() == 0.0 {
            ctx.enter_long();
        }
    } else if adr_prev >= 1.0 && adr_now < 1.0 && close < trend {
        if ctx.is_long() > 0.0 {
            ctx.exit_long();
        }
        if ctx.is_short() == 0.0 {
            ctx.enter_short();
        }
    } else if ctx.is_long() > 0.0 && adr_now < 0.85 {
        ctx.exit_long();
    } else if ctx.is_short() > 0.0 && adr_now > 1.15 {
        ctx.exit_short();
    }
}
