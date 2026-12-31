// Quentrade Signal Bot Strategy — Advance-Decline Ratio (OHLCV Return Breadth Proxy, Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

const LENGTH: i64 = 14;
const BULL_THRESHOLD: f64 = 1.35;
const BEAR_THRESHOLD: f64 = 0.74;

fn on_bar(ctx: &mut StrategyCtx) {
    if ctx.bar_index() < (LENGTH + 2) as f64 {
        return;
    }

    let mut gain_sum = 0.0;
    let mut loss_sum = 0.0;
    for i in 0..LENGTH {
        let ret = ctx.close_at(i) - ctx.close_at(i + 1);
        if ret >= 0.0 {
            gain_sum += ret;
        } else {
            loss_sum += -ret;
        }
    }

    let adr = gain_sum / loss_sum.max(1e-9);
    let close = ctx.close();
    let trend = ctx.ema(21);

    if adr > BULL_THRESHOLD && close > trend && ctx.rsi(14) < 74.0 {
        if ctx.is_short() > 0.0 {
            ctx.exit_short();
        }
        if ctx.is_long() == 0.0 {
            ctx.enter_long();
        }
    } else if adr < BEAR_THRESHOLD && close < trend && ctx.rsi(14) > 26.0 {
        if ctx.is_long() > 0.0 {
            ctx.exit_long();
        }
        if ctx.is_short() == 0.0 {
            ctx.enter_short();
        }
    } else if ctx.is_long() > 0.0 && adr < 0.95 {
        ctx.exit_long();
    } else if ctx.is_short() > 0.0 && adr > 1.05 {
        ctx.exit_short();
    }
}
