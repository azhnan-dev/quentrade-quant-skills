// Quentrade Signal Bot Strategy — Bollinger Bars + Basis/Band Momentum (Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

const BB_LEN: i64 = 20;
const BB_MULT: f64 = 2.0;

fn bb_mid(ctx: &mut StrategyCtx, shift: i64, length: i64) -> f64 {
    let mut total = 0.0;
    for k in 0..length {
        total += ctx.close_at(shift + k);
    }
    total / (length as f64)
}

fn bb_dev(ctx: &mut StrategyCtx, shift: i64, length: i64, mid: f64, mult: f64) -> f64 {
    let mut var_acc = 0.0;
    for k in 0..length {
        let d = ctx.close_at(shift + k) - mid;
        var_acc += d * d;
    }
    (var_acc / (length as f64)).sqrt() * mult
}

fn on_bar(ctx: &mut StrategyCtx) {
    if ctx.bar_index() < BB_LEN as f64 {
        return;
    }

    let basis = bb_mid(ctx, 0, BB_LEN);
    let dev = bb_dev(ctx, 0, BB_LEN, basis, BB_MULT);
    let upper = basis + dev;
    let lower = basis - dev;

    let prev_basis = bb_mid(ctx, 1, BB_LEN);
    let prev_dev = bb_dev(ctx, 1, BB_LEN, prev_basis, BB_MULT);
    let prev_upper = prev_basis + prev_dev;
    let prev_lower = prev_basis - prev_dev;

    let c = ctx.close();
    let o = ctx.open();
    let prev_c = ctx.close_at(1);
    let is_bull = c > o;
    let is_bear = c < o;

    let long_sig = is_bull && prev_c <= prev_basis && c > basis;
    let short_sig = is_bear && prev_c >= prev_basis && c < basis;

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
    } else if ctx.is_long() > 0.0 && (c < basis || (is_bear && prev_c >= prev_upper && c < upper)) {
        ctx.exit_long();
    } else if ctx.is_short() > 0.0 && (c > basis || (is_bull && prev_c <= prev_lower && c > lower)) {
        ctx.exit_short();
    }
}
