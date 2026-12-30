// Quentrade Signal Bot Strategy — Trend Volume Profile Rolling VWAP (Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

fn on_bar(ctx: &mut StrategyCtx) {
    if ctx.bar_index() < 25.0 {
        return;
    }

    let h0 = (ctx.high() + ctx.low() + ctx.close()) / 3.0;
    let h1 = (ctx.high_at(1) + ctx.low_at(1) + ctx.close_at(1)) / 3.0;
    let h2 = (ctx.high_at(2) + ctx.low_at(2) + ctx.close_at(2)) / 3.0;
    let h3 = (ctx.high_at(3) + ctx.low_at(3) + ctx.close_at(3)) / 3.0;
    let h4 = (ctx.high_at(4) + ctx.low_at(4) + ctx.close_at(4)) / 3.0;
    let h5 = (ctx.high_at(5) + ctx.low_at(5) + ctx.close_at(5)) / 3.0;
    let h6 = (ctx.high_at(6) + ctx.low_at(6) + ctx.close_at(6)) / 3.0;

    let pv_now = h0 * ctx.volume()
        + h1 * ctx.volume_at(1)
        + h2 * ctx.volume_at(2)
        + h3 * ctx.volume_at(3)
        + h4 * ctx.volume_at(4)
        + h5 * ctx.volume_at(5);
    let v_now = (ctx.volume()
        + ctx.volume_at(1)
        + ctx.volume_at(2)
        + ctx.volume_at(3)
        + ctx.volume_at(4)
        + ctx.volume_at(5))
        .max(1e-9);

    let pv_prev = h1 * ctx.volume_at(1)
        + h2 * ctx.volume_at(2)
        + h3 * ctx.volume_at(3)
        + h4 * ctx.volume_at(4)
        + h5 * ctx.volume_at(5)
        + h6 * ctx.volume_at(6);
    let v_prev = (ctx.volume_at(1)
        + ctx.volume_at(2)
        + ctx.volume_at(3)
        + ctx.volume_at(4)
        + ctx.volume_at(5)
        + ctx.volume_at(6))
        .max(1e-9);

    let vwap_now = pv_now / v_now;
    let vwap_prev = pv_prev / v_prev;
    let sig_now = ctx.ema(21);
    let sig_prev = ctx.prev_ema(21);

    if vwap_prev <= sig_prev && vwap_now > sig_now && ctx.close() > vwap_now {
        if ctx.is_short() > 0.0 {
            ctx.exit_short();
        }
        if ctx.is_long() == 0.0 {
            ctx.enter_long();
        }
    } else if vwap_prev >= sig_prev && vwap_now < sig_now && ctx.close() < vwap_now {
        if ctx.is_long() > 0.0 {
            ctx.exit_long();
        }
        if ctx.is_short() == 0.0 {
            ctx.enter_short();
        }
    }
}
