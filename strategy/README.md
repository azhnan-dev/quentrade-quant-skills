# Quentrade Multi-Indicator Strategies

Complete, production-ready multi-indicator trading strategies implemented 1:1 across **Pine Script v6 (Quentrade Webhook)**, **Python 3.11 AST Sandbox**, and **Rust Native DSL**.

Every strategy follows Quentrade's 3-layer composition framework plus explicit risk management:

1. **Layer 1 — Trend / Regime Filter**: Identifies whether the market is trending or range-bound (`ADX`, `EMA(50)`, `Ichimoku Kumo`, `Choppiness Index`).
2. **Layer 2 — Structure / Setup**: Locates price breakouts, volatility compression, or statistical bands (`Donchian Channels`, `BB/KC Squeeze`, `Rolling VWAP ± StDev`, `EMA(21)/EMA(55)`).
3. **Layer 3 — Momentum / Volume Trigger**: Confirms execution with flow or momentum (`CMF`, `MACD Histogram`, `RSI`, `MFI`, `Volume SMA`).
4. **Explicit Risk Management**: Fixed ATR stop-loss, R-multiple take-profit, break-even stop latching, Chandelier/Supertrend trailing stop, and bar-count time stops.

## Strategy Catalog

| Strategy | Market Regime | Layers | Risk Controls |
| --- | --- | --- | --- |
| `Trend-breakout-atr` | Strong trend breakout | `ADX(14)>=20` + `DI` + `Donchian(20)` + `CMF(20)` | `2.0x ATR` Chandelier trailing stop + `3.5R` TP |
| `Volatility-squeeze-momentum` | Volatility compression breakout | `EMA(50)` + `BB(20,2)/KC(20,1.5)` + `MACD(12,26,9)` | `1.8x ATR` SL + `3.0R` TP + MACD exhaustion exit |
| `Vwap-rsi-mean-reversion` | Range / choppy market | `CHOP(14)>45` + `VWAP(24)±1.5σ` + `RSI(14)` | `VWAP(24)` TP + `2.0x ATR` SL + `12`-bar time stop |
| `Ichimoku-supertrend-flow` | Macro trend alignment | `Ichimoku Kumo(9,26,52)` + `Supertrend(10,3.0)` + `MFI(14)` | `Supertrend` trailing exit + `2.5x ATR` hard cap SL |
| `Ema-adx-chop-regime` | High-conviction trend cross | `ADX(14)>=22` + `EMA(21/55)` + `Vol > VolSMA(20)*1.1` | `1.5x ATR` SL + `+1.0R` break-even lock + `2.5R` TP |
