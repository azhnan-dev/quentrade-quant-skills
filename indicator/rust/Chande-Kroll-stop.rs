// Quentrade Signal Bot Strategy — Chande Kroll Stop Breakout & Trailing Stop (Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

const P_LEN: i64 = 10;
const X_COEFF: f64 = 1.0;
const Q_LEN: i64 = 9;

fn calc_stop_short(p_len: i64, x_coeff: f64, q_len: i64) -> f64 {
    let mut best = ctx.highest_at(p_len, 0) - x_coeff * ctx.atr_at(p_len, 0);
    for k in 1..q_len {
        let fhs = ctx.highest_at(p_len, k) - x_coeff * ctx.atr_at(p_len, k);
        if fhs > best {
            best = fhs;
        }
    }
    best
}

fn calc_stop_long(p_len: i64, x_coeff: f64, q_len: i64) -> f64 {
    let mut best = ctx.lowest_at(p_len, 0) + x_coeff * ctx.atr_at(p_len, 0);
    for k in 1..q_len {
        let fls = ctx.lowest_at(p_len, k) + x_coeff * ctx.atr_at(p_len, k);
        if fls < best {
            best = fls;
        }
    }
    best
}

fn on_bar(ctx: &mut StrategyCtx) {
    let stop_short = calc_stop_short(P_LEN, X_COEFF, Q_LEN);
    let stop_long = calc_stop_long(P_LEN, X_COEFF, Q_LEN);
    let has_prev = ctx.get("has_prev", 0.0) > 0.0;
    let prev_stop_short = ctx.get("prev_stop_short", stop_short);
    let prev_stop_long = ctx.get("prev_stop_long", stop_long);
    ctx.set("prev_stop_short", stop_short);
    ctx.set("prev_stop_long", stop_long);
    ctx.set("has_prev", 1.0);

    if ctx.bar_index() < (P_LEN + Q_LEN) as f64 || !has_prev {
        return;
    }

    let c = ctx.close();
    let prev_c = ctx.close_at(1);
    let long_sig = prev_c <= prev_stop_short && c > stop_short;
    let short_sig = prev_c >= prev_stop_long && c < stop_long;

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
    } else if ctx.is_long() > 0.0 && c < stop_long {
        ctx.exit_long();
    } else if ctx.is_short() > 0.0 && c > stop_short {
        ctx.exit_short();
    }
}
