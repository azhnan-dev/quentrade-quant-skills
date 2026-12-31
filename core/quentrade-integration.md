# Integrasi Quentrade Signal Bot

Quentrade mendukung dua alur strategi: **Strategy Builder IDE bawaan (`?view=Signal+Bot`)** dan **Webhook (`POST https://quentrade.com/api/v1/signal_bots/webhooks`)**.

---

## Jalur 1 — Signal Bot Strategy Builder (`?view=Signal+Bot`)

Kode Python maupun Rust diuji dan dijalankan per candle oleh sandbox Quentrade melalui endpoint:

- Validasi: `POST /api/v1/bots/signal/strategies/validate`
- Backtest: `POST /api/v1/bots/signal/strategies/backtest` (parameter UI toolbar: `exchange`, `market_type` (`futures` → `allow_short: true`; `spot` → `allow_short: false`), `pair`, `timeframe` (`5m`, `15m`, `1h`, `4h`, `1d`), `period_days` (`7` hari, `30` hari/1 bulan, `90` hari/3 bulan, `180` hari/6 bulan, `365`/1 tahun, `730`/2 tahun, `1825`/5 tahun — dibatasi plan; default `30` di-clamp ke limit plan, mis. Free `7` hari), `initial_capital` (`1000`), `fee_pct` (`0.04`), `tp_pct: 0`, `sl_pct: 0`, `order_size_pct = 95`, `leverage = 1`)
- Simpan / Daftar: `GET/POST/PUT/DELETE /api/v1/bots/signal/strategies`

Catatan penting saat merancang strategi untuk drawer Strategy Builder (`?view=Signal+Bot`):

- Editor mendeteksi bahasa **Python** vs **Rust** secara otomatis dari isi kode (`def on_bar(ctx):` vs `fn on_bar(ctx: &mut StrategyCtx)` / `let ... =`).
- Selaraskan warm-up indikator dengan kombinasi `Periode` (`period_days`) dan `Timeframe` pengguna: misalnya `7` hari pada `4h` hanya berisi ~42 candle, sehingga strategi swing ber-warm-up panjang (`>= 50` bar) memerlukan `Timeframe` `15m`/`1h` atau `Periode` `1 tahun`–`5 tahun` (`365`–`1825` hari) agar cukup sampel transaksi untuk evaluasi statistik (`>= 100` trade di `quant-protocol.md`).
- Tidak ada input `TP%`/`SL%` statis di toolbar Strategy Builder (`tp_pct` & `sl_pct` dikirim `0` secara dinamis), sehingga strategi **wajib** memiliki logika exit/SL/TP/trailing atau invalidasi sinyal secara dinamis di dalam `on_bar`.
- Jika pengguna memilih pasar `Spot` (`allow_short: false`), panggilan `ctx.enter_short()` akan diabaikan oleh backend — rancang kondisi long + exit long yang lengkap, atau nyatakan bila strategi khusus `Futures`.

### Aturan Sandbox Python (`def on_bar(ctx):`)

- Wajib mendefinisikan `def on_bar(ctx):` sebagai entrypoint synchronous (atau method `on_bar(self, ctx)` pada class strategi).
- Wajib memanggil minimal satu aksi entry (`ctx.enter_long()` atau `ctx.enter_short()`).
- Modul stdlib yang diizinkan: `math`, `statistics`, `collections`, `dataclasses`, `typing`, `itertools`, `functools`. Dilarang I/O, jaringan, refleksi (`eval`, `exec`, `open`, `os`, `sys`, `requests`), `async def`, `with`, `yield`, atau atribut dunder (`__...`) di luar `__init__`.
- Mendukung helper `def`, `@dataclass`, `@staticmethod`, `@lru_cache`, loop `for`/`while` (dijaga loop guard runtime), dan state persisten lintas bar via `ctx.set("key", val)` / `ctx.get("key", default)`.
- Built-in yang diizinkan: `abs`, `min`, `max`, `round`, `int`, `float`, `bool`, `str`, `len`, `range`, `sum`, `enumerate`, `zip`, `sorted`, `reversed`, `any`, `all`, `list`, `dict`, `set`, `tuple`, `pow`, `map`, `filter`, `divmod`, `isinstance`.

### Aturan Rust Native DSL (`fn on_bar(ctx: &mut StrategyCtx)`)

