// Quentrade Signal Bot Strategy — Choppiness Index (CHOP Regime Breakout) (Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

const LENGTH: i64 = 14;

fn chop(ctx: &mut StrategyCtx, shift: i64, length: i64) -> f64 {
    let mut tr_sum = 0.0;
    let mut hi = ctx.high_at(shift);
    let mut lo = ctx.low_at(shift);
    for k in 0..length {
        let idx_k = shift + k;
        let hk = ctx.high_at(idx_k);
        let lk = ctx.low_at(idx_k);
        let pc = ctx.close_at(idx_k + 1);
        let tr_k = (hk - lk).max((hk - pc).abs()).max((lk - pc).abs());
        tr_sum += tr_k;
        if hk > hi {
            hi = hk;
        }
        if lk < lo {
            lo = lk;
        }
    }
    let span = hi - lo;
    if span <= 0.0 || tr_sum <= 0.0 || length <= 1 {
        return 50.0;
    }
    100.0 * (tr_sum / span).ln() / (length as f64).ln()
}

fn on_bar(ctx: &mut StrategyCtx) {
    if ctx.bar_index() < (LENGTH + 2) as f64 {
        return;
    }

    let ci = chop(ctx, 0, LENGTH);
    let prev_ci = chop(ctx, 1, LENGTH);
    let ma = ctx.sma(LENGTH);
    let prev_ma = ctx.sma_at(LENGTH, 1);
    let c = ctx.close();
    let prev_c = ctx.close_at(1);

    let bull_now = ci < 50.0 && c > ma;
    let prev_bull = prev_ci < 50.0 && prev_c > prev_ma;
    let bear_now = ci < 50.0 && c < ma;
    let prev_bear = prev_ci < 50.0 && prev_c < prev_ma;

    let long_sig = bull_now && !prev_bull;
    let short_sig = bear_now && !prev_bear;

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
    } else if ctx.is_long() > 0.0 && (ci > 61.8 || c < ma) {
        ctx.exit_long();
    } else if ctx.is_short() > 0.0 && (ci > 61.8 || c > ma) {
        ctx.exit_short();
    }
}
