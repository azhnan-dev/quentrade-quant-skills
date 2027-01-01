# Panduan Python Quentrade

## Jalur 1 — Signal Bot Strategy Builder (`?view=Signal+Bot`)

Drawer **Strategy Builder** di `/dashboard?view=Signal+Bot` menyediakan editor real-time Python/Rust (auto-detect dari syntax) dengan toolbar `Exchange`, `Pasar` (`Futures` / `Spot`), `Pair`, `Timeframe` (`5m`–`1d`), `Periode` (`7` hari, `1`/`3`/`6` bulan, `1`/`2`/`5` tahun sesuai plan; fallback `30` hari), `Modal ($)`, dan `Fee %`, lalu tombol **Backtest** (`Chart` / `Performance` / `Daftar Transaksi`) dan **Simpan** (TP/SL dikelola dinamis di dalam kode strategi, bukan di toolbar).

Gunakan template ini saat pengguna ingin langsung copy-paste, validasi real-time, dan backtest di Strategy Builder Quentrade:

```python
import math

TP_PCT = 2.5
SL_PCT = 1.2


def _rolling_vwap(ctx, length, shift=0):
    pv = 0.0
    vv = 0.0
    for i in range(length):
        off = i + shift
        hlc3 = (ctx.high_at(off) + ctx.low_at(off) + ctx.close_at(off)) / 3.0
        vol = ctx.volume_at(off)
        pv += hlc3 * vol
        vv += vol
    return ctx.close_at(shift) if vv <= 1e-9 else pv / vv


def on_bar(ctx):
    if ctx.bar_index() < 25:
        return

    # Exit, TP, dan SL dikelola dinamis di dalam kode strategi
    if ctx.is_long() and (ctx.pnl_pct() >= TP_PCT or ctx.pnl_pct() <= -SL_PCT):
        ctx.exit_long()
        return
    if ctx.is_short() and (ctx.pnl_pct() >= TP_PCT or ctx.pnl_pct() <= -SL_PCT):
        ctx.exit_short()
        return

    vwap_now = _rolling_vwap(ctx, 14, 0)
    rsi = ctx.rsi(14)

    if ctx.crossover_ema(9, 21) and ctx.close() > vwap_now and rsi < 70.0:
        if ctx.is_short():
            ctx.exit_short()
        if not ctx.is_long():
            ctx.enter_long()
    elif ctx.crossunder_ema(9, 21) and ctx.close() < vwap_now and rsi > 30.0:
        if ctx.is_long():
            ctx.exit_long()
        if not ctx.is_short():
            ctx.enter_short()
```

Aturan & kompatibilitas UI Strategy Builder:

- **Sesuaikan warm-up dengan `Periode` & `Timeframe`**: Jumlah bar tergantung `period_days` (`7d`–`5y`) dan `Timeframe`. Gunakan periode **1–5 tahun (`365`–`1825` hari)** pada `15m`/`1h`/`4h` untuk uji statistik yang memadai, dan jaga warm-up `<= 40–60` bar bila pengguna memakai periode pendek (`7d`/`30d`).
- **Anti Look-Ahead pada Trailing/Breakeven SL & Filter**: Evaluasi `c <= sl or c >= tp` lebih dulu memakai `sl` dari bar sebelumnya sebelum memperketat BE/trailing dari `high()`/`low()` bar berjalan (`bars_in_trade() >= 1`). Hindari menumpuk >4 syarat `AND` ketat pada bar yang sama agar tidak menyebabkan *filter starvation* (hanya segelintir trade per bulan).
- **Pasar `Spot` vs `Futures`**: Pada `Spot`, `allow_short = false` — pastikan tetap ada kondisi `ctx.exit_long()` (bukan hanya short reversal), dan jangan mengandalkan short untuk menutup long.
- **Sandbox AST**: Hanya mengizinkan stdlib `math`, `statistics`, `collections`, `dataclasses`, `typing`, `itertools`, `functools`, helper `def`, `@dataclass`, `for`/`while`, serta `ctx.set`/`ctx.get`. Setiap strategi **wajib** memanggil minimal satu `ctx.enter_long()` atau `ctx.enter_short()`. Dilarang modul I/O/jaringan (`os`, `sys`, `pandas`, `requests`), `async def`, `with`, `open()`, `print()`, `eval()`, atau dunder attributes. Cek daftar method `ctx.*` lengkap di `references/quentrade-integration.md`.

## Jalur 2 — Pipeline Riset & Webhook Eksternal

```text
collector -> penyimpanan (parquet/DB) -> fitur -> label/sinyal -> backtest -> validasi -> dry-run -> live
```

- Simpan timestamp exchange dan terima (semua UTC).
- Resample dengan `label` dan `closed` yang jelas; `merge_asof(direction="backward")` memakai `close_time` untuk HTF.
- Rolling statistik wajib `x.shift(1).rolling(n)` agar tidak look-ahead.
- Jalankan `scripts/quentrade_client.py` dalam mode dry-run (`QUENTRADE_LIVE=1` hanya saat live eksplisit).

### Dry-run strategi dengan batas risiko

`scripts/risk_runner.py` menjalankan strategi `on_bar(ctx)` apa adanya, menyaring setiap entry lewat `RiskGuard`, lalu membuat payload lewat `QuentradeClient` dalam mode dry-run. Tidak butuh kredensial atau jaringan, dan `QUENTRADE_LIVE` diabaikan.

```bash
python3 scripts/risk_runner.py --strategy all --demo
python3 scripts/risk_runner.py --strategy Trend-breakout-atr --csv btc_15m.csv --pair BTC/USDT --verbose
```

- CSV berisi `time` (waktu buka candle, epoch UTC), `open`, `high`, `low`, `close`, `volume`. `--demo` memakai candle sintetis: hanya mengecek alur, bukan bukti performa.
- Rugi harian (default 3%) mengunci entry baru sampai hari UTC berikutnya, walau ekuitas pulih. Drawdown (default 12%) mengunci sampai guard dibuat ulang. Exit tidak pernah ditahan, dan posisi terbuka **tidak** ditutup paksa.
- Ekuitas dinilai saat bar tutup, jadi rugi bisa melewati batas sebelum terdeteksi. Pasang SL pengaman di dashboard untuk akun nyata.
- Status guard dan ID sinyal hanya ada di memori. Simpan keduanya ke disk sebelum membuat runner live, agar restart tidak menghapus kunci rugi harian.
