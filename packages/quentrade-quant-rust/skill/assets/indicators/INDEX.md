# Indeks Indikator — Rust Native DSL (`fn on_bar(ctx: &mut StrategyCtx)`)

Total 45 file indikator siap pakai di direktori `assets/indicators/`. Baca tabel ini untuk memilih 2–4 file relevan sebelum membaca isi kodenya.

| File | Kategori | Ringkasan |
| --- | --- | --- |
| `24-hour-volume.rs` | Volume & Flow | 24-Hour Volume Surge |
| `Accumulation-distribution.rs` | Volume & Flow | Accumulation/Distribution Flow |
| `Advance-decline-line.rs` | Breadth & Regime | Advance-Decline Line |
| `Advance-decline-ratio-bars.rs` | Breadth & Regime | Advance-Decline Ratio Bars |
| `Advance-decline-ratio.rs` | Breadth & Regime | Advance-Decline Ratio |
| `All-time-high-low.rs` | Level & Breakout | High-Low Channel Breakout |
| `Arnaud-Legoux-moving-average.rs` | Trend & MA | Arnaud Legoux Moving Average |
| `Aroon-oscillator.rs` | Trend & MA | Aroon Oscillator Crossover |
| `Aroon.rs` | Trend & MA | Aroon Up / Down Crossover |
| `Auto-fib-extension.rs` | Level & Breakout | Auto Fib Extension Breakout & Target |
| `Auto-fib-retracement.rs` | Quantitative Signal | Auto Fib Retracement Bounce & Target |
| `Auto-pitchfork.rs` | Level & Breakout | Auto Pitchfork Median Channel |
| `Average-directional-index.rs` | Quantitative Signal | Average Directional Index |
| `Awesome-oscillator.rs` | Momentum & Oscillator | Awesome Oscillator Zero-Line Crossover |
| `Balance-of-power.rs` | Quantitative Signal | Balance of Power |
| `BBTrend.rs` | Trend & MA | BBTrend Zero-Line Crossover |
| `Bollinger-Bands-%b.rs` | Volatility & Reversion | Bollinger Bands %b |
| `Bollinger-BandWidth.rs` | Volatility & Reversion | Bollinger BandWidth Squeeze Breakout |
| `Bollinger-Bars.rs` | Volatility & Reversion | Bollinger Bars + Basis/Band Momentum |
| `BollingerBands.rs` | Volatility & Reversion | Bollinger Bands Mean-Reversion |
| `Chaikin-money-flow.rs` | Volume & Flow | Chaikin Money Flow (CMF) Crossover |
| `Chaikin-oscillator.rs` | Momentum & Oscillator | Chaikin Oscillator Zero-Line Crossover |
| `Chande-Kroll-stop.rs` | Level & Breakout | Chande Kroll Stop Breakout & Trailing Stop |
| `Chande-momentum-oscillator.rs` | Momentum & Oscillator | Chande Momentum Oscillator (CMO) Zero-Line Cross |
| `Chandelier-exit.rs` | Level & Breakout | Chandelier Exit Breakout & Trailing Stop |
| `Chop-zone.rs` | Trend & MA | Chop Zone Angle Trend & Chop Filter |
| `Choppiness-index.rs` | Breadth & Regime | Choppiness Index (CHOP Regime Breakout) |
| `Commodity-channel-index.rs` | Level & Breakout | Commodity Channel Index (CCI + Smoothing MA Cross) |
| `Coppock-curve.rs` | Quantitative Signal | Coppock Curve Zero-Line Crossover |
| `Correlation-coefficient.rs` | Trend & MA | Pearson Correlation Coefficient (Trend Linearity) |
| `Detrended-price-oscillator.rs` | Trend & MA | Detrended Price Oscillator (DPO) Crossover |
| `Ease-of-movement.rs` | Quantitative Signal | Ease of Movement (EOM) Zero-Line Crossover |
| `Elder's-force-index.rs` | Quantitative Signal | Elder's Force Index (EFI) Crossover |
| `Envelope.rs` | Momentum & Oscillator | Moving Average Envelope Mean-Reversion |
| `Exponential-moving-average.rs` | Trend & MA | Exponential Moving Average (EMA) Crossover |
| `Fisher-transform.rs` | Quantitative Signal | Fisher Transform & Trigger Crossover |
| `Historical-volatility.rs` | Volatility & Reversion | Historical Volatility (HV Expansion Breakout) |
| `Hull-moving-average.rs` | Trend & MA | Hull Moving Average (HMA) Slope Turn |
| `Ichimoku-cloud.rs` | Trend & MA | Ichimoku Cloud |
| `Intraday-activity-profile.rs` | Session & Seasonality | Intraday Activity Profile Breakout |
| `Rolling-period-high-low.rs` | Level & Breakout | Rolling Period High/Low Breakout |
| `Seasonality.rs` | Session & Seasonality | Cyclical Seasonality Persistence |
| `TrenVolumeProfile.rs` | Volume & Flow | Trend Volume Profile Rolling VWAP |
| `Volatility-cones.rs` | Volatility & Reversion | Volatility Cones Contraction Breakout |
| `Woodies-CCI.rs` | Momentum & Oscillator | Woodies CCI (Zero-Line Cross & +100/-100 Hook) |
