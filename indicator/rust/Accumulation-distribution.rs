// Quentrade Signal Bot Strategy — Accumulation/Distribution Flow (Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

fn on_bar(ctx: &mut StrategyCtx) {
    if ctx.bar_index() < 36.0 {
        return;
    }

    let ad0 = ((2.0 * ctx.close() - ctx.low() - ctx.high())
        / (ctx.high() - ctx.low()).max(1e-9))
        * ctx.volume();
    let ad1 = ((2.0 * ctx.close_at(1) - ctx.low_at(1) - ctx.high_at(1))
        / (ctx.high_at(1) - ctx.low_at(1)).max(1e-9))
        * ctx.volume_at(1);
    let ad2 = ((2.0 * ctx.close_at(2) - ctx.low_at(2) - ctx.high_at(2))
        / (ctx.high_at(2) - ctx.low_at(2)).max(1e-9))
        * ctx.volume_at(2);
    let ad3 = ((2.0 * ctx.close_at(3) - ctx.low_at(3) - ctx.high_at(3))
        / (ctx.high_at(3) - ctx.low_at(3)).max(1e-9))
        * ctx.volume_at(3);
    let ad4 = ((2.0 * ctx.close_at(4) - ctx.low_at(4) - ctx.high_at(4))
        / (ctx.high_at(4) - ctx.low_at(4)).max(1e-9))
        * ctx.volume_at(4);

    let flow_now = ad0 + ad1 + ad2 + ad3;
    let flow_prev = ad1 + ad2 + ad3 + ad4;
    let trend = ctx.ema(34);
    let close = ctx.close();

    if flow_now > 0.0 && flow_now > flow_prev && close > trend {
        if ctx.is_short() > 0.0 {
            ctx.exit_short();
        }
        if ctx.is_long() == 0.0 {
            ctx.enter_long();
        }
    } else if flow_now < 0.0 && flow_now < flow_prev && close < trend {
        if ctx.is_long() > 0.0 {
            ctx.exit_long();
        }
        if ctx.is_short() == 0.0 {
            ctx.enter_short();
        }
    } else if ctx.is_long() > 0.0 && flow_now < 0.0 {
        ctx.exit_long();
    } else if ctx.is_short() > 0.0 && flow_now > 0.0 {
        ctx.exit_short();
    }
}
