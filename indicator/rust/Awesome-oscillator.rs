// Quentrade Signal Bot Strategy — Awesome Oscillator Zero-Line Crossover (Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

const FAST_LEN: i64 = 5;
const SLOW_LEN: i64 = 34;

fn hl2_sma(ctx: &mut StrategyCtx, shift: i64, length: i64) -> f64 {
    let mut total = 0.0;
    for k in 0..length {
        total += 0.5 * (ctx.high_at(shift + k) + ctx.low_at(shift + k));
    }
    total / (length as f64)
}

fn ao(ctx: &mut StrategyCtx, shift: i64) -> f64 {
    hl2_sma(ctx, shift, FAST_LEN) - hl2_sma(ctx, shift, SLOW_LEN)
}

fn on_bar(ctx: &mut StrategyCtx) {
    if ctx.bar_index() < SLOW_LEN as f64 {
        return;
    }

    let ao_now = ao(ctx, 0);
    let ao_prev = ao(ctx, 1);

    if ao_prev <= 0.0 && ao_now > 0.0 {
        if ctx.is_short() > 0.0 {
            ctx.exit_short();
        }
        if ctx.is_long() == 0.0 {
            ctx.enter_long();
        }
    } else if ao_prev >= 0.0 && ao_now < 0.0 {
        if ctx.is_long() > 0.0 {
            ctx.exit_long();
        }
        if ctx.is_short() == 0.0 {
            ctx.enter_short();
        }
    }
}
