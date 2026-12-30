// Quentrade Signal Bot Strategy — Advance-Decline Ratio Bars (Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

fn on_bar(ctx: &mut StrategyCtx) {
    if ctx.bar_index() < 24.0 {
        return;
    }

    let mut up_count = 0.0;
    if ctx.close() >= ctx.open() { up_count += 1.0; }
    if ctx.close_at(1) >= ctx.open_at(1) { up_count += 1.0; }
    if ctx.close_at(2) >= ctx.open_at(2) { up_count += 1.0; }
    if ctx.close_at(3) >= ctx.open_at(3) { up_count += 1.0; }
    if ctx.close_at(4) >= ctx.open_at(4) { up_count += 1.0; }
    if ctx.close_at(5) >= ctx.open_at(5) { up_count += 1.0; }
    if ctx.close_at(6) >= ctx.open_at(6) { up_count += 1.0; }
    if ctx.close_at(7) >= ctx.open_at(7) { up_count += 1.0; }
    if ctx.close_at(8) >= ctx.open_at(8) { up_count += 1.0; }

    let down_count = (9.0 - up_count).max(1.0);
    let adr = up_count / down_count;
    let trend = ctx.ema(21);
    let close = ctx.close();

    if adr >= 1.5 && close > trend {
        if ctx.is_short() > 0.0 {
            ctx.exit_short();
        }
        if ctx.is_long() == 0.0 {
            ctx.enter_long();
        }
    } else if adr <= 0.65 && close < trend {
        if ctx.is_long() > 0.0 {
            ctx.exit_long();
        }
        if ctx.is_short() == 0.0 {
            ctx.enter_short();
        }
    } else if ctx.is_long() > 0.0 && adr < 0.85 {
        ctx.exit_long();
    } else if ctx.is_short() > 0.0 && adr > 1.15 {
        ctx.exit_short();
    }
}
