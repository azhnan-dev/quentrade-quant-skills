# Indeks Indikator — Python Signal Bot (`def on_bar(ctx):`)

Total 65 file indikator siap pakai di direktori `assets/indicators/`. Baca tabel ini untuk memilih 2–4 file relevan sebelum membaca isi kodenya.

| File | Kategori | Ringkasan |
| --- | --- | --- |
| `24-hour-volume.py` | Volume & Flow | 24-Hour Volume Surge |
| `Accumulation-distribution.py` | Volume & Flow | Accumulation/Distribution Flow |
| `Advance-decline-line.py` | Breadth & Regime | Advance-Decline Line (OHLCV Breadth Proxy) |
| `Advance-decline-ratio-bars.py` | Breadth & Regime | Advance-Decline Ratio (Bars) |
| `Advance-decline-ratio.py` | Breadth & Regime | Advance-Decline Ratio (OHLCV Return Breadth Proxy) |
| `All-time-high-low.py` | Level & Breakout | High-Low Channel Breakout (All-Time Lookback) |
| `Arnaud-Legoux-moving-average.py` | Trend & MA | Arnaud Legoux Moving Average (ALMA) Crossover |
| `Aroon-oscillator.py` | Trend & MA | Aroon Oscillator Crossover |
| `Aroon.py` | Trend & MA | Aroon Up / Down Crossover |
| `Auto-fib-extension.py` | Level & Breakout | Auto Fib Extension Breakout & Target |
| `Auto-fib-retracement.py` | Quantitative Signal | Auto Fib Retracement Bounce & Target |
| `Auto-pitchfork.py` | Level & Breakout | Auto Pitchfork Median Channel |
| `Average-directional-index.py` | Trend & MA | Average Directional Index (ADX + DI Crossover) |
| `Average-true-range.py` | Volatility & Reversion | Average True Range (ATR) Impulse Breakout |
| `Awesome-oscillator.py` | Momentum & Oscillator | Awesome Oscillator Zero-Line Crossover |
| `BBTrend.py` | Trend & MA | BBTrend Zero-Line Crossover |
| `Balance-of-power.py` | Trend & MA | Balance of Power (BOP SMA Crossover) |
| `Bollinger-BandWidth.py` | Volatility & Reversion | Bollinger BandWidth Squeeze Breakout |
| `Bollinger-Bands-%b.py` | Volatility & Reversion | Bollinger Bands %b Reversion & Breakout |
| `Bollinger-Bars.py` | Volatility & Reversion | Bollinger Bars + Basis/Band Momentum |
| `BollingerBands.py` | Volatility & Reversion | Bollinger Bands Mean-Reversion |
| `Chaikin-money-flow.py` | Volume & Flow | Chaikin Money Flow (CMF) Crossover |
| `Chaikin-oscillator.py` | Momentum & Oscillator | Chaikin Oscillator Zero-Line Crossover |
| `Chande-Kroll-stop.py` | Level & Breakout | Chande Kroll Stop Breakout & Trailing Stop |
| `Chande-momentum-oscillator.py` | Momentum & Oscillator | Chande Momentum Oscillator (CMO) Zero-Line Cross |
| `Chandelier-exit.py` | Level & Breakout | Chandelier Exit Breakout & Trailing Stop |
| `Chop-zone.py` | Trend & MA | Chop Zone Angle Trend & Chop Filter |
| `Choppiness-index.py` | Breadth & Regime | Choppiness Index (CHOP Regime Breakout) |
| `Commodity-channel-index.py` | Level & Breakout | Commodity Channel Index (CCI + Smoothing MA Cross) |
| `Coppock-curve.py` | Quantitative Signal | Coppock Curve Zero-Line Crossover |
| `Correlation-coefficient.py` | Trend & MA | Pearson Correlation Coefficient (Trend Linearity) |
| `Detrended-price-oscillator.py` | Trend & MA | Detrended Price Oscillator (DPO) Crossover |
| `Donchian-channels.py` | Level & Breakout | Donchian Channels Breakout |
| `Double-EMA.py` | Trend & MA | Double EMA (DEMA) Crossover |
| `Ease-of-movement.py` | Quantitative Signal | Ease of Movement (EOM) Zero-Line Crossover |
| `Elder's-force-index.py` | Quantitative Signal | Elder's Force Index (EFI) Crossover |
| `Envelope.py` | Momentum & Oscillator | Moving Average Envelope Mean-Reversion |
| `Exponential-moving-average.py` | Trend & MA | Exponential Moving Average (EMA) Crossover |
| `Fisher-transform.py` | Quantitative Signal | Fisher Transform & Trigger Crossover |
| `Historical-volatility.py` | Volatility & Reversion | Historical Volatility (HV Expansion Breakout) |
| `Hull-moving-average.py` | Trend & MA | Hull Moving Average (HMA) Slope Turn |
| `Ichimoku-cloud.py` | Trend & MA | Ichimoku Cloud (TK Cross + Kumo Filter) |
| `Intraday-activity-profile.py` | Session & Seasonality | Intraday Activity Profile Breakout |
| `Keltner-channels.py` | Volatility & Reversion | Keltner Channels Breakout |
| `MACD.py` | Trend & MA | MACD Signal Line Crossover |
| `Money-flow-index.py` | Volume & Flow | Money Flow Index (MFI Reversal) |
| `On-balance-volume.py` | Volume & Flow | On Balance Volume (OBV) Signal Crossover |
| `Parabolic-SAR.py` | Quantitative Signal | Parabolic SAR Reversal |
| `Pivot-points-standard.py` | Level & Breakout | Pivot Points Standard (Classic P/R1/S1 Breakout) |
| `Rate-of-change.py` | Momentum & Oscillator | Rate of Change (ROC) Crossover |
| `Relative-strength-index.py` | Momentum & Oscillator | Relative Strength Index (RSI Reversal) |
| `Rolling-period-high-low.py` | Level & Breakout | Rolling Period High/Low Channel Breakout |
| `Seasonality.py` | Session & Seasonality | Cyclical Seasonality Persistence & Drift |
| `Simple-moving-average.py` | Trend & MA | Simple Moving Average (SMA) Crossover |
| `Stochastic-RSI.py` | Momentum & Oscillator | Stochastic RSI Crossover |
| `Stochastic.py` | Momentum & Oscillator | Stochastic (%K / %D Oversold-Overbought Cross) |
| `Supertrend.py` | Trend & MA | Supertrend Trend Flip |
| `TrenVolumeProfile.py` | Volume & Flow | Trend Volume Profile (Rolling VWAP & Signal) |
| `Triple-EMA.py` | Trend & MA | Triple EMA (TEMA) Crossover |
| `True-strength-index.py` | Quantitative Signal | True Strength Index (TSI) Signal Cross |
| `VWAP.py` | Level & Breakout | VWAP Crossover & Fair Value Anchor |
| `Volatility-cones.py` | Volatility & Reversion | Volatility Cones Contraction Breakout |
| `Weighted-moving-average.py` | Trend & MA | Weighted Moving Average (WMA) Crossover |
| `Williams-%R.py` | Momentum & Oscillator | Williams %R Reversal |
| `Woodies-CCI.py` | Momentum & Oscillator | Woodies CCI (Zero-Line Cross & +100/-100 Hook) |
