// Quentrade Signal Bot Strategy — Stochastic RSI Crossover (Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

const RSI_LEN: i64 = 14;
const STOCH_LEN: i64 = 14;
const SMOOTH_K: i64 = 3;
const SMOOTH_D: i64 = 3;

fn stoch_rsi_raw(shift: i64, rsi_len: i64, stoch_len: i64) -> f64 {
    let cur = ctx.rsi_at(rsi_len, shift);
    let mut hi = cur;
    let mut lo = cur;
    for i in 1..stoch_len {
        let v = ctx.rsi_at(rsi_len, shift + i);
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

fn stoch_k(shift: i64, rsi_len: i64, stoch_len: i64, smooth_k: i64) -> f64 {
    let mut total = 0.0;
    for j in 0..smooth_k {
        total += stoch_rsi_raw(shift + j, rsi_len, stoch_len);
    }
    total / (smooth_k as f64)
}

fn on_bar(ctx: &mut StrategyCtx) {
    if ctx.bar_index() < (RSI_LEN + STOCH_LEN + SMOOTH_K + SMOOTH_D) as f64 {
        return;
    }

    let k_now = stoch_k(0, RSI_LEN, STOCH_LEN, SMOOTH_K);
    let k_1 = stoch_k(1, RSI_LEN, STOCH_LEN, SMOOTH_K);
    let k_2 = stoch_k(2, RSI_LEN, STOCH_LEN, SMOOTH_K);
    let k_3 = stoch_k(3, RSI_LEN, STOCH_LEN, SMOOTH_K);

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
