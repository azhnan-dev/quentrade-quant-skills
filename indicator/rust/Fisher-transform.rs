// Quentrade Signal Bot Strategy — Fisher Transform & Trigger Crossover (Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

const LENGTH: i64 = 9;

fn clamp_val(val: f64) -> f64 {
    if val > 0.99 {
        0.999
    } else if val < -0.99 {
        -0.999
    } else {
        val
    }
}

fn on_bar(ctx: &mut StrategyCtx) {
    let bars_seen = (ctx.bar_index() as i64) + 1;
    let mut win = LENGTH;
    if bars_seen < LENGTH {
        win = bars_seen;
    }
    let hl2_now = 0.5 * (ctx.high() + ctx.low());
    let mut hi = hl2_now;
    let mut lo = hl2_now;
    for k in 1..win {
        let v = 0.5 * (ctx.high_at(k) + ctx.low_at(k));
        if v > hi {
            hi = v;
        }
        if v < lo {
            lo = v;
        }
    }

    let prev_val = ctx.get("val", 0.0);
    let span = hi - lo;
    let mut norm = 0.0;
    if span > 0.0 {
        norm = (hl2_now - lo) / span - 0.5;
    }
    let val = clamp_val(0.66 * norm + 0.67 * prev_val);

    let prev_fish1 = ctx.get("fish1", 0.0);
    let prev_fish2 = ctx.get("fish2", 0.0);
    let fish1 = 0.5 * ((1.0 + val) / (1.0 - val)).ln() + 0.5 * prev_fish1;
    let fish2 = prev_fish1;

    ctx.set("val", val);
    ctx.set("fish1", fish1);
    ctx.set("fish2", fish2);

    if ctx.bar_index() < (LENGTH + 2) as f64 {
        return;
    }

    if prev_fish1 <= prev_fish2 && fish1 > fish2 {
        if ctx.is_short() > 0.0 {
            ctx.exit_short();
        }
        if ctx.is_long() == 0.0 {
            ctx.enter_long();
        }
    } else if prev_fish1 >= prev_fish2 && fish1 < fish2 {
        if ctx.is_long() > 0.0 {
            ctx.exit_long();
        }
        if ctx.is_short() == 0.0 {
            ctx.enter_short();
        }
    }
}
