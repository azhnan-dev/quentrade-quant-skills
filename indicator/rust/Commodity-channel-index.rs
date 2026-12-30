// Quentrade Signal Bot Strategy — Commodity Channel Index (CCI + Smoothing MA Cross) (Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

const LENGTH: i64 = 20;
const MA_LEN: i64 = 14;

fn cci_at(ctx: &mut StrategyCtx, shift: i64, length: i64) -> f64 {
    let mut total = 0.0;
    for k in 0..length {
        let idx_k = shift + k;
        total += (ctx.high_at(idx_k) + ctx.low_at(idx_k) + ctx.close_at(idx_k)) / 3.0;
    }
    let mean = total / (length as f64);
    let mut dev_sum = 0.0;
    for k in 0..length {
        let idx_k = shift + k;
        let tp = (ctx.high_at(idx_k) + ctx.low_at(idx_k) + ctx.close_at(idx_k)) / 3.0;
        dev_sum += (tp - mean).abs();
    }
    let mean_dev = dev_sum / (length as f64);
    if mean_dev <= 1e-12 {
        return 0.0;
    }
    let tp0 = (ctx.high_at(shift) + ctx.low_at(shift) + ctx.close_at(shift)) / 3.0;
    (tp0 - mean) / (0.015 * mean_dev)
}

fn on_bar(ctx: &mut StrategyCtx) {
    if ctx.bar_index() < (LENGTH + MA_LEN) as f64 {
        return;
    }

    let cci_now = cci_at(ctx, 0, LENGTH);
    let mut cci_prev = 0.0;
    let mut ma_sum_now = cci_now;
    for m in 1..MA_LEN {
        let v = cci_at(ctx, m, LENGTH);
        if m == 1 {
            cci_prev = v;
        }
        ma_sum_now += v;
    }
    let cci_tail = cci_at(ctx, MA_LEN, LENGTH);
    let sig_now = ma_sum_now / (MA_LEN as f64);
    let sig_prev = (ma_sum_now - cci_now + cci_tail) / (MA_LEN as f64);

    if cci_prev <= sig_prev && cci_now > sig_now {
        if ctx.is_short() > 0.0 {
            ctx.exit_short();
        }
        if ctx.is_long() == 0.0 {
            ctx.enter_long();
        }
    } else if cci_prev >= sig_prev && cci_now < sig_now {
        if ctx.is_long() > 0.0 {
            ctx.exit_long();
        }
        if ctx.is_short() == 0.0 {
            ctx.enter_short();
        }
    }
}
