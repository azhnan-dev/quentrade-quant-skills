# Katalog Indikator Quentrade

Dokumen ini dibuat otomatis oleh `scripts/sync.js` dari `indicator/{python,rust,pine-script}` (65 keluarga indikator).

## Cara Menggunakan & Menggabungkan Indikator (Skala Ratusan Indikator)

1. **Jangan memuat semua file sekaligus**: Pindai tabel di bawah terlebih dahulu berdasarkan **Kategori** dan **Ringkasan**, lalu pilih 2–4 indikator yang saling melengkapi.
2. **Susun berlapis lintas kategori** (lihat `references/orderflow.md`):
   - **Layer 1 — Izin Arah / Rezim**: maksimal 1 indikator dari `Trend & MA` atau `Breadth & Regime`.
   - **Layer 2 — Lokasi / Level**: maksimal 1 indikator dari `Level & Breakout` atau `Session & Seasonality`.
   - **Layer 3 — Pemicu / Filter**: 1–2 indikator dari `Volume & Flow`, `Volatility & Reversion`, atau `Momentum & Oscillator`.
3. **Baca implementasi spesifiknya**: Buka file di `assets/indicators/<nama>` pada skill bahasa target agar rumus, batas sandbox (`def on_bar(ctx):` / `fn on_bar(ctx: &mut StrategyCtx)` / `//@version=6` + `f_qt_msg`), dan konvensi non-repaint sesuai standar Quentrade.
4. **Uji ablasi (Ablation)**: Uji baseline vs kombinasi layer lewat backtest; buang indikator yang tidak meningkatkan ekspektasi out-of-sample bersih setelah fee dan slippage.

## Daftar Indikator Tersedia

