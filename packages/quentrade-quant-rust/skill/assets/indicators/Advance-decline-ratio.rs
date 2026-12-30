// Quentrade Signal Bot Strategy — Advance-Decline Ratio (OHLCV Return Proxy, Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

fn on_bar(ctx: &mut StrategyCtx) {
    if ctx.bar_index() < 24.0 {
        return;
    }

    let r0 = ctx.close() - ctx.close_at(1);
    let r1 = ctx.close_at(1) - ctx.close_at(2);
    let r2 = ctx.close_at(2) - ctx.close_at(3);
    let r3 = ctx.close_at(3) - ctx.close_at(4);
    let r4 = ctx.close_at(4) - ctx.close_at(5);
    let r5 = ctx.close_at(5) - ctx.close_at(6);

    let gain = r0.max(0.0) + r1.max(0.0) + r2.max(0.0) + r3.max(0.0) + r4.max(0.0) + r5.max(0.0);
    let loss = (-r0).max(0.0) + (-r1).max(0.0) + (-r2).max(0.0) + (-r3).max(0.0) + (-r4).max(0.0) + (-r5).max(0.0);
    let adr = gain / loss.max(1e-9);

    let trend = ctx.ema(21);
    let close = ctx.close();

    if adr > 1.35 && close > trend && ctx.rsi(14) < 74.0 {
        if ctx.is_short() > 0.0 {
            ctx.exit_short();
        }
        if ctx.is_long() == 0.0 {
            ctx.enter_long();
        }
    } else if adr < 0.74 && close < trend && ctx.rsi(14) > 26.0 {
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
