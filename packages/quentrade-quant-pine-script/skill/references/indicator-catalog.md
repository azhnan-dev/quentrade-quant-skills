# Katalog Indikator Quentrade

Dokumen ini dibuat otomatis oleh `scripts/sync.js` dari `indicator/{python,rust,pine-script}` (14 keluarga indikator).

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
| Bollinger Bands %b | Volatility & Reversion | Bollinger Bands %b Reversion & Breakout | `Bollinger-Bands-%b.py`, `Bollinger-Bands-%b.rs`, `Bollinger-Bands-%b.pine` |
| Intraday activity profile | Session & Seasonality | Intraday Activity Profile Breakout | `Intraday-activity-profile.py`, `Intraday-activity-profile.rs`, `Intraday-activity-profile.pine` |
| Rolling period high low | Level & Breakout | Rolling Period High/Low Channel Breakout | `Rolling-period-high-low.py`, `Rolling-period-high-low.rs`, `Rolling-period-high-low.pine` |
| Seasonality | Session & Seasonality | Cyclical Seasonality Persistence & Drift | `Seasonality.py`, `Seasonality.rs`, `Seasonality.pine` |
| Tren Volume Profile | Volume & Flow | Trend Volume Profile (Rolling VWAP & Signal) | `TrenVolumeProfile.py`, `TrenVolumeProfile.rs`, `TrenVolumeProfile.pine` |
| Volatility cones | Volatility & Reversion | Volatility Cones Contraction Breakout | `Volatility-cones.py`, `Volatility-cones.rs`, `Volatility-cones.pine` |