| Indikator | Kategori | Ringkasan | File (`python` / `rust` / `pine`) |
| --- | --- | --- | --- |
| 24 hour volume | Volume & Flow | 24-Hour Volume Surge | `24-hour-volume.py`, `24-hour-volume.rs`, `24-hour-volume.pine` |
| Accumulation distribution | Volume & Flow | Accumulation/Distribution Flow | `Accumulation-distribution.py`, `Accumulation-distribution.rs`, `Accumulation-distribution.pine` |
| Advance decline line | Breadth & Regime | Advance-Decline Line (OHLCV Breadth Proxy) | `Advance-decline-line.py`, `Advance-decline-line.rs`, `Advance-decline-line.pine` |
| Advance decline ratio | Breadth & Regime | Advance-Decline Ratio (OHLCV Return Breadth Proxy) | `Advance-decline-ratio.py`, `Advance-decline-ratio.rs`, `Advance-decline-ratio.pine` |
| Advance decline ratio bars | Breadth & Regime | Advance-Decline Ratio (Bars) | `Advance-decline-ratio-bars.py`, `Advance-decline-ratio-bars.rs`, `Advance-decline-ratio-bars.pine` |
| All time high low | Level & Breakout | High-Low Channel Breakout (All-Time Lookback) | `All-time-high-low.py`, `All-time-high-low.rs`, `All-time-high-low.pine` |
| Arnaud Legoux moving average | Trend & MA | Arnaud Legoux Moving Average (ALMA) Crossover | `Arnaud-Legoux-moving-average.py`, `Arnaud-Legoux-moving-average.rs`, `Arnaud-Legoux-moving-average.pine` |
| Aroon | Trend & MA | Aroon Up / Down Crossover | `Aroon.py`, `Aroon.rs`, `Aroon.pine` |
| Aroon oscillator | Trend & MA | Aroon Oscillator Crossover | `Aroon-oscillator.py`, `Aroon-oscillator.rs`, `Aroon-oscillator.pine` |
| Auto fib extension | Level & Breakout | Auto Fib Extension Breakout & Target | `Auto-fib-extension.py`, `Auto-fib-extension.rs`, `Auto-fib-extension.pine` |
| Auto fib retracement | Quantitative Signal | Auto Fib Retracement Bounce & Target | `Auto-fib-retracement.py`, `Auto-fib-retracement.rs`, `Auto-fib-retracement.pine` |
| Auto pitchfork | Level & Breakout | Auto Pitchfork Median Channel | `Auto-pitchfork.py`, `Auto-pitchfork.rs`, `Auto-pitchfork.pine` |
| Average directional index | Trend & MA | Average Directional Index (ADX + DI Crossover) | `Average-directional-index.py`, `Average-directional-index.rs`, `Average-directional-index.pine` |
| Average true range | Volatility & Reversion | Average True Range (ATR) Impulse Breakout | `Average-true-range.py`, `Average-true-range.rs`, `Average-true-range.pine` |
| Awesome oscillator | Momentum & Oscillator | Awesome Oscillator Zero-Line Crossover | `Awesome-oscillator.py`, `Awesome-oscillator.rs`, `Awesome-oscillator.pine` |
| Balance of power | Trend & MA | Balance of Power (BOP SMA Crossover) | `Balance-of-power.py`, `Balance-of-power.rs`, `Balance-of-power.pine` |
| BBTrend | Trend & MA | BBTrend Zero-Line Crossover | `BBTrend.py`, `BBTrend.rs`, `BBTrend.pine` |
| Bollinger Band Width | Volatility & Reversion | Bollinger BandWidth Squeeze Breakout | `Bollinger-BandWidth.py`, `Bollinger-BandWidth.rs`, `Bollinger-BandWidth.pine` |
| Bollinger Bands | Volatility & Reversion | Bollinger Bands Mean-Reversion | `BollingerBands.py`, `BollingerBands.rs`, `BollingerBands.pine` |
| Bollinger Bands %b | Volatility & Reversion | Bollinger Bands %b Reversion & Breakout | `Bollinger-Bands-%b.py`, `Bollinger-Bands-%b.rs`, `Bollinger-Bands-%b.pine` |
| Bollinger Bars | Volatility & Reversion | Bollinger Bars + Basis/Band Momentum | `Bollinger-Bars.py`, `Bollinger-Bars.rs`, `Bollinger-Bars.pine` |
| Chaikin money flow | Volume & Flow | Chaikin Money Flow (CMF) Crossover | `Chaikin-money-flow.py`, `Chaikin-money-flow.rs`, `Chaikin-money-flow.pine` |
| Chaikin oscillator | Momentum & Oscillator | Chaikin Oscillator Zero-Line Crossover | `Chaikin-oscillator.py`, `Chaikin-oscillator.rs`, `Chaikin-oscillator.pine` |
| Chande Kroll stop | Level & Breakout | Chande Kroll Stop Breakout & Trailing Stop | `Chande-Kroll-stop.py`, `Chande-Kroll-stop.rs`, `Chande-Kroll-stop.pine` |
| Chande momentum oscillator | Momentum & Oscillator | Chande Momentum Oscillator (CMO) Zero-Line Cross | `Chande-momentum-oscillator.py`, `Chande-momentum-oscillator.rs`, `Chande-momentum-oscillator.pine` |
| Chandelier exit | Level & Breakout | Chandelier Exit Breakout & Trailing Stop | `Chandelier-exit.py`, `Chandelier-exit.rs`, `Chandelier-exit.pine` |
| Chop zone | Trend & MA | Chop Zone Angle Trend & Chop Filter | `Chop-zone.py`, `Chop-zone.rs`, `Chop-zone.pine` |
| Choppiness index | Breadth & Regime | Choppiness Index (CHOP Regime Breakout) | `Choppiness-index.py`, `Choppiness-index.rs`, `Choppiness-index.pine` |
| Commodity channel index | Level & Breakout | Commodity Channel Index (CCI + Smoothing MA Cross) | `Commodity-channel-index.py`, `Commodity-channel-index.rs`, `Commodity-channel-index.pine` |
| Coppock curve | Quantitative Signal | Coppock Curve Zero-Line Crossover | `Coppock-curve.py`, `Coppock-curve.rs`, `Coppock-curve.pine` |
| Correlation coefficient | Trend & MA | Pearson Correlation Coefficient (Trend Linearity) | `Correlation-coefficient.py`, `Correlation-coefficient.rs`, `Correlation-coefficient.pine` |
| Detrended price oscillator | Trend & MA | Detrended Price Oscillator (DPO) Crossover | `Detrended-price-oscillator.py`, `Detrended-price-oscillator.rs`, `Detrended-price-oscillator.pine` |
| Donchian channels | Level & Breakout | Donchian Channels Breakout | `Donchian-channels.py`, `Donchian-channels.rs`, `Donchian-channels.pine` |
| Double EMA | Trend & MA | Double EMA (DEMA) Crossover | `Double-EMA.py`, `Double-EMA.rs`, `Double-EMA.pine` |
| Ease of movement | Quantitative Signal | Ease of Movement (EOM) Zero-Line Crossover | `Ease-of-movement.py`, `Ease-of-movement.rs`, `Ease-of-movement.pine` |
| Elder's force index | Quantitative Signal | Elder's Force Index (EFI) Crossover | `Elder's-force-index.py`, `Elder's-force-index.rs`, `Elder's-force-index.pine` |
| Envelope | Momentum & Oscillator | Moving Average Envelope Mean-Reversion | `Envelope.py`, `Envelope.rs`, `Envelope.pine` |
| Exponential moving average | Trend & MA | Exponential Moving Average (EMA) Crossover | `Exponential-moving-average.py`, `Exponential-moving-average.rs`, `Exponential-moving-average.pine` |
| Fisher transform | Quantitative Signal | Fisher Transform & Trigger Crossover | `Fisher-transform.py`, `Fisher-transform.rs`, `Fisher-transform.pine` |
| Historical volatility | Volatility & Reversion | Historical Volatility (HV Expansion Breakout) | `Historical-volatility.py`, `Historical-volatility.rs`, `Historical-volatility.pine` |
| Hull moving average | Trend & MA | Hull Moving Average (HMA) Slope Turn | `Hull-moving-average.py`, `Hull-moving-average.rs`, `Hull-moving-average.pine` |
| Ichimoku cloud | Trend & MA | Ichimoku Cloud (TK Cross + Kumo Filter) | `Ichimoku-cloud.py`, `Ichimoku-cloud.rs`, `Ichimoku-cloud.pine` |
| Intraday activity profile | Session & Seasonality | Intraday Activity Profile Breakout | `Intraday-activity-profile.py`, `Intraday-activity-profile.rs`, `Intraday-activity-profile.pine` |
| Keltner channels | Volatility & Reversion | Keltner Channels Breakout | `Keltner-channels.py`, `Keltner-channels.rs`, `Keltner-channels.pine` |
| MACD | Trend & MA | MACD Signal Line Crossover | `MACD.py`, `MACD.rs`, `MACD.pine` |
| Money flow index | Volume & Flow | Money Flow Index (MFI Reversal) | `Money-flow-index.py`, `Money-flow-index.rs`, `Money-flow-index.pine` |
| On balance volume | Volume & Flow | On Balance Volume (OBV) Signal Crossover | `On-balance-volume.py`, `On-balance-volume.rs`, `On-balance-volume.pine` |
| Parabolic SAR | Quantitative Signal | Parabolic SAR Reversal | `Parabolic-SAR.py`, `Parabolic-SAR.rs`, `Parabolic-SAR.pine` |
| Pivot points standard | Level & Breakout | Pivot Points Standard (Classic P/R1/S1 Breakout) | `Pivot-points-standard.py`, `Pivot-points-standard.rs`, `Pivot-points-standard.pine` |
| Rate of change | Momentum & Oscillator | Rate of Change (ROC) Crossover | `Rate-of-change.py`, `Rate-of-change.rs`, `Rate-of-change.pine` |
| Relative strength index | Momentum & Oscillator | Relative Strength Index (RSI Reversal) | `Relative-strength-index.py`, `Relative-strength-index.rs`, `Relative-strength-index.pine` |
| Rolling period high low | Level & Breakout | Rolling Period High/Low Channel Breakout | `Rolling-period-high-low.py`, `Rolling-period-high-low.rs`, `Rolling-period-high-low.pine` |
| Seasonality | Session & Seasonality | Cyclical Seasonality Persistence & Drift | `Seasonality.py`, `Seasonality.rs`, `Seasonality.pine` |
| Simple moving average | Trend & MA | Simple Moving Average (SMA) Crossover | `Simple-moving-average.py`, `Simple-moving-average.rs`, `Simple-moving-average.pine` |
| Stochastic | Momentum & Oscillator | Stochastic (%K / %D Oversold-Overbought Cross) | `Stochastic.py`, `Stochastic.rs`, `Stochastic.pine` |
| Stochastic RSI | Momentum & Oscillator | Stochastic RSI Crossover | `Stochastic-RSI.py`, `Stochastic-RSI.rs`, `Stochastic-RSI.pine` |
| Supertrend | Trend & MA | Supertrend Trend Flip | `Supertrend.py`, `Supertrend.rs`, `Supertrend.pine` |
| Tren Volume Profile | Volume & Flow | Trend Volume Profile (Rolling VWAP & Signal) | `TrenVolumeProfile.py`, `TrenVolumeProfile.rs`, `TrenVolumeProfile.pine` |
| Triple EMA | Trend & MA | Triple EMA (TEMA) Crossover | `Triple-EMA.py`, `Triple-EMA.rs`, `Triple-EMA.pine` |
| True strength index | Quantitative Signal | True Strength Index (TSI) Signal Cross | `True-strength-index.py`, `True-strength-index.rs`, `True-strength-index.pine` |
| Volatility cones | Volatility & Reversion | Volatility Cones Contraction Breakout | `Volatility-cones.py`, `Volatility-cones.rs`, `Volatility-cones.pine` |
| VWAP | Level & Breakout | VWAP Crossover & Fair Value Anchor | `VWAP.py`, `VWAP.rs`, `VWAP.pine` |
| Weighted moving average | Trend & MA | Weighted Moving Average (WMA) Crossover | `Weighted-moving-average.py`, `Weighted-moving-average.rs`, `Weighted-moving-average.pine` |
| Williams %R | Momentum & Oscillator | Williams %R Reversal | `Williams-%R.py`, `Williams-%R.rs`, `Williams-%R.pine` |
| Woodies CCI | Momentum & Oscillator | Woodies CCI (Zero-Line Cross & +100/-100 Hook) | `Woodies-CCI.py`, `Woodies-CCI.rs`, `Woodies-CCI.pine` |
