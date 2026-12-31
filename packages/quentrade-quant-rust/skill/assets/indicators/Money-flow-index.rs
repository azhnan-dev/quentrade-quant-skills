// Quentrade Signal Bot Strategy — Money Flow Index (MFI Reversal) (Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

const LENGTH: i64 = 14;
const OVERBOUGHT: f64 = 80.0;
const OVERSOLD: f64 = 20.0;

fn on_bar(ctx: &mut StrategyCtx) {
    let mf_now = ctx.mfi(LENGTH);
    let mf_prev = ctx.get("prev_mfi", mf_now);
    ctx.set("prev_mfi", mf_now);

    if ctx.bar_index() < (LENGTH + 1) as f64 {
        return;
    }

    let long_sig = mf_prev <= OVERSOLD && mf_now > OVERSOLD;
    let short_sig = mf_prev >= OVERBOUGHT && mf_now < OVERBOUGHT;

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
    } else if ctx.is_long() > 0.0 && mf_now >= OVERBOUGHT {
        ctx.exit_long();
    } else if ctx.is_short() > 0.0 && mf_now <= OVERSOLD {
        ctx.exit_short();
    }
}
