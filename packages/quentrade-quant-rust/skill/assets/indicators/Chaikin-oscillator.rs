// Quentrade Signal Bot Strategy — Chaikin Oscillator Zero-Line Crossover (Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

const FAST_LEN: i64 = 3;
const SLOW_LEN: i64 = 10;

fn on_bar(ctx: &mut StrategyCtx) {
    let h = ctx.high();
    let l = ctx.low();
    let c = ctx.close();
    let v = ctx.volume();
    let mut mfm = 0.0;
    if h != l {
        mfm = (2.0 * c - l - h) / (h - l);
    }
    let ad = ctx.get("ad_cum", 0.0) + mfm * v;

    let mut ema_fast = ad;
    let mut ema_slow = ad;
    if ctx.bar_index() > 0.0 {
        let af = 2.0 / ((FAST_LEN + 1) as f64);
        let a_s = 2.0 / ((SLOW_LEN + 1) as f64);
        ema_fast = af * ad + (1.0 - af) * ctx.get("ema_fast", ad);
        ema_slow = a_s * ad + (1.0 - a_s) * ctx.get("ema_slow", ad);
    }

    let osc = ema_fast - ema_slow;
    let prev_osc = ctx.get("prev_osc", osc);

    ctx.set("ad_cum", ad);
    ctx.set("ema_fast", ema_fast);
    ctx.set("ema_slow", ema_slow);
    ctx.set("prev_osc", osc);

    let mut max_len = SLOW_LEN;
    if FAST_LEN > SLOW_LEN {
        max_len = FAST_LEN;
    }
    if ctx.bar_index() < max_len as f64 {
        return;
    }

    if prev_osc <= 0.0 && osc > 0.0 {
        if ctx.is_short() > 0.0 {
            ctx.exit_short();
        }
        if ctx.is_long() == 0.0 {
            ctx.enter_long();
        }
    } else if prev_osc >= 0.0 && osc < 0.0 {
        if ctx.is_long() > 0.0 {
            ctx.exit_long();
        }
        if ctx.is_short() == 0.0 {
            ctx.enter_short();
        }
    }
}
