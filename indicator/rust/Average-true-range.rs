// Quentrade Signal Bot Strategy — Average True Range (ATR) Impulse Breakout (Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

const LENGTH: i64 = 14;
const ATR_MULT: f64 = 1.2;

fn on_bar(ctx: &mut StrategyCtx) {
    if ctx.bar_index() < (LENGTH + 1) as f64 {
        return;
    }

    let prev_atr = ctx.atr_at(LENGTH, 1);
    let ma = ctx.sma(LENGTH);
    let c = ctx.close();
    let prev_c = ctx.close_at(1);

    let long_sig = c > prev_c + ATR_MULT * prev_atr && c > ma;
    let short_sig = c < prev_c - ATR_MULT * prev_atr && c < ma;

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
    } else if ctx.is_long() > 0.0 && c < ma {
        ctx.exit_long();
    } else if ctx.is_short() > 0.0 && c > ma {
        ctx.exit_short();
    }
}
