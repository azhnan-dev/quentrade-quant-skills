// Quentrade Signal Bot Strategy — Volatility Cones Contraction Breakout (Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

const SHORT_WIN: i64 = 10;
const LONG_WIN: i64 = 60;

fn realized_vol(length: i64) -> f64 {
    let len_f = length as f64;
    let mut mean_ret = 0.0;
    for i in 0..length {
        let p1 = ctx.close_at(i).max(1e-9);
        let p0 = ctx.close_at(i + 1).max(1e-9);
        mean_ret += (p1 / p0).ln();
    }
    mean_ret /= len_f;

    let mut var_sum = 0.0;
    for i in 0..length {
        let p1 = ctx.close_at(i).max(1e-9);
        let p0 = ctx.close_at(i + 1).max(1e-9);
        let r = (p1 / p0).ln() - mean_ret;
        var_sum += r * r;
    }
    (var_sum / len_f).max(0.0).sqrt()
}

fn on_bar(ctx: &mut StrategyCtx) {
    if ctx.bar_index() < (LONG_WIN + 3) as f64 {
        return;
    }

    let vol_short = realized_vol(SHORT_WIN);
    let vol_long = realized_vol(LONG_WIN).max(1e-9);
    let cone_ratio = vol_short / vol_long;

    let close = ctx.close();
    let upper = ctx.bb_upper(20, 1.8);
    let lower = ctx.bb_lower(20, 1.8);
    let mid = ctx.bb_mid(20);

    if cone_ratio < 0.85 && close > upper {
        if ctx.is_short() > 0.0 {
            ctx.exit_short();
        }
        if ctx.is_long() == 0.0 {
            ctx.enter_long();
        }
    } else if cone_ratio < 0.85 && close < lower {
        if ctx.is_long() > 0.0 {
            ctx.exit_long();
        }
        if ctx.is_short() == 0.0 {
            ctx.enter_short();
        }
    } else if ctx.is_long() > 0.0 && close < mid {
        ctx.exit_long();
    } else if ctx.is_short() > 0.0 && close > mid {
        ctx.exit_short();
    }
}
