// Quentrade Signal Bot Strategy — BBTrend Zero-Line Crossover (Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

const SHORT_LEN: i64 = 20;
const LONG_LEN: i64 = 50;
const STDDEV_MULT: f64 = 2.0;

fn bb_mid(shift: i64, length: i64) -> f64 {
    let mut total = 0.0;
    for k in 0..length {
        total += ctx.close_at(shift + k);
    }
    total / (length as f64)
}

fn bb_dev(shift: i64, length: i64, mid: f64, mult: f64) -> f64 {
    let mut var_acc = 0.0;
    for k in 0..length {
        let d = ctx.close_at(shift + k) - mid;
        var_acc += d * d;
    }
    (var_acc / (length as f64)).sqrt() * mult
}

fn bb_trend(shift: i64, short_len: i64, long_len: i64, mult: f64) -> f64 {
    let s_mid = bb_mid(shift, short_len);
    if s_mid == 0.0 {
        return 0.0;
    }
    let s_dev = bb_dev(shift, short_len, s_mid, mult);
    let s_up = s_mid + s_dev;
    let s_lo = s_mid - s_dev;

    let l_mid = bb_mid(shift, long_len);
    let l_dev = bb_dev(shift, long_len, l_mid, mult);
    let l_up = l_mid + l_dev;
    let l_lo = l_mid - l_dev;

    ((s_lo - l_lo).abs() - (s_up - l_up).abs()) / s_mid * 100.0
}

fn on_bar(ctx: &mut StrategyCtx) {
    let mut max_len = LONG_LEN;
    if SHORT_LEN > LONG_LEN {
        max_len = SHORT_LEN;
    }
    if ctx.bar_index() < max_len as f64 {
        return;
    }

    let bbt_now = bb_trend(0, SHORT_LEN, LONG_LEN, STDDEV_MULT);
    let bbt_prev = bb_trend(1, SHORT_LEN, LONG_LEN, STDDEV_MULT);

    if bbt_prev <= 0.0 && bbt_now > 0.0 {
        if ctx.is_short() > 0.0 {
            ctx.exit_short();
        }
        if ctx.is_long() == 0.0 {
            ctx.enter_long();
        }
    } else if bbt_prev >= 0.0 && bbt_now < 0.0 {
        if ctx.is_long() > 0.0 {
            ctx.exit_long();
        }
        if ctx.is_short() == 0.0 {
            ctx.enter_short();
        }
    }
}
