---
name: quentrade-quant-pine-script
description: >-
  Strategi quantitative Pine Script v6 di TradingView dengan HTF non-repaint, proxy volume delta, manajemen risiko, dan alert webhook Quentrade (`https://quentrade.com/api/v1/signal_bots/webhooks`). Gunakan setiap kali pengguna meminta strategi atau indikator TradingView, Pine Script, perbaikan repaint, alert JSON, atau menghubungkan TradingView ke Signal Bot Quentrade.
---

# quentrade-quant-pine-script

Menulis strategi Pine Script v6 yang non-repaint, memperhitungkan fee & slippage, dan siap mengirim alert webhook ke **Quentrade Signal Bot**.

## Aturan keras

1. Jalankan `references/quant-protocol.md` berurutan. Tulis kartu hipotesis dan hitung winrate impas sebelum kode.
2. Jangan mengarang angka performa. Selalu nyatakan script perlu dikompilasi di TradingView Pine Editor.
3. Jangan menjanjikan profit, winrate, atau jumlah trade.
4. Candle tidak berisi order book atau GEX; nyatakan bahwa intrabar delta adalah proxy.
5. Selalu pakai `//@version=6` dan `strategy()` dengan `commission_value` + `slippage` + konfirmasi `barstate.isconfirmed`.
6. Setiap strategi **wajib** menyertakan helper payload webhook Quentrade (`f_qt_msg`) yang mendukung mode `custom` (`Any alert() function call` via `alert()`) maupun mode `strategy`. Rujuk `assets/indicators/INDEX.md` dan `assets/htf_delta_breakout.pine`.

## Komposisi Multi-Indikator (Ratusan Contoh Terpasang)

1. Buka `references/indicator-catalog.md` dan `assets/indicators/INDEX.md` untuk melihat seluruh koleksi indikator Pine Script v6 yang terpasang.
2. Pilih **2–4 indikator pelengkap lintas fungsi** (filter HTF/tren, lokasi support/resistance, pemicu flow/volatilitas), baca file `.pine` terpilih di `assets/indicators/`, lalu gabungkan dalam satu `strategy()` non-repaint berkonfirmasi `barstate.isconfirmed` + `alert(f_qt_msg(...), alert.freq_once_per_bar_close)`.

## Referensi (baca saat diperlukan)

| File | Baca ketika |
| --- | --- |
| references/quant-protocol.md | selalu, di awal |
| references/quentrade-integration.md | menyusun payload JSON webhook Quentrade |
| references/orderflow.md | memakai delta proxy atau filter HTF |
| references/exchanges.json | memilih exchange dan format simbol |
| references/pine.md | selalu saat menulis atau mengonversi indikator Pine Script |
| references/indicator-catalog.md | melihat katalog seluruh indikator & aturan penggabungan berlapis |
| references/strategy-catalog.md | melihat katalog strategi multi-indikator + manajemen risiko |
| assets/indicators/INDEX.md | indeks & contoh indikator Pine Script v6 + webhook siap pakai |
| assets/strategies/INDEX.md | indeks & contoh strategi multi-indikator Pine Script v6 siap pakai |
| assets/htf_delta_breakout.pine | template lengkap strategi HTF + alert webhook Quentrade |
