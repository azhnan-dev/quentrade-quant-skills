# Aturan uji kelima strategi (ditetapkan sebelum ada hasil)

Ditulis 2027-01-01, sebelum backtest apa pun dijalankan pada data harga nyata. Perubahan setelah hasil terlihat wajib dicatat di bagian "Penyimpangan".

## Rancangan

| Hal | Ketetapan |
| --- | --- |
| Strategi | 5 berkas `strategy/python/`, parameter bawaan, tanpa optimasi |
| Versi kode | `asli` (commit b116eca) dan `perbaikan` (setelah cacat logika dibetulkan). Vonis memakai `perbaikan`; `asli` hanya pembanding |
| Pasar | Perpetual USDT: BTC, ETH, SOL, BNB, XRP |
| Timeframe | 1h untuk vonis; 4h hanya informasi dan tidak bisa menyelamatkan strategi yang gagal di 1h |
| In-sample (IS) | 2021-01-01 s.d. 2024-12-31 |
| Out-of-sample (OOS) | 2025-01-01 s.d. 2026-11-30 |
| Walk-forward | blok 3 bulan berurutan, 2022-01-01 s.d. 2026-11-30 (blok terakhir 2 bulan). Parameter tetap, jadi ini uji kestabilan antarwaktu, bukan penyetelan ulang |
| Embargo | trade yang dibuka di satu periode dan ditutup di periode berikutnya dibuang |
| Eksekusi | sinyal di close bar, isi di open bar berikutnya, satu posisi, notional 1x ekuitas |
| Biaya dasar | fee taker 5 bps per sisi, slippage 2 bps per sisi, funding historis nyata |
| Stres | slippage 2x (4 bps per sisi), fee dan funding sama |
| Parameter tetangga | tiap parameter numerik utama digeser -20% dan +20%, satu per satu, hanya di IS |

## Parameter yang digeser untuk K7

Periode dibulatkan ke bilangan bulat terdekat.

| Strategi | Parameter |
| --- | --- |
| Trend-breakout-atr | ADX_MIN, DONCH_LEN, CMF_THRESH, TRAIL_MULT, TP_R |
| Volatility-squeeze-momentum | EMA_BIAS_LEN, BB_LEN, KC_MULT, SL_MULT, TP_R |
| Vwap-rsi-mean-reversion | CHOP_MIN, VWAP_LEN, BAND_MULT, SL_MULT, MAX_BARS |
| Ichimoku-supertrend-flow | KIJUN_LEN, SENKOU_LEN, ST_PERIOD, ST_MULT, SL_MULT |
| Ema-adx-chop-regime | FAST_LEN, SLOW_LEN, ADX_MIN, VOL_MULT, SL_MULT, TP_R |

## Kriteria lolos (1h, gabungan lima pair)

| Kode | Syarat |
| --- | --- |
| K1 | Ekspektasi bersih per trade IS > 0 |
| K2 | Ekspektasi bersih per trade OOS > 0 |
| K3 | Ekspektasi bersih OOS > 0 pada slippage 2x |
| K4 | Minimal 100 trade OOS |
| K5 | Minimal 60% blok walk-forward berekspektasi positif (blok tanpa trade dihitung tidak positif) |
| K6 | Minimal 3 dari 5 pair positif di OOS |
| K7 | Minimal 70% parameter tetangga tetap positif di IS |
| K8 | Deflated Sharpe OOS >= 0,95 dari return harian portofolio bobot sama, dengan N = jumlah semua konfigurasi yang dijalankan |

Vonis:
- **LOLOS ke paper trading**: K1 sampai K8 terpenuhi. Ini bukan izin live.
- **GAGAL**: K1, K2, atau K3 tidak terpenuhi.
- **BELUM TERBUKTI**: K1 sampai K3 terpenuhi, tetapi ada syarat lain yang tidak terpenuhi atau tidak bisa dihitung.

K8 memakai return harian, bukan per trade, karena posisi di lima pair bergerak bersama dan tidak boleh dianggap bukti yang saling bebas.

## Keterbatasan yang sudah diketahui

- Strategi ditulis setelah sebagian besar data ini terjadi, jadi OOS di sini tidak dijamin belum pernah dilihat penulisnya. Hanya paper trading ke depan yang benar-benar baru.
- Lima pair ini dipilih dari koin yang masih besar hari ini (survivorship bias).
- Slippage adalah asumsi, bukan hasil pengukuran order book.

## Rincian yang dikunci sebelum uji penuh

- N untuk K8 = 92: 40 konfigurasi dasar (5 strategi x 2 versi x 2 timeframe x 2 slippage) + 52 parameter tetangga.
- Posisi yang masih terbuka di akhir data dibuang, sama seperti trade yang menyeberangi batas periode.
- Simulator: commit e5f1cb3 (PR 3). Strategi `perbaikan`: commit 7aac679 (PR 2).

## Penyimpangan

Belum ada.
