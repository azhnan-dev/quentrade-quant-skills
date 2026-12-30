// Quentrade Signal Bot Strategy — Auto Pitchfork Median Channel (Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

const DEPTH: i64 = 10;
const HALF_DEPTH: i64 = 5;
const PRONG_INNER: f64 = 0.5;
const PRONG_OUTER: f64 = 1.0;

fn is_pivot_high(ctx: &mut StrategyCtx, half_len: i64, full_len: i64) -> bool {
    let cand = ctx.high_at(half_len);
    let mut found = true;
    for i in 0..=full_len {
        if ctx.high_at(i) > cand {
            found = false;
            break;
        }
    }
    found
}

fn is_pivot_low(ctx: &mut StrategyCtx, half_len: i64, full_len: i64) -> bool {
    let cand = ctx.low_at(half_len);
    let mut found = true;
    for i in 0..=full_len {
        if ctx.low_at(i) < cand {
            found = false;
            break;
        }
    }
    found
}

fn on_bar(ctx: &mut StrategyCtx) {
    if ctx.bar_index() < DEPTH as f64 {
        return;
    }

    let mut piv_count = ctx.get("piv_count", 0.0);
    let mut is_high_last = ctx.get("is_high_last", 0.0);
    let mut p0_i = ctx.get("p0_i", 0.0);
    let mut p0_y = ctx.get("p0_y", 0.0);
    let mut p1_i = ctx.get("p1_i", 0.0);
    let mut p1_y = ctx.get("p1_y", 0.0);
    let mut p2_i = ctx.get("p2_i", 0.0);
    let mut p2_y = ctx.get("p2_y", 0.0);
    let mut pitch_ready = ctx.get("pitch_ready", 0.0);
    let mut mid_i = ctx.get("mid_i", 0.0);
    let mut mid_y = ctx.get("mid_y", 0.0);
    let mut slope = ctx.get("slope", 0.0);
    let mut half_width = ctx.get("half_width", 0.0);

    let bar_idx = ctx.bar_index();
    let piv_idx = bar_idx - HALF_DEPTH as f64;
    let cand_h = ctx.high_at(HALF_DEPTH);
    let cand_l = ctx.low_at(HALF_DEPTH);
    let mut has_h = is_pivot_high(ctx, HALF_DEPTH, DEPTH);
    let mut has_l = is_pivot_low(ctx, HALF_DEPTH, DEPTH);

    if is_high_last > 0.5 && has_h {
        if cand_h > p0_y {
            p0_i = piv_idx;
            p0_y = cand_h;
        }
        has_h = false;
    } else if is_high_last < -0.5 && has_l {
        if cand_l < p0_y {
            p0_i = piv_idx;
            p0_y = cand_l;
        }
        has_l = false;
    }

    if has_h {
        p2_i = p1_i;
        p2_y = p1_y;
        p1_i = p0_i;
        p1_y = p0_y;
        p0_i = piv_idx;
        p0_y = cand_h;
        is_high_last = 1.0;
        piv_count = (piv_count + 1.0).min(3.0);
    }

    if has_l {
        p2_i = p1_i;
        p2_y = p1_y;
        p1_i = p0_i;
        p1_y = p0_y;
        p0_i = piv_idx;
        p0_y = cand_l;
        is_high_last = -1.0;
        piv_count = (piv_count + 1.0).min(3.0);
    }

    if piv_count >= 3.0 {
        let cand_mid_i = 0.5 * (p1_i + p0_i);
        let cand_mid_y = 0.5 * (p1_y + p0_y);
        let den = cand_mid_i - p2_i;
        if den.abs() > 0.0 {
            let cand_slope = (cand_mid_y - p2_y) / den;
            let cand_hw = ((p1_y + cand_slope * (cand_mid_i - p1_i)) - cand_mid_y).abs();
            if cand_hw > 0.0 {
                mid_i = cand_mid_i;
                mid_y = cand_mid_y;
                slope = cand_slope;
                half_width = cand_hw;
                pitch_ready = 1.0;
            }
        }
    }

    ctx.set("piv_count", piv_count);
    ctx.set("is_high_last", is_high_last);
    ctx.set("p0_i", p0_i);
    ctx.set("p0_y", p0_y);
    ctx.set("p1_i", p1_i);
    ctx.set("p1_y", p1_y);
    ctx.set("p2_i", p2_i);
    ctx.set("p2_y", p2_y);
    ctx.set("pitch_ready", pitch_ready);
    ctx.set("mid_i", mid_i);
    ctx.set("mid_y", mid_y);
    ctx.set("slope", slope);
    ctx.set("half_width", half_width);

    if pitch_ready == 0.0 || ctx.bar_index() < (DEPTH + 1) as f64 {
        return;
    }

    let cur_median = mid_y + slope * (bar_idx - mid_i);
    let prev_median = mid_y + slope * (bar_idx - 1.0 - mid_i);
    let cur_upper = cur_median + half_width * PRONG_OUTER;
    let cur_lower = cur_median - half_width * PRONG_OUTER;
    let stop_long = cur_median - half_width * PRONG_INNER;
    let stop_short = cur_median + half_width * PRONG_INNER;

    let c = ctx.close();
    let prev_c = ctx.close_at(1);

    let long_sig = slope > 0.0 && prev_c <= prev_median && c > cur_median && c < cur_upper;
    let short_sig = slope < 0.0 && prev_c >= prev_median && c < cur_median && c > cur_lower;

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
    } else if ctx.is_long() > 0.0 && (c >= cur_upper || c < stop_long) {
        ctx.exit_long();
    } else if ctx.is_short() > 0.0 && (c <= cur_lower || c > stop_short) {
        ctx.exit_short();
    }
}
