// Quentrade Signal Bot Strategy — Volatility Cones Contraction Breakout (Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

fn on_bar(ctx: &mut StrategyCtx) {
    if ctx.bar_index() < 62.0 {
        return;
    }

    let vol_short = ctx.atr(10) / ctx.close().max(1e-9);
    let vol_long = (ctx.atr(60) / ctx.close().max(1e-9)).max(1e-9);
    let cone_ratio = vol_short / vol_long;

    let close = ctx.close();
    let upper = ctx.bb_upper(20, 1.8);
    let lower = ctx.bb_lower(20, 1.8);
    let mid = ctx.bb_mid(20);

    if cone_ratio < 0.85 && close > upper {
        if ctx.is_short() > 0.0 {
            ctx.exit_short();
        }
        if ctx.is_long() == 0.0 {
            ctx.enter_long();
        }
    } else if cone_ratio < 0.85 && close < lower {
        if ctx.is_long() > 0.0 {
            ctx.exit_long();
        }
        if ctx.is_short() == 0.0 {
            ctx.enter_short();
        }
    } else if ctx.is_long() > 0.0 && close < mid {
        ctx.exit_long();
    } else if ctx.is_short() > 0.0 && close > mid {
        ctx.exit_short();
    }
}
