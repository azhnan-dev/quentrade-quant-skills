// Quentrade Signal Bot Strategy — VWAP Crossover & Fair Value Anchor (Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

const SIG_LEN: i64 = 20;

fn on_bar(ctx: &mut StrategyCtx) {
    let vwap_val = ctx.vwap(0);
    let prev_vwap = ctx.get("prev_vwap", vwap_val);
    ctx.set("prev_vwap", vwap_val);

    if ctx.bar_index() < (SIG_LEN + 1) as f64 {
        return;
    }

    let ema_sig = ctx.ema(SIG_LEN);
    let c = ctx.close();
    let prev_c = ctx.close_at(1);
    let long_sig = prev_c <= prev_vwap && c > vwap_val && c > ema_sig;
    let short_sig = prev_c >= prev_vwap && c < vwap_val && c < ema_sig;

    if long_sig {
        if ctx.is_short() > 0.0 {
            ctx.exit_short();
        }
        if ctx.is_long() == 0.0 {
            ctx.enter_long();
        }
    } else if short_sig {
        if ctx.is_long() > 0.0 {
            ctx.exit_long();
        }
        if ctx.is_short() == 0.0 {
            ctx.enter_short();
        }
    } else if ctx.is_long() > 0.0 && c < vwap_val {
        ctx.exit_long();
    } else if ctx.is_short() > 0.0 && c > vwap_val {
        ctx.exit_short();
    }
}
