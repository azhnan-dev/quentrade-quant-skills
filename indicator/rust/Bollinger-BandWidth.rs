// Quentrade Signal Bot Strategy — Bollinger BandWidth Squeeze Breakout (Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

const LENGTH: i64 = 20;
const MULT: f64 = 2.0;
const LOOKBACK: i64 = 125;

fn on_bar(ctx: &mut StrategyCtx) {
    if ctx.bar_index() < (LENGTH + LOOKBACK) as f64 {
        return;
    }

    let ref_c = ctx.close();
    let mut sum_dx = 0.0;
    let mut sum_dx2 = 0.0;
    for j in 0..LENGTH {
        let dx = ctx.close_at(j) - ref_c;
        sum_dx += dx;
        sum_dx2 += dx * dx;
    }

    let inv_n = 1.0 / (LENGTH as f64);
    let mean_dx = sum_dx * inv_n;
    let basis = ref_c + mean_dx;
    let var_0 = (sum_dx2 * inv_n - mean_dx * mean_dx).max(0.0);
    let dev_0 = MULT * var_0.sqrt();
    let upper = basis + dev_0;
    let lower = basis - dev_0;
    let mut bbw_now = 0.0;
    if basis != 0.0 {
        bbw_now = (upper - lower) / basis * 100.0;
    }

    let mut bbw_prev = 0.0;
    let mut hi_prev = 0.0;
    let mut lo_prev = 0.0;

    for k in 1..=LOOKBACK {
        let drop_dx = ctx.close_at(k - 1) - ref_c;
        let add_dx = ctx.close_at(k + LENGTH - 1) - ref_c;
        sum_dx = sum_dx - drop_dx + add_dx;
        sum_dx2 = sum_dx2 - drop_dx * drop_dx + add_dx * add_dx;

        let m_dx = sum_dx * inv_n;
        let b_k = ref_c + m_dx;
        let v_k = (sum_dx2 * inv_n - m_dx * m_dx).max(0.0);
        let mut bbw_k = 0.0;
        if b_k != 0.0 {
            bbw_k = 2.0 * MULT * v_k.sqrt() / b_k * 100.0;
        }

        if k == 1 {
            bbw_prev = bbw_k;
            hi_prev = bbw_k;
            lo_prev = bbw_k;
        } else {
            if bbw_k > hi_prev {
                hi_prev = bbw_k;
            }
            if bbw_k < lo_prev {
                lo_prev = bbw_k;
            }
        }
    }

    let was_squeeze = bbw_prev <= lo_prev + 0.35 * (hi_prev - lo_prev);
    let expanding = bbw_now > bbw_prev;

    let long_sig = was_squeeze && expanding && ref_c > upper;
    let short_sig = was_squeeze && expanding && ref_c < lower;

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
    } else if ctx.is_long() > 0.0 && ref_c < basis {
        ctx.exit_long();
    } else if ctx.is_short() > 0.0 && ref_c > basis {
        ctx.exit_short();
    }
}
