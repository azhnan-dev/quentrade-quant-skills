// Quentrade Signal Bot Strategy — Aroon Up / Down Crossover (Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

const LENGTH: i64 = 14;

fn aroon_up_at(shift: i64, length: i64) -> f64 {
    let mut best_high = ctx.high_at(shift);
    let mut high_bars = 0.0;
    for k in 1..=length {
        let h = ctx.high_at(shift + k);
        if h > best_high {
            best_high = h;
            high_bars = k as f64;
        }
    }
    let len_f = length as f64;
    100.0 * (len_f - high_bars) / len_f
}

fn aroon_down_at(shift: i64, length: i64) -> f64 {
    let mut best_low = ctx.low_at(shift);
    let mut low_bars = 0.0;
    for k in 1..=length {
        let l = ctx.low_at(shift + k);
        if l < best_low {
            best_low = l;
            low_bars = k as f64;
        }
    }
    let len_f = length as f64;
    100.0 * (len_f - low_bars) / len_f
}

fn on_bar(ctx: &mut StrategyCtx) {
    if ctx.bar_index() < (LENGTH + 3) as f64 {
        return;
    }

    let up_now = aroon_up_at(0, LENGTH);
    let down_now = aroon_down_at(0, LENGTH);
    let up_prev = aroon_up_at(1, LENGTH);
    let down_prev = aroon_down_at(1, LENGTH);

    if up_prev <= down_prev && up_now > down_now && up_now >= 70.0 {
        if ctx.is_short() > 0.0 {
            ctx.exit_short();
        }
        if ctx.is_long() == 0.0 {
            ctx.enter_long();
        }
    } else if down_prev <= up_prev && down_now > up_now && down_now >= 70.0 {
        if ctx.is_long() > 0.0 {
            ctx.exit_long();
        }
        if ctx.is_short() == 0.0 {
            ctx.enter_short();
        }
    } else if ctx.is_long() > 0.0 && up_now < 40.0 && down_now > 60.0 {
        ctx.exit_long();
    } else if ctx.is_short() > 0.0 && down_now < 40.0 && up_now > 60.0 {
        ctx.exit_short();
    }
}
