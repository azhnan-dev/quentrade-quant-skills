// Quentrade Signal Bot Strategy — Auto Fib Extension Breakout & Target (Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

const DEPTH: i64 = 10;
const HALF_DEPTH: i64 = 5;
const UPPER_THRESHOLD: f64 = 0.236;
const LOWER_THRESHOLD: f64 = 1.0;
const ENTRY_RATIO: f64 = 0.382;
const TP_RATIO: f64 = 1.618;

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
    let mut p0 = ctx.get("p0", 0.0);
    let mut p1 = ctx.get("p1", 0.0);
    let mut p2 = ctx.get("p2", 0.0);
    let mut active_dir = ctx.get("active_dir", 0.0);
    let mut fib_base = ctx.get("fib_base", 0.0);
    let mut fib_diff = ctx.get("fib_diff", 0.0);

    let cand_h = ctx.high_at(HALF_DEPTH);
    let cand_l = ctx.low_at(HALF_DEPTH);
    let mut has_h = is_pivot_high(ctx, HALF_DEPTH, DEPTH);
    let mut has_l = is_pivot_low(ctx, HALF_DEPTH, DEPTH);

    if is_high_last > 0.5 && has_h {
        if cand_h > p0 {
            p0 = cand_h;
        }
        has_h = false;
    } else if is_high_last < -0.5 && has_l {
        if cand_l < p0 {
            p0 = cand_l;
        }
        has_l = false;
    }

    if has_h {
        p2 = p1;
        p1 = p0;
        p0 = cand_h;
        is_high_last = 1.0;
        piv_count = (piv_count + 1.0).min(3.0);
    }

    if has_l {
        p2 = p1;
        p1 = p0;
        p0 = cand_l;
        is_high_last = -1.0;
        piv_count = (piv_count + 1.0).min(3.0);
    }

    if piv_count >= 3.0 {
        let ab = (p2 - p1).abs();
        if ab > 0.0 {
            if is_high_last < 0.0 {
                let retrace = p1 - p0;
                if retrace >= UPPER_THRESHOLD * ab && retrace <= LOWER_THRESHOLD * ab {
                    active_dir = 1.0;
                    fib_base = p0;
                    fib_diff = ab;
                }
            } else if is_high_last > 0.0 {
                let retrace = p0 - p1;
                if retrace >= UPPER_THRESHOLD * ab && retrace <= LOWER_THRESHOLD * ab {
                    active_dir = -1.0;
                    fib_base = p0;
                    fib_diff = -ab;
                }
            }
        }
    }

    ctx.set("piv_count", piv_count);
    ctx.set("is_high_last", is_high_last);
    ctx.set("p0", p0);
    ctx.set("p1", p1);
    ctx.set("p2", p2);
    ctx.set("active_dir", active_dir);
    ctx.set("fib_base", fib_base);
    ctx.set("fib_diff", fib_diff);

    if active_dir == 0.0 || ctx.bar_index() < (DEPTH + 1) as f64 {
        return;
    }

    let c = ctx.close();
    let prev_c = ctx.close_at(1);
    let lvl_0 = fib_base;
    let lvl_entry = fib_base + fib_diff * ENTRY_RATIO;
    let lvl_tp = fib_base + fib_diff * TP_RATIO;

    let long_sig = active_dir > 0.0 && prev_c <= lvl_entry && c > lvl_entry;
    let short_sig = active_dir < 0.0 && prev_c >= lvl_entry && c < lvl_entry;

    if long_sig {
        if ctx.is_short() > 0.0 {
            ctx.exit_short();
        }
        if ctx.is_long() == 0.0 {
            ctx.set("trade_sl", lvl_0);
            ctx.set("trade_tp", lvl_tp);
            ctx.set("has_trade", 1.0);
            ctx.enter_long();
        }
    } else if short_sig {
        if ctx.is_long() > 0.0 {
            ctx.exit_long();
        }
        if ctx.is_short() == 0.0 {
            ctx.set("trade_sl", lvl_0);
            ctx.set("trade_tp", lvl_tp);
            ctx.set("has_trade", 1.0);
            ctx.enter_short();
        }
    } else if ctx.get("has_trade", 0.0) > 0.0 {
        let trade_sl = ctx.get("trade_sl", 0.0);
        let trade_tp = ctx.get("trade_tp", 0.0);
        if ctx.is_long() > 0.0 && (c >= trade_tp || c < trade_sl) {
            ctx.exit_long();
            ctx.set("has_trade", 0.0);
        } else if ctx.is_short() > 0.0 && (c <= trade_tp || c > trade_sl) {
            ctx.exit_short();
            ctx.set("has_trade", 0.0);
        }
    }
}
