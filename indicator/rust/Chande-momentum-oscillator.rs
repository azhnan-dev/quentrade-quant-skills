// Quentrade Signal Bot Strategy — Chande Momentum Oscillator (CMO) Zero-Line Cross (Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

const LENGTH: i64 = 9;

fn cmo(ctx: &mut StrategyCtx, shift: i64, length: i64) -> f64 {
    let mut sm1 = 0.0;
    let mut sm2 = 0.0;
    for k in 0..length {
        let diff = ctx.close_at(shift + k) - ctx.close_at(shift + k + 1);
        if diff >= 0.0 {
            sm1 += diff;
        } else {
            sm2 += -diff;
        }
    }
    let denom = sm1 + sm2;
    if denom == 0.0 {
        return 0.0;
    }
    100.0 * (sm1 - sm2) / denom
}

fn on_bar(ctx: &mut StrategyCtx) {
    if ctx.bar_index() < (LENGTH + 1) as f64 {
        return;
    }

    let cmo_now = cmo(ctx, 0, LENGTH);
    let cmo_prev = cmo(ctx, 1, LENGTH);

    if cmo_prev <= 0.0 && cmo_now > 0.0 {
        if ctx.is_short() > 0.0 {
            ctx.exit_short();
        }
        if ctx.is_long() == 0.0 {
            ctx.enter_long();
        }
    } else if cmo_prev >= 0.0 && cmo_now < 0.0 {
        if ctx.is_long() > 0.0 {
            ctx.exit_long();
        }
        if ctx.is_short() == 0.0 {
            ctx.enter_short();
        }
    }
}
