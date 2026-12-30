// Quentrade Signal Bot Strategy — Bollinger Bands %b (Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

fn on_bar(ctx: &mut StrategyCtx) {
    if ctx.bar_index() < 22.0 {
        return;
    }

    let upper = ctx.bb_upper(20, 2.0);
    let lower = ctx.bb_lower(20, 2.0);
    let mid = ctx.bb_mid(20);
    let close = ctx.close();
    let width = (upper - lower).max(1e-9);
    let bbr = (close - lower) / width;
    let rsi = ctx.rsi(14);

    if bbr < 0.05 && rsi < 36.0 && ctx.is_flat() > 0.0 {
        ctx.enter_long();
    } else if bbr > 0.95 && rsi > 64.0 && ctx.is_flat() > 0.0 {
        ctx.enter_short();
    } else if ctx.is_long() > 0.0 && (close >= mid || bbr >= 0.85) {
        ctx.exit_long();
    } else if ctx.is_short() > 0.0 && (close <= mid || bbr <= 0.15) {
        ctx.exit_short();
    }
}
