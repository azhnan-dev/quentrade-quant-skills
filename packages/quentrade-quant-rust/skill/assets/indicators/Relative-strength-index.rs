// Quentrade Signal Bot Strategy — Relative Strength Index (RSI Reversal) (Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

const RSI_LEN: i64 = 14;
const OVERBOUGHT: f64 = 70.0;
const OVERSOLD: f64 = 30.0;

fn on_bar(ctx: &mut StrategyCtx) {
    if ctx.bar_index() < (RSI_LEN + 1) as f64 {
        return;
    }

    let rsi_now = ctx.rsi(RSI_LEN);
    let rsi_prev = ctx.prev_rsi(RSI_LEN);

    let long_sig = rsi_prev <= OVERSOLD && rsi_now > OVERSOLD;
    let short_sig = rsi_prev >= OVERBOUGHT && rsi_now < OVERBOUGHT;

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
    } else if ctx.is_long() > 0.0 && rsi_now >= OVERBOUGHT {
        ctx.exit_long();
    } else if ctx.is_short() > 0.0 && rsi_now <= OVERSOLD {
        ctx.exit_short();
    }
}