- Wajib mendefinisikan `fn on_bar(ctx: &mut StrategyCtx) { ... }`.
- Wajib memanggil minimal satu aksi entry (`ctx.enter_long()` atau `ctx.enter_short()`).
- Mendukung `use quentrade::prelude::*;` / `std::f64::*`, `const`, fungsi helper `fn` (tanpa parameter `ctx` — akses `ctx.*` langsung di dalam helper, dan oper nilai `const` yang dibutuhkan sebagai argumen eksplisit), `let [mut] x [: f64|f32|i64|i32|usize|isize|bool] = expr;` (wajib langsung diinisialisasi), blok `if / else if / else` sebagai statement (bukan ekspresi nilai `let x = if ...`), loop `for i in 0..n` / `0..=n` & `while`, `break;`, `continue;`, `return [val];`, cast primitif `as f64`/`as usize`, serta method numerik `.abs()`, `.sqrt()`, `.round()`, `.floor()`, `.ceil()`, `.ln()`, `.exp()`, `.powf()`, `.powi()`, `.max(y)`, `.min(y)`, `.clamp(lo, hi)`.
- Tidak mendukung `struct`, `enum`, `impl`, `trait`, `async fn`, `loop {}`, `unsafe`, atau macro `println!`. Gunakan `ctx.set("key", val)` / `ctx.get("key", default)` untuk state lintas candle.
- `ctx.is_flat()`, `ctx.is_long()`, `ctx.is_short()`, dan `ctx.crossover_*()` mengembalikan `f64` (`> 0.0` berarti benar, `== 0.0` berarti salah).

### Kontrak Method `ctx` (Identik Python & Rust)

- **OHLCV & Index**: `close()`, `open()`, `high()`, `low()`, `volume()`, `hlc3()`, `hl2()`, `ohlc4()`, `bar_index()`, `time()`, `close_at(off)`, `open_at(off)`, `high_at(off)`, `low_at(off)`, `volume_at(off)`
- **Moving Average**: `sma(p)`, `prev_sma(p)`, `sma_at(p, off)`, `ema(p)`, `prev_ema(p)`, `ema_at(p, off)`, `wma(p)`, `rma(p)`, `hma(p)`, `dema(p)`, `tema(p)`, `vwma(p)`
- **Volume & Oscillator**: `vwap([p])` (`0`/kosong = session UTC, `N >= 1` = rolling `N` bar), `volume_sma(p)`, `obv()`, `mfi(p)`, `rsi(p)`, `prev_rsi(p)`, `rsi_at(p, off)`, `stoch_k(k[, smooth])`, `stoch_d(k[, smooth, d])`, `cci(p)`, `roc(p)`, `mom(p)`, `willr(p)`, `macd(f, s, sig)`, `macd_signal(f, s, sig)`, `macd_hist(f, s, sig)`
- **Volatilitas, Kanal & Tren**: `atr(p)`, `atr_at(p, off)`, `stdev(p)`, `highest(p)`, `highest_at(p, off)`, `lowest(p)`, `lowest_at(p, off)`, `bb_mid(p)`, `bb_upper(p, mult)`, `bb_lower(p, mult)`, `donchian_upper(p)`, `donchian_lower(p)`, `donchian_mid(p)`, `keltner_upper(p, mult)`, `keltner_lower(p, mult)`, `supertrend(p, mult)`, `supertrend_dir(p, mult)`, `adx(p)`, `plus_di(p)`, `minus_di(p)`
- **Cross & Math**: `crossover_ema(f, s)`, `crossunder_ema(f, s)`, `crossover_sma(f, s)`, `crossunder_sma(f, s)`, `crossover(a, b, prev_a, prev_b)`, `crossunder(a, b, prev_a, prev_b)`, `abs(x)`, `max(a, b)`, `min(a, b)`
- **State Posisi, Akun & Memori**: `position()`, `is_flat()`, `is_long()`, `is_short()`, `entry_price()`, `bars_in_trade()`, `pnl_pct()`, `equity()`, `cash()`, `set("key", val)`, `get("key"[, default])`
- **Aksi Sinyal**: `enter_long()`, `exit_long()`, `enter_short()`, `exit_short()`, `close_all()`
- **Catatan Periode**: Semua method indikator berperiode (`sma`, `ema`, `rsi`, `atr`, `adx`, `mfi`, `supertrend`, dll. — kecuali `vwap(0)`) mewajibkan periode `>= 1`.

### Aturan Exit, TP/SL & Reversal Posisi

