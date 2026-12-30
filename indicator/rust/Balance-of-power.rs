// Quentrade Signal Bot Strategy — Balance of Power (Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

const SMA_LEN: i64 = 14;

fn bop_sma(ctx: &mut StrategyCtx, shift: i64, length: i64) -> f64 {
    let mut total = 0.0;
    for k in 0..length {
        let h = ctx.high_at(shift + k);
        let l = ctx.low_at(shift + k);
        let rng = h - l;
        if rng != 0.0 {
            total += (ctx.close_at(shift + k) - ctx.open_at(shift + k)) / rng;
        }
    }
    total / (length as f64)
}

fn on_bar(ctx: &mut StrategyCtx) {
    if ctx.bar_index() < SMA_LEN as f64 {
        return;
    }

    let bop_now = bop_sma(ctx, 0, SMA_LEN);
    let bop_prev = bop_sma(ctx, 1, SMA_LEN);

    if bop_prev <= 0.0 && bop_now > 0.0 {
        if ctx.is_short() > 0.0 {
            ctx.exit_short();
        }
        if ctx.is_long() == 0.0 {
            ctx.enter_long();
        }
    } else if bop_prev >= 0.0 && bop_now < 0.0 {
        if ctx.is_long() > 0.0 {
            ctx.exit_long();
        }
        if ctx.is_short() == 0.0 {
            ctx.enter_short();
        }
    }
}
