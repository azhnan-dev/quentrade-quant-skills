// Quentrade Signal Bot Strategy — Cyclical Seasonality Persistence (Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

fn on_bar(ctx: &mut StrategyCtx) {
    if ctx.bar_index() < 98.0 {
        return;
    }

    let r1 = (ctx.close() - ctx.close_at(24)) / ctx.close_at(24).max(1e-9);
    let r2 = (ctx.close_at(24) - ctx.close_at(48)) / ctx.close_at(48).max(1e-9);
    let r3 = (ctx.close_at(48) - ctx.close_at(72)) / ctx.close_at(72).max(1e-9);
    let r4 = (ctx.close_at(72) - ctx.close_at(96)) / ctx.close_at(96).max(1e-9);

    let mut pos_cycles = 0.0;
    if r1 > 0.0 { pos_cycles += 1.0; }
    if r2 > 0.0 { pos_cycles += 1.0; }
    if r3 > 0.0 { pos_cycles += 1.0; }
    if r4 > 0.0 { pos_cycles += 1.0; }

    let drift = r1 + r2 + r3 + r4;
    let trend = ctx.ema(34);
    let close = ctx.close();

    if pos_cycles >= 3.0 && drift > 0.02 && close > trend {
        if ctx.is_short() > 0.0 {
            ctx.exit_short();
        }
        if ctx.is_long() == 0.0 {
            ctx.enter_long();
        }
    } else if pos_cycles <= 1.0 && drift < -0.02 && close < trend {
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