- **Manajemen Exit & TP/SL Dinamis di Dalam Strategi**:
  1. **Di Dalam Kode Strategi (`ctx.pnl_pct()` / ATR / Trailing / Signal Exit)**: Di UI Strategy Builder, `tp_pct` dan `sl_pct` dikirim `0` secara dinamis sehingga seluruh exit, take-profit, stop-loss, breakeven, maupun trailing wajib dikelola langsung di dalam kode (`ctx.pnl_pct()`, ATR stop, atau invalidasi indikator via `ctx.exit_long()` / `ctx.exit_short()` + `return;`).
  2. **API Payload (`tp_pct`, `sl_pct`)**: Jika endpoint `/backtest` dipanggil langsung lewat API dengan `tp_pct > 0` atau `sl_pct > 0`, engine memeriksa high/low tiap candle (SL diprioritaskan lebih dulu jika keduanya tersentuh di bar yang sama, dan re-entry pada bar yang sama diblokir).
- **Reversal (`exit_long` + `enter_short` atau sebaliknya di bar yang sama)**: Engine menutup posisi lama dengan `reason = "Signal"`, mencatat transaksi lengkap di Daftar Transaksi, dan memunculkan penanda penutupan (`Close Long` / `Close Short`) bersama panah entry baru (`Short` / `Long`) pada chart.
- **Anti Double-Entry & Resolusi Konflik Bar**: Engine menolak sinyal kontradiktif (`enter_long()` + `enter_short()` bersamaan di satu bar), memprioritaskan `exit_*` jika bertabrakan dengan entry arah yang sama pada satu bar, menduplikasi-bersih timestamp candle, dan memblokir re-entry di bar yang sama setelah intrabar TP/SL terpicu. Untuk menghindari entry berulang setelah TP/SL, gunakan kondisi crossover (`vwap_prev <= sig_prev && vwap_now > sig_now`) alih-alih kondisi level statis.
- **Anti Look-Ahead pada Trailing/Breakeven SL & Anti Filter-Starvation**:
  - Evaluasi exit (`close <= sl` / `close >= tp`) **sebelum** memperbarui level breakeven/trailing menggunakan `high()`/`low()` bar berjalan agar tidak terjadi bias urutan intrabar pada bar yang sama (`bars_in_trade() >= 1`).
  - Gunakan **2–4 kondisi ortogonal lintas kategori** alih-alih menumpuk `6–8` kondisi `AND` ketat pada bar yang sama agar sampel transaksi pada periode uji (`1`–`5` tahun) tetap signifikan secara statistik.

---

## Jalur 2 — Webhook (`POST https://quentrade.com/api/v1/signal_bots/webhooks`)

### Mode A: Sinyal Kustom (disarankan untuk TradingView `Any alert() function call` via `alert()` dan bot eksternal)

```json
{
  "bot_id": "BOT_ID",
  "secret": "BOT_SECRET",
  "action": "entry_long",
  "pair": "{{ticker}}",
  "market_type": "futures",
  "quote_amount": 10,
  "order_type": "market",
  "leverage": 3
}
```

| Field | Aturan |
| --- | --- |
| bot_id | UUID Signal Bot (disarankan agar routing deterministik) |
| secret | Webhook secret bot dari env / input (tidak pernah di-commit ke git/log) |
| action | `entry_long`, `exit_long`, `entry_short`, `exit_short` |
| pair | `BTC/USDT` atau `{{ticker}}` di TradingView |
| market_type | `spot` atau `futures`. Spot tidak bisa short dan mengabaikan leverage |
| quote_amount | Wajib pada `entry_*`; jangan dikirim saat `exit_*` |
| order_type | `market` atau `limit` |
| price | Wajib jika `order_type = "limit"`; hapus pada `market` |
| leverage | Khusus `futures`, 1 sampai 125 |

### Mode B: Strategi TradingView

```json
{
  "bot_id": "BOT_ID",
  "secret": "BOT_SECRET",
  "action": "{{strategy.order.action}}",
  "pair": "{{ticker}}",
  "order_id": "{{strategy.order.id}}"
}
```

`action` bernilai `buy` / `sell`, ukuran posisi & leverage mengikuti konfigurasi dashboard (tanpa `quote_amount`).

## Aturan Pengiriman & Uji Aman

- Secret dan `bot_id` dibaca dari environment variable (eksternal) atau input TradingView yang tidak dipublikasikan.
- Mode default eksternal adalah dry-run (`QUENTRADE_LIVE=1` untuk live).
- Satu ID sinyal (`pair + action + bar_close_time`) hanya dikirim sekali; jangan auto-retry saat timeout HTTP.
- Rate limit server: maksimal 30 request/menit per bot. Pasang SL pengaman di dashboard.
- Urutan uji: Dry-run -> Spot nominal minimum -> Uji exit/pair salah/paused -> Futures leverage rendah.
