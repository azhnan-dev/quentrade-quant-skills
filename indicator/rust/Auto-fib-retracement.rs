// Quentrade Signal Bot Strategy — Auto Fib Retracement Bounce & Target (Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

const DEVIATION: f64 = 3.0;
const DEPTH: i64 = 10;
const HALF_DEPTH: i64 = 5;
const ENTRY_RATIO: f64 = 0.5;
const SL_RATIO: f64 = 0.786;
const TP_RATIO: f64 = 0.0;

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

    let atr10 = ctx.atr(10);
    let c = ctx.close();
    if atr10 <= 0.0 || c <= 0.0 {
        return;
    }

    let mut zz_dir = ctx.get("zz_dir", 0.0);
    let mut p_start = ctx.get("p_start", 0.0);
    let mut p_end = ctx.get("p_end", 0.0);
    let mut has_leg = ctx.get("has_leg", 0.0);

    let cand_h = ctx.high_at(HALF_DEPTH);
    let cand_l = ctx.low_at(HALF_DEPTH);
    let has_h = is_pivot_high(ctx, HALF_DEPTH, DEPTH);
    let has_l = is_pivot_low(ctx, HALF_DEPTH, DEPTH);
    let dev_req = (atr10 / c) * DEVIATION;

    if zz_dir == 0.0 {
        if has_h {
            p_end = cand_h;
            zz_dir = 1.0;
        } else if has_l {
            p_end = cand_l;
            zz_dir = -1.0;
        }
    } else if zz_dir > 0.0 {
        if has_h && cand_h > p_end {
            p_end = cand_h;
        }
        if has_l && cand_l < p_end && p_end > 0.0 && (p_end - cand_l) / p_end >= dev_req {
            p_start = p_end;
            p_end = cand_l;
            zz_dir = -1.0;
            has_leg = 1.0;
        }
    } else {
        if has_l && cand_l < p_end {
            p_end = cand_l;
        }
        if has_h && cand_h > p_end && p_end > 0.0 && (cand_h - p_end) / p_end >= dev_req {
            p_start = p_end;
            p_end = cand_h;
            zz_dir = 1.0;
            has_leg = 1.0;
        }
    }

    ctx.set("zz_dir", zz_dir);
    ctx.set("p_start", p_start);
    ctx.set("p_end", p_end);
    ctx.set("has_leg", has_leg);

    if has_leg == 0.0 || ctx.bar_index() < (DEPTH + 1) as f64 {
        return;
    }

    let fib_start = p_end;
    let fib_height = if p_end > p_start { -1.0 } else { 1.0 } * (p_start - p_end).abs();
    if fib_height.abs() <= 0.0 {
        return;
    }

    let lvl_entry = fib_start + fib_height * ENTRY_RATIO;
    let lvl_sl = fib_start + fib_height * SL_RATIO;
    let lvl_tp = fib_start + fib_height * TP_RATIO;
    let prev_c = ctx.close_at(1);

    let long_sig = zz_dir > 0.0 && prev_c <= lvl_entry && c > lvl_entry;
    let short_sig = zz_dir < 0.0 && prev_c >= lvl_entry && c < lvl_entry;

    if long_sig {
        if ctx.is_short() > 0.0 {
            ctx.exit_short();
        }
        if ctx.is_long() == 0.0 {
            ctx.set("trade_sl", lvl_sl);
            ctx.set("trade_tp", lvl_tp);
            ctx.set("has_trade", 1.0);
            ctx.enter_long();
        }
    } else if short_sig {
        if ctx.is_long() > 0.0 {
            ctx.exit_long();
        }
        if ctx.is_short() == 0.0 {
            ctx.set("trade_sl", lvl_sl);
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
