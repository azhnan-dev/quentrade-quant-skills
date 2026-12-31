// Quentrade Signal Bot Strategy — True Strength Index (TSI) Signal Cross (Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

const LONG_LEN: i64 = 25;
const SHORT_LEN: i64 = 13;
const SIG_LEN: i64 = 13;

fn on_bar(ctx: &mut StrategyCtx) {
    if ctx.bar_index() == 0.0 {
        return;
    }

    let pc = ctx.close() - ctx.close_at(1);
    let abs_pc = pc.abs();

    let a1 = 2.0 / ((LONG_LEN + 1) as f64);
    let a2 = 2.0 / ((SHORT_LEN + 1) as f64);
    let a_sig = 2.0 / ((SIG_LEN + 1) as f64);

    let mut e1_pc = pc;
    let mut e2_pc = pc;
    let mut e1_abs = abs_pc;
    let mut e2_abs = abs_pc;
    let mut tsi_val = 0.0;
    if e2_abs > 1e-12 {
        tsi_val = 100.0 * (e2_pc / e2_abs);
    }
    let mut sig_val = tsi_val;
    let mut prev_tsi = tsi_val;
    let mut prev_sig = sig_val;

    if ctx.get("has_tsi", 0.0) == 0.0 {
        ctx.set("has_tsi", 1.0);
    } else {
        e1_pc = a1 * pc + (1.0 - a1) * ctx.get("e1_pc", 0.0);
        e2_pc = a2 * e1_pc + (1.0 - a2) * ctx.get("e2_pc", 0.0);
        e1_abs = a1 * abs_pc + (1.0 - a1) * ctx.get("e1_abs", 0.0);
        e2_abs = a2 * e1_abs + (1.0 - a2) * ctx.get("e2_abs", 0.0);
        tsi_val = 0.0;
        if e2_abs > 1e-12 {
            tsi_val = 100.0 * (e2_pc / e2_abs);
        }
        prev_tsi = ctx.get("prev_tsi", tsi_val);
        prev_sig = ctx.get("prev_sig", tsi_val);
        sig_val = a_sig * tsi_val + (1.0 - a_sig) * prev_sig;
    }

    ctx.set("e1_pc", e1_pc);
    ctx.set("e2_pc", e2_pc);
    ctx.set("e1_abs", e1_abs);
    ctx.set("e2_abs", e2_abs);
    ctx.set("prev_tsi", tsi_val);
    ctx.set("prev_sig", sig_val);

    if ctx.bar_index() < (LONG_LEN + SHORT_LEN + SIG_LEN) as f64 {
        return;
    }

    if prev_tsi <= prev_sig && tsi_val > sig_val {
        if ctx.is_short() > 0.0 {
            ctx.exit_short();
        }
        if ctx.is_long() == 0.0 {
            ctx.enter_long();
        }
    } else if prev_tsi >= prev_sig && tsi_val < sig_val {
        if ctx.is_long() > 0.0 {
            ctx.exit_long();
        }
        if ctx.is_short() == 0.0 {
            ctx.enter_short();
        }
    }
}
