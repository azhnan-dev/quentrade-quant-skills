// Quentrade Signal Bot Strategy — Aroon Up / Down Crossover (Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

fn on_bar(ctx: &mut StrategyCtx) {
    if ctx.bar_index() < 16.0 {
        return;
    }

    let mut best_h = ctx.high();
    let mut high_bars = 0.0;
    if ctx.high_at(1) > best_h { best_h = ctx.high_at(1); high_bars = 1.0; }
    if ctx.high_at(2) > best_h { best_h = ctx.high_at(2); high_bars = 2.0; }
    if ctx.high_at(3) > best_h { best_h = ctx.high_at(3); high_bars = 3.0; }
    if ctx.high_at(4) > best_h { best_h = ctx.high_at(4); high_bars = 4.0; }
    if ctx.high_at(5) > best_h { best_h = ctx.high_at(5); high_bars = 5.0; }
    if ctx.high_at(6) > best_h { best_h = ctx.high_at(6); high_bars = 6.0; }
    if ctx.high_at(7) > best_h { best_h = ctx.high_at(7); high_bars = 7.0; }
    if ctx.high_at(8) > best_h { best_h = ctx.high_at(8); high_bars = 8.0; }
    if ctx.high_at(9) > best_h { best_h = ctx.high_at(9); high_bars = 9.0; }
    if ctx.high_at(10) > best_h { best_h = ctx.high_at(10); high_bars = 10.0; }
    if ctx.high_at(11) > best_h { best_h = ctx.high_at(11); high_bars = 11.0; }
    if ctx.high_at(12) > best_h { best_h = ctx.high_at(12); high_bars = 12.0; }
    if ctx.high_at(13) > best_h { best_h = ctx.high_at(13); high_bars = 13.0; }
    if ctx.high_at(14) > best_h { high_bars = 14.0; }

    let mut best_l = ctx.low();
    let mut low_bars = 0.0;
    if ctx.low_at(1) < best_l { best_l = ctx.low_at(1); low_bars = 1.0; }
    if ctx.low_at(2) < best_l { best_l = ctx.low_at(2); low_bars = 2.0; }
    if ctx.low_at(3) < best_l { best_l = ctx.low_at(3); low_bars = 3.0; }
    if ctx.low_at(4) < best_l { best_l = ctx.low_at(4); low_bars = 4.0; }
    if ctx.low_at(5) < best_l { best_l = ctx.low_at(5); low_bars = 5.0; }
    if ctx.low_at(6) < best_l { best_l = ctx.low_at(6); low_bars = 6.0; }
    if ctx.low_at(7) < best_l { best_l = ctx.low_at(7); low_bars = 7.0; }
    if ctx.low_at(8) < best_l { best_l = ctx.low_at(8); low_bars = 8.0; }
    if ctx.low_at(9) < best_l { best_l = ctx.low_at(9); low_bars = 9.0; }
    if ctx.low_at(10) < best_l { best_l = ctx.low_at(10); low_bars = 10.0; }
    if ctx.low_at(11) < best_l { best_l = ctx.low_at(11); low_bars = 11.0; }
    if ctx.low_at(12) < best_l { best_l = ctx.low_at(12); low_bars = 12.0; }
    if ctx.low_at(13) < best_l { best_l = ctx.low_at(13); low_bars = 13.0; }
    if ctx.low_at(14) < best_l { low_bars = 14.0; }

    let aroon_up = 100.0 * (14.0 - high_bars) / 14.0;
    let aroon_down = 100.0 * (14.0 - low_bars) / 14.0;

    if aroon_up >= 70.0 && aroon_down <= 30.0 {
        if ctx.is_short() > 0.0 {
            ctx.exit_short();
        }
        if ctx.is_long() == 0.0 {
            ctx.enter_long();
        }
    } else if aroon_down >= 70.0 && aroon_up <= 30.0 {
        if ctx.is_long() > 0.0 {
            ctx.exit_long();
        }
        if ctx.is_short() == 0.0 {
            ctx.enter_short();
        }
    } else if ctx.is_long() > 0.0 && aroon_up < 40.0 && aroon_down > 60.0 {
        ctx.exit_long();
    } else if ctx.is_short() > 0.0 && aroon_down < 40.0 && aroon_up > 60.0 {
        ctx.exit_short();
    }
}
