// Quentrade Signal Bot Strategy — Aroon Oscillator Crossover (Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

const LENGTH: i64 = 14;

fn aroon_osc(ctx: &mut StrategyCtx, shift: i64) -> f64 {
    let mut best_h = ctx.high_at(shift);
    let mut best_l = ctx.low_at(shift);
    let mut high_bars = 0.0;
    let mut low_bars = 0.0;

    for k in 1..=LENGTH {
        let h = ctx.high_at(shift + k);
        let l = ctx.low_at(shift + k);
        if h > best_h {
            best_h = h;
            high_bars = k as f64;
        }
        if l < best_l {
            best_l = l;
            low_bars = k as f64;
        }
    }

    let len_f = LENGTH as f64;
    let aroon_up = 100.0 * (len_f - high_bars) / len_f;
    let aroon_dn = 100.0 * (len_f - low_bars) / len_f;
    aroon_up - aroon_dn
}

fn on_bar(ctx: &mut StrategyCtx) {
    if ctx.bar_index() < (LENGTH + 3) as f64 {
        return;
    }

    let osc_now = aroon_osc(ctx, 0);
    let osc_prev = aroon_osc(ctx, 1);

    if osc_prev <= 0.0 && osc_now > 0.0 {
        if ctx.is_short() > 0.0 {
            ctx.exit_short();
        }
        if ctx.is_long() == 0.0 {
            ctx.enter_long();
        }
    } else if osc_prev >= 0.0 && osc_now < 0.0 {
        if ctx.is_long() > 0.0 {
            ctx.exit_long();
        }
        if ctx.is_short() == 0.0 {
            ctx.enter_short();
        }
    }
}
