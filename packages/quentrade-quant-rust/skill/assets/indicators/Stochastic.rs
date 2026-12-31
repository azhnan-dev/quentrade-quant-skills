// Quentrade Signal Bot Strategy — Stochastic (%K / %D Oversold-Overbought Cross) (Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

const PERIOD_K: i64 = 14;
const SMOOTH_K: i64 = 1;
const PERIOD_D: i64 = 3;

fn raw_k(ctx: &mut StrategyCtx, shift: i64) -> f64 {
    let mut hi = ctx.high_at(shift);
    let mut lo = ctx.low_at(shift);
    for k in 1..PERIOD_K {
        let hk = ctx.high_at(shift + k);
        let lk = ctx.low_at(shift + k);
        if hk > hi {
            hi = hk;
        }
        if lk < lo {
            lo = lk;
        }
    }
    let span = hi - lo;
    if span <= 0.0 {
        return 50.0;
    }
    100.0 * (ctx.close_at(shift) - lo) / span
}

fn stoch_k(ctx: &mut StrategyCtx, shift: i64) -> f64 {
    let mut total = 0.0;
    for k in 0..SMOOTH_K {
        total += raw_k(ctx, shift + k);
    }
    total / (SMOOTH_K as f64)
}

fn stoch_d(ctx: &mut StrategyCtx, shift: i64, k_now: f64) -> f64 {
    let mut d_sum = k_now;
    for m in 1..PERIOD_D {
        d_sum += stoch_k(ctx, shift + m);
    }
    d_sum / (PERIOD_D as f64)
}

fn on_bar(ctx: &mut StrategyCtx) {
    if ctx.bar_index() < (PERIOD_K + SMOOTH_K + PERIOD_D) as f64 {
        return;
    }

    let k_now = stoch_k(ctx, 0);
    let d_now = stoch_d(ctx, 0, k_now);
    let k_prev = stoch_k(ctx, 1);
    let d_prev = stoch_d(ctx, 1, k_prev);

    let cross_up = k_prev <= d_prev && k_now > d_now;
    let cross_dn = k_prev >= d_prev && k_now < d_now;
    let long_sig = cross_up && k_prev < 20.0;
    let short_sig = cross_dn && k_prev > 80.0;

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
    } else if ctx.is_long() > 0.0 && cross_dn && k_prev > 50.0 {
        ctx.exit_long();
    } else if ctx.is_short() > 0.0 && cross_up && k_prev < 50.0 {
        ctx.exit_short();
    }
}
