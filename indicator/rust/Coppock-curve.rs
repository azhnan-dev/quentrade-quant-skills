// Quentrade Signal Bot Strategy — Coppock Curve Zero-Line Crossover (Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

const WMA_LEN: i64 = 10;
const LONG_ROC_LEN: i64 = 14;
const SHORT_ROC_LEN: i64 = 11;

fn roc_at(shift: i64, length: i64) -> f64 {
    let prev = ctx.close_at(shift + length);
    if prev == 0.0 {
        return 0.0;
    }
    100.0 * (ctx.close_at(shift) - prev) / prev
}

fn coppock(shift: i64, wma_len: i64, long_roc_len: i64, short_roc_len: i64) -> f64 {
    let mut num = 0.0;
    let den = (wma_len * (wma_len + 1) / 2) as f64;
    for k in 0..wma_len {
        let w = (wma_len - k) as f64;
        let roc_sum = roc_at(shift + k, long_roc_len) + roc_at(shift + k, short_roc_len);
        num += w * roc_sum;
    }
    num / den
}

fn on_bar(ctx: &mut StrategyCtx) {
    let mut max_roc = SHORT_ROC_LEN;
    if LONG_ROC_LEN > SHORT_ROC_LEN {
        max_roc = LONG_ROC_LEN;
    }
    if ctx.bar_index() < (max_roc + WMA_LEN) as f64 {
        return;
    }

    let curve_now = coppock(0, WMA_LEN, LONG_ROC_LEN, SHORT_ROC_LEN);
    let curve_prev = coppock(1, WMA_LEN, LONG_ROC_LEN, SHORT_ROC_LEN);

    if curve_prev <= 0.0 && curve_now > 0.0 {
        if ctx.is_short() > 0.0 {
            ctx.exit_short();
        }
        if ctx.is_long() == 0.0 {
            ctx.enter_long();
        }
    } else if curve_prev >= 0.0 && curve_now < 0.0 {
        if ctx.is_long() > 0.0 {
            ctx.exit_long();
        }
        if ctx.is_short() == 0.0 {
            ctx.enter_short();
        }
    }
}
