// Quentrade Signal Bot Strategy — Stochastic RSI Crossover (Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

const RSI_LEN: i64 = 14;
const STOCH_LEN: i64 = 14;
const SMOOTH_K: i64 = 3;
const SMOOTH_D: i64 = 3;

fn stoch_rsi_raw(ctx: &mut StrategyCtx, shift: i64) -> f64 {
    let cur = ctx.rsi_at(RSI_LEN, shift);
    let mut hi = cur;
    let mut lo = cur;
    for i in 1..STOCH_LEN {
        let v = ctx.rsi_at(RSI_LEN, shift + i);
        if v > hi {
            hi = v;
        }
        if v < lo {
            lo = v;
        }
    }
    let span = hi - lo;
    if span <= 0.0 {
        return 50.0;
    }
    100.0 * (cur - lo) / span
}

fn stoch_k(ctx: &mut StrategyCtx, shift: i64) -> f64 {
    let mut total = 0.0;
    for j in 0..SMOOTH_K {
        total += stoch_rsi_raw(ctx, shift + j);
    }
    total / (SMOOTH_K as f64)
}

fn on_bar(ctx: &mut StrategyCtx) {
    if ctx.bar_index() < (RSI_LEN + STOCH_LEN + SMOOTH_K + SMOOTH_D) as f64 {
        return;
    }

    let k_now = stoch_k(ctx, 0);
    let k_1 = stoch_k(ctx, 1);
    let k_2 = stoch_k(ctx, 2);
    let k_3 = stoch_k(ctx, 3);

    let d_now = (k_now + k_1 + k_2) / (SMOOTH_D as f64);
    let d_prev = (k_1 + k_2 + k_3) / (SMOOTH_D as f64);

    let cross_up = k_1 <= d_prev && k_now > d_now;
    let cross_dn = k_1 >= d_prev && k_now < d_now;

    if cross_up && k_1 < 20.0 {
        if ctx.is_short() > 0.0 {
            ctx.exit_short();
        }
        if ctx.is_long() == 0.0 {
            ctx.enter_long();
        }
    } else if cross_dn && k_1 > 80.0 {
        if ctx.is_long() > 0.0 {
            ctx.exit_long();
        }
        if ctx.is_short() == 0.0 {
            ctx.enter_short();
        }
    } else if ctx.is_long() > 0.0 && cross_dn && k_1 > 50.0 {
        ctx.exit_long();
    } else if ctx.is_short() > 0.0 && cross_up && k_1 < 50.0 {
        ctx.exit_short();
    }
}
