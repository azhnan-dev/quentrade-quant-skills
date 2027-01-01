# Quentrade Quant Skills

[![English](https://img.shields.io/badge/Lang-English-1f2937?style=flat-square&labelColor=0a0a0a)](./README.md)
[![Bahasa Indonesia](https://img.shields.io/badge/Lang-Bahasa%20Indonesia-00ff88?style=flat-square&labelColor=0a0a0a)](./README.id.md)

[![npm](https://img.shields.io/npm/v/quentrade-quant-rust?style=for-the-badge&logo=npm&label=npm&color=00ff88&labelColor=0a0a0a)](https://www.npmjs.com/package/quentrade-quant-rust)
[![Release](https://img.shields.io/github/v/release/quentradetrading/quentrade-quant-skills?style=for-the-badge&logo=github&label=release&color=00d4ff&labelColor=0a0a0a)](https://github.com/quentradetrading/quentrade-quant-skills/releases)
[![License](https://img.shields.io/badge/license-MIT-blue?style=for-the-badge&labelColor=0a0a0a)](./LICENSE)
[![Node](https://img.shields.io/badge/node-%3E%3D18-339933?style=for-the-badge&logo=nodedotjs&logoColor=white&labelColor=0a0a0a)](https://nodejs.org/)

![Rust](https://img.shields.io/badge/Rust-Native%20DSL-000000?style=flat-square&logo=rust&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.11%20AST-3776AB?style=flat-square&logo=python&logoColor=white)
![Pine Script](https://img.shields.io/badge/Pine%20Script-v6%20Webhook-131722?style=flat-square&logo=tradingview&logoColor=white)
![Indicators](https://img.shields.io/badge/Katalog-65%20Indikator%20%7C%205%20Strategi%20%7C%2055%2B%20ctx-00d4ff?style=flat-square)
![Webhook](https://img.shields.io/badge/Webhook-Dry--Run%20Default-10b981?style=flat-square)

Agent Skills berstandar riset kuantitatif untuk trading kripto yang terintegrasi penuh dengan **Quentrade Signal Bot Strategy Builder (`?view=Signal+Bot`)** maupun **TradingView Webhook**. Skill ini mengarahkan AI coding agent bekerja disiplin langkah demi langkah: **Hipotesis -> Data -> Biaya -> Risiko -> Validasi -> Eksekusi**.

[![Daftar Skill](https://img.shields.io/badge/Daftar_Skill-0a0a0a?style=for-the-badge&logo=codepen&logoColor=00ff88)](#daftar-skill)
[![Instalasi & Update](https://img.shields.io/badge/Instalasi_%26_Update-0a0a0a?style=for-the-badge&logo=gnubash&logoColor=00d4ff)](#instalasi--update-rich-interactive-terminal)
[![AI Agents & CLI](https://img.shields.io/badge/AI_Agents_%26_CLI-0a0a0a?style=for-the-badge&logo=terminal&logoColor=00ff88)](#lokasi-pemasangan--cli-flags)
[![Contoh Prompt](https://img.shields.io/badge/Contoh_Prompt-0a0a0a?style=for-the-badge&logo=openai&logoColor=00d4ff)](#cara-memakai)
[![Integrasi Quentrade](https://img.shields.io/badge/Integrasi-0a0a0a?style=for-the-badge&logo=lightning&logoColor=00ff88)](#integrasi-quentrade)
[![Rilis & Otomasi](https://img.shields.io/badge/Rilis_%26_Otomasi-0a0a0a?style=for-the-badge&logo=githubactions&logoColor=00d4ff)](#pengembangan--otomatis-rilis)

---

## Quant Workflow

```mermaid
flowchart LR
    classDef proto fill:#0d1117,stroke:#00d4ff,color:#e6edf3,stroke-width:1.5px
    classDef build fill:#0d1117,stroke:#00ff88,color:#e6edf3,stroke-width:1.5px
    classDef gate fill:#161b22,stroke:#f59e0b,color:#f0f6fc,stroke-width:1.5px
    classDef live fill:#052e16,stroke:#00ff88,color:#ffffff,stroke-width:2px

    H["1. Hipotesis & Biaya (bps)"]:::proto
    D["2. Data (OHLCV / Book / Funding)"]:::proto
    S["3. Strategi + Risk (Py / Rust / Pine)"]:::build
    B["4. Backtest (Builder 7h-5t / WF + DSR)"]:::gate
    X["5. Dry-Run -> Live Signal Bot"]:::live

    H --> D --> S --> B
    B -- "Tolak" --> H
    B -- "Lolos" --> X
```

---

## Daftar Skill

| Paket | Runtime | Kemampuan Utama |
| :--- | :--- | :--- |
| [**`quentrade-quant-rust`**](./packages/quentrade-quant-rust) | `fn on_bar(ctx)` | Native Rust DSL (`55+ ctx.*`, `pnl_pct`, `set`/`get`), order flow, risk gate, `quant-core` |
| [**`quentrade-quant-python`**](./packages/quentrade-quant-python) | `def on_bar(ctx)` | Python 3.11 AST (`55+ ctx.*`), `orderflow.py`, `quant_research.py`, `derivatives_feed.py`, klien webhook |
| [**`quentrade-quant-pine-script`**](./packages/quentrade-quant-pine-script) | `//@version=6` | Strategi non-repaint (`barstate.isconfirmed`), filter HTF & delta proxy, alert webhook `f_qt_msg` |
| [**`quentrade-quant-backtesting`**](./packages/quentrade-quant-backtesting) | Walk-Forward | Backtest strategi satu perintah dengan funding & likuidasi (`backtest.py`), simulator konservatif (`engine.py`), PSR, DSR, Sortino, Calmar, Quarter-Kelly, bootstrap (`validate.py`) |

Seluruh koleksi contoh terindeks otomatis:

- [`core/indicator-catalog.md`](./core/indicator-catalog.md): **65 keluarga indikator** lintas Python, Rust, dan Pine Script v6.
- [`core/strategy-catalog.md`](./core/strategy-catalog.md): **5 strategi multi-indikator** (rezim + level + trigger + SL/TP/trailing/time stop) di tiga bahasa, lihat [`strategy/README.md`](./strategy/README.md).
- [`core/quant-multi-asset.md`](./core/quant-multi-asset.md): panduan stat-arb, funding/basis carry, volatility targeting, dan `RiskGuard` (modul `quant_research.py` & `derivatives_feed.py` di skill Python).

---

## Instalasi & Update (Rich Interactive Terminal)

### Cara Tercepat & Selalu Latest (`curl | bash` — Direkomendasikan)

```bash
curl -fsSL https://quentrade.com/quant-skill/latest/install | bash
```

Installer interaktif akan menampilkan wizard terminal dengan pilihan langkah demi langkah (menggunakan tombol panah `↑`/`↓`, `Space`, atau angka):

1. **Pilih Paket Skill**:
   - `QUENTRADE QUANT ALL SKILL` *(Pine Script + Rust + Python + Backtesting)*
   - `QUENTRADE QUANT PINE SKILL` *(TradingView Pine v6 + Webhook)*
   - `QUENTRADE QUANT RUST SKILL` *(Native Rust DSL + `quant-core`)*
   - `QUENTRADE QUANT PYTHON SKILL` *(Python AST + `orderflow` + multi-asset)*
   - `QUENTRADE QUANT BACKTESTING SKILL` *(Walk-Forward + PSR/DSR/Bootstrap)*
2. **Pilih Target AI Agent** *(multi-select)*:
   - `Claude Code` (`~/.claude/skills`)
   - `OpenAI Codex` (`~/.agents/skills`)
   - `Antigravity` (`~/.gemini/config/skills`)
   - `Cursor` (`~/.cursor/skills`)
   - `OpenCode` (`~/.config/opencode/skills`)
   - `Hermes` (`~/.hermes/skills`)
   - `Project Lokal` (`./.agents/skills` & `./.claude/skills`)

Untuk **update seluruh skill yang sudah terpasang ke versi terbaru** kapan saja dari terminal:

```bash
curl -fsSL https://quentrade.com/quant-skill/latest/install | bash -s -- --update
# atau cukup jalankan langsung:
quentrade-skill update
```

### Dari npm Registry (Interactive Wizard / CLI)

`npm install -g` tidak lagi menyebar file ke semua folder agent secara otomatis tanpa izin. Setelah memasang paket, jalankan perintah CLI-nya untuk membuka wizard interaktif:

```bash
npm install -g quentrade-quant-rust
quentrade-quant-rust            # buka wizard pilih skill (ALL / PINE / RUST / PYTHON) + pilih agent
quentrade-quant-rust update     # update skill terpasang ke @latest dari npm registry
```

Atau pasang tanpa global install via `npx`:

```bash
npx quentrade-quant-rust
```

> [!NOTE]
> Jika ingin skrip non-interaktif (mis. CI/Docker), gunakan flag eksplisit seperti `install --agent antigravity,claude` atau `curl ... | bash -s -- --skill all --agent codex,antigravity`.

### Dari GitHub Packages (`@quentradetrading`)

```bash
npm install -g \
  @quentradetrading/quentrade-quant-rust \
  --registry=https://npm.pkg.github.com
quentrade-quant-rust
```

### Dari Source Lokal / Clone GitHub

```bash
git clone https://github.com/quentradetrading/quentrade-quant-skills.git
cd quentrade-quant-skills
bash install.sh --source-dir .
```

---

## Lokasi Pemasangan & CLI Flags

Untuk penggunaan non-interaktif atau otomasi:

| AI Agent | Flag `--agent` | Direktori Global Skill | Deteksi Otomatis & Cakupan Proyek |
| :--- | :--- | :--- | :--- |
| Claude Code | `claude` | `~/.claude/skills` | Deteksi `~/.claude` · `--project`: `./.claude/skills` |
| OpenAI Codex | `codex` | `~/.agents/skills` | Deteksi `~/.codex` · `--project`: `./.agents/skills` |
| Cursor | `cursor` | `~/.cursor/skills` | Deteksi `~/.cursor` · `--project`: `./.agents/skills` |
| OpenCode | `opencode` | `~/.config/opencode/skills` | Deteksi `~/.config/opencode` · `--project`: `./.agents/skills` |
| Google Antigravity | `antigravity` | `~/.gemini/config/skills` | Deteksi `~/.gemini` · `--project`: `./.agents/skills` |
| Hermes | `hermes` | `~/.hermes/skills` | Deteksi `~/.hermes` · `--project`: `./.agents/skills` |

```bash
quentrade-quant-rust install --agent antigravity,cursor   # Pasang ke agent tertentu
quentrade-quant-rust install --agent all                  # Pasang ke semua agent yang didukung
quentrade-quant-rust install --project                    # Pasang ke .claude/skills & .agents/skills proyek
quentrade-quant-rust update                               # Update semua skill Quentrade terpasang (@latest)
quentrade-quant-rust install --dry-run                    # Simulasi tanpa menulis file
quentrade-quant-rust install --force                      # Timpa folder skill yang sudah ada
quentrade-quant-rust status                               # Cek status pemasangan & versi
quentrade-quant-rust uninstall                            # Hapus skill sebelum npm uninstall -g
```

> [!TIP]
> Selalu jalankan `<nama-skill> update` (atau `quentrade-skill update`) untuk memperbarui skill terpasang, dan jalankan `uninstall` sebelum `npm uninstall -g`.

---

## Cara Memakai

Buka sesi baru pada AI agent kamu, lalu panggil skill sesuai kebutuhan:

```text
Gunakan quentrade-quant-rust: buat strategi Native Rust DSL (?view=Signal+Bot) memakai Rolling VWAP + Supertrend dengan TP/SL eksplisit lewat ctx.pnl_pct().
```

```text
Gunakan quentrade-quant-python: buat strategi Python Signal Bot IDE (?view=Signal+Bot) berbasis ATR breakout dan momentum MFI.
```

```text
Gunakan quentrade-quant-pine-script: strategi breakout BTCUSDT 15m dengan filter 4H dan alert webhook Quentrade.
```

```text
Gunakan quentrade-quant-backtesting: audit hasil trades.csv ini dengan 40 percobaan parameter (Deflated Sharpe & stress test slippage 2x).
```

---

## Cakupan Metodologi & Exchange

- **Mikrostruktur & Order Flow**: Volume Delta, Cumulative Volume Delta (CVD), Absorption, Order Book Imbalance, Microprice, Order Flow Imbalance (OFI), Market Impact.
- **Konteks Pasar & Risk**: Multi-Timeframe (HTF) Regime Filtering, Funding Rate & Open Interest, Gamma Exposure Opsi, Market Making Avellaneda-Stoikov, Fee Modeling, Position Sizing, Risk Guard.
- **Validasi Statistik**: Walk-Forward Analysis, Probabilistic Sharpe Ratio (PSR), Deflated Sharpe Ratio (DSR), Sortino/Calmar/Quarter-Kelly, Block Bootstrap MDD.

### Exchange Terdaftar (di `core/exchanges.json`)

| Exchange | Market | Exchange | Market | Exchange | Market |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Binance** | Spot, Futures | **Bybit** | Spot, Futures | **Indodax** | Spot |
| **OKX** | Spot, Futures | **MEXC** | Spot, Futures | **Tokocrypto** | Spot |
| **Bitget** | Spot, Futures | **Gate.io** | Spot, Futures | **Bittime** | Spot |
| **KuCoin** | Spot, Futures | **Bitunix** | Futures | **+4 lainnya** | 15 total didukung |

Untuk memperbarui daftar exchange, edit [`core/exchanges.json`](./core/exchanges.json) lalu jalankan `npm run sync`.

---

## Integrasi Quentrade

- **Signal Bot Strategy Builder IDE**: `?view=Signal+Bot` (`POST /api/v1/bots/signal/strategies/{validate,backtest}`) — backtest memakai pilihan periode (`period_days`: `7h`, `1bln`, `3bln`, `6bln`, `1thn`, `2thn`, `5thn` sesuai plan) pada pasar `Spot` (`allow_short: false`) maupun `Futures` (`allow_short: true`).
- **Webhook Endpoint**: `https://quentrade.com/api/v1/signal_bots/webhooks`
- **Referensi Kontrak Lengkap**: [`core/quentrade-integration.md`](./core/quentrade-integration.md)
- **Keamanan Eksekusi**: Mode default seluruh klien pengirim & template webhook adalah `dry-run` sebelum diaktifkan ke eksekusi live.

---

## Pengembangan & Otomatis Rilis

```text
quentrade-quant-skills/
├── .github/workflows/publish-npm.yml  # Auto sync, test, bump version, publish npm + GitHub Packages + Release
├── install.sh                         # Rich interactive curl-bash installer & updater (https://quentrade.com/quant-skill/latest/install)
├── core/                              # Sumber bersama (installer, wizard, exchanges, protokol, katalog & referensi)
├── indicator/                         # 65 indikator di python/, rust/, pine-script/ yang dibundel ke skill
├── strategy/                          # 5 template strategi multi-indikator + manajemen risiko di python/, rust/, pine-script/
├── packages/                          # 4 paket npm berdiri sendiri (berkas spesifik di packages/<nama>/skill/)
├── scripts/                           # sync.js untuk menyinkronkan core/, indicator/ & strategy/ serta katalog otomatis
└── test/                              # Uji otomatis installer JS & modul kuantitatif Python
```

Edit berkas bersama di `core/` atau tambahkan indikator/strategi baru ke `indicator/{python,rust,pine-script}/` dan `strategy/{python,rust,pine-script}/`, lalu verifikasi secara lokal bila perlu:

```bash
npm run sync
npm test
cargo test --manifest-path packages/quentrade-quant-rust/skill/assets/quant-core/Cargo.toml
```

### Alur Auto-Update ke npm, GitHub Packages & GitHub Releases

Setiap `git push` ke branch `main` (pada `core/**`, `indicator/**`, `strategy/**`, `packages/**`, `install.sh`, atau `scripts/**`) otomatis memicu [`.github/workflows/publish-npm.yml`](./.github/workflows/publish-npm.yml):

1. Menjalankan `node scripts/sync.js` & `npm test`.
2. Jika `version` paket sudah ada di npm, workflow **otomatis menaikkan patch version** (misal `0.1.9 -> 0.1.10`).
3. Menerbitkan paket yang berubah ke **npm Registry** (`quentrade-quant-*`) dan cermin scoped **GitHub Packages** (`@quentradetrading/quentrade-quant-*`).
4. Melakukan commit `[skip ci]` pembaruan versi ke `main` dan membuat **GitHub Release** (`v<version>`) beserta catatan rilis otomatis.

---

## Batasan & Peringatan Risiko

- Data adapter per exchange tidak disertakan sebagai kode jadi; skill memandu agent membangunnya sesuai spesifikasi exchange.
- Endpoint di [`core/exchanges.json`](./core/exchanges.json) belum diuji lewat panggilan jaringan live (kolom `status` menunjukkan tingkat pemeriksaannya).
- Template Pine Script belum dikompilasi di TradingView.
- Klien webhook contoh belum diuji terhadap server live Quentrade.
- Contoh indikator & template bukan strategi yang menjamin keuntungan.

> [!WARNING]
> **Peringatan Risiko**: Trading kripto — terutama futures dengan leverage — dapat menghilangkan seluruh modal. Proyek ini adalah alat bantu rekayasa perangkat lunak, **bukan nasihat keuangan atau investasi**.

---

## Lisensi

Dirilis di bawah lisensi [MIT](./LICENSE) © 2026 **QUENTRADE TRADING**.
