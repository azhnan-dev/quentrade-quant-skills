// Quentrade Signal Bot Strategy — Ease of Movement (EOM) Zero-Line Crossover (Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

const LENGTH: i64 = 14;
const DIVISOR: f64 = 10000.0;

fn eom(ctx: &mut StrategyCtx, shift: i64, length: i64) -> f64 {
    let mut total = 0.0;
    for k in 0..length {
        let idx_k = shift + k;
        let hk = ctx.high_at(idx_k);
        let lk = ctx.low_at(idx_k);
        let vk = ctx.volume_at(idx_k);
        if vk != 0.0 {
            let hl2_now = 0.5 * (hk + lk);
            let hl2_prev = 0.5 * (ctx.high_at(idx_k + 1) + ctx.low_at(idx_k + 1));
            total += DIVISOR * (hl2_now - hl2_prev) * (hk - lk) / vk;
        }
    }
    total / (length as f64)
}

fn on_bar(ctx: &mut StrategyCtx) {
    if ctx.bar_index() < (LENGTH + 1) as f64 {
        return;
    }

    let eom_now = eom(ctx, 0, LENGTH);
    let eom_prev = eom(ctx, 1, LENGTH);

    if eom_prev <= 0.0 && eom_now > 0.0 {
        if ctx.is_short() > 0.0 {
            ctx.exit_short();
        }
        if ctx.is_long() == 0.0 {
            ctx.enter_long();
        }
    } else if eom_prev >= 0.0 && eom_now < 0.0 {
        if ctx.is_long() > 0.0 {
            ctx.exit_long();
        }
        if ctx.is_short() == 0.0 {
            ctx.enter_short();
        }
    }
}
