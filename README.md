# Quentrade Quant Skills

[![English](https://img.shields.io/badge/Lang-English-00ff88?style=flat-square&labelColor=0a0a0a)](./README.md)
[![Bahasa Indonesia](https://img.shields.io/badge/Lang-Bahasa%20Indonesia-1f2937?style=flat-square&labelColor=0a0a0a)](./README.id.md)

[![npm](https://img.shields.io/npm/v/quentrade-quant-rust?style=for-the-badge&logo=npm&label=npm&color=00ff88&labelColor=0a0a0a)](https://www.npmjs.com/package/quentrade-quant-rust)
[![Release](https://img.shields.io/github/v/release/quentradetrading/quentrade-quant-skills?style=for-the-badge&logo=github&label=release&color=00d4ff&labelColor=0a0a0a)](https://github.com/quentradetrading/quentrade-quant-skills/releases)
[![License](https://img.shields.io/badge/license-MIT-blue?style=for-the-badge&labelColor=0a0a0a)](./LICENSE)
[![Node](https://img.shields.io/badge/node-%3E%3D18-339933?style=for-the-badge&logo=nodedotjs&logoColor=white&labelColor=0a0a0a)](https://nodejs.org/)

![Rust](https://img.shields.io/badge/Rust-Native%20DSL-000000?style=flat-square&logo=rust&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.11%20AST-3776AB?style=flat-square&logo=python&logoColor=white)
![Pine Script](https://img.shields.io/badge/Pine%20Script-v6%20Webhook-131722?style=flat-square&logo=tradingview&logoColor=white)
![Indicators](https://img.shields.io/badge/Catalog-65%20Indicators%20%7C%205%20Strategies%20%7C%2055%2B%20ctx-00d4ff?style=flat-square)
![Webhook](https://img.shields.io/badge/Webhook-Dry--Run%20Default-10b981?style=flat-square)

Quantitative-research-grade Agent Skills for crypto trading, fully integrated with the **Quentrade Signal Bot Strategy Builder (`?view=Signal+Bot`)** and **TradingView Webhooks**. These skills enforce a disciplined quantitative workflow across AI coding agents: **Hypothesis -> Data -> Costs -> Risk -> Validation -> Execution**.

[![Skill Packages](https://img.shields.io/badge/Skill_Packages-0a0a0a?style=for-the-badge&logo=codepen&logoColor=00ff88)](#skill-packages)
[![Install & Update](https://img.shields.io/badge/Install_%26_Update-0a0a0a?style=for-the-badge&logo=gnubash&logoColor=00d4ff)](#installation--update-rich-interactive-terminal)
[![AI Agents & CLI](https://img.shields.io/badge/AI_Agents_%26_CLI-0a0a0a?style=for-the-badge&logo=terminal&logoColor=00ff88)](#installation-paths--cli-flags)
[![Prompt Examples](https://img.shields.io/badge/Prompts-0a0a0a?style=for-the-badge&logo=openai&logoColor=00d4ff)](#usage-examples)
[![Quentrade Integration](https://img.shields.io/badge/Integration-0a0a0a?style=for-the-badge&logo=lightning&logoColor=00ff88)](#quentrade-integration)
[![Releases](https://img.shields.io/badge/Releases-0a0a0a?style=for-the-badge&logo=githubactions&logoColor=00d4ff)](#development--automated-releases)

---

## Quant Workflow

```mermaid
flowchart LR
    classDef proto fill:#0d1117,stroke:#00d4ff,color:#e6edf3,stroke-width:1.5px
    classDef build fill:#0d1117,stroke:#00ff88,color:#e6edf3,stroke-width:1.5px
    classDef gate fill:#161b22,stroke:#f59e0b,color:#f0f6fc,stroke-width:1.5px
    classDef live fill:#052e16,stroke:#00ff88,color:#ffffff,stroke-width:2px

    H["1. Hypothesis & Costs (bps)"]:::proto
    D["2. Data (OHLCV / Book / Funding)"]:::proto
    S["3. Strategy + Risk (Py / Rust / Pine)"]:::build
    B["4. Backtest (Builder 7d-5y / WF + DSR)"]:::gate
    X["5. Dry-Run -> Live Signal Bot"]:::live

    H --> D --> S --> B
    B -- "Reject" --> H
    B -- "Pass" --> X
```

---

## Skill Packages

| Package | Runtime | Core Capabilities |
| :--- | :--- | :--- |
| [**`quentrade-quant-rust`**](./packages/quentrade-quant-rust) | `fn on_bar(ctx)` | Native Rust DSL (`55+ ctx.*`, `pnl_pct`, `set`/`get`), order flow, risk gate, `quant-core` |
| [**`quentrade-quant-python`**](./packages/quentrade-quant-python) | `def on_bar(ctx)` | Python 3.11 AST (`55+ ctx.*`), `orderflow.py`, `quant_research.py`, `derivatives_feed.py`, webhook client |
| [**`quentrade-quant-pine-script`**](./packages/quentrade-quant-pine-script) | `//@version=6` | Non-repainting strategies (`barstate.isconfirmed`), HTF delta proxy, `f_qt_msg` webhook alerts |
| [**`quentrade-quant-backtesting`**](./packages/quentrade-quant-backtesting) | Walk-Forward | One-command strategy backtest with funding & liquidation (`backtest.py`), conservative simulator (`engine.py`), PSR, DSR, Sortino, Calmar, Quarter-Kelly, bootstrap (`validate.py`) |

All bundled examples and catalogs are indexed automatically:

- [`core/indicator-catalog.md`](./core/indicator-catalog.md): **65 indicator families** implemented 1:1 across Python, Rust, and Pine Script v6.
- [`core/strategy-catalog.md`](./core/strategy-catalog.md): **5 multi-indicator strategies** (regime + level + trigger + SL/TP/trailing/time stops) across all three languages — see [`strategy/README.md`](./strategy/README.md).
- [`core/quant-multi-asset.md`](./core/quant-multi-asset.md): guide for statistical arbitrage, funding/basis carry, cross-sectional volatility targeting, and `RiskGuard` (`quant_research.py` & `derivatives_feed.py` in the Python skill).

---

## Installation & Update (Rich Interactive Terminal)

### Fastest & Always Latest (`curl | bash` — Recommended)

```bash
curl -fsSL https://quentrade.com/quant-skill/latest/install | bash
```

The interactive terminal wizard walks you through step by step (using `↑`/`↓`, `Space`, or number keys):

1. **Choose Skill Package**:
   - `QUENTRADE QUANT ALL SKILL` *(Pine Script + Rust + Python + Backtesting)*
   - `QUENTRADE QUANT PINE SKILL` *(TradingView Pine v6 + Webhook)*
   - `QUENTRADE QUANT RUST SKILL` *(Native Rust DSL + `quant-core`)*
   - `QUENTRADE QUANT PYTHON SKILL` *(Python AST + `orderflow` + multi-asset)*
   - `QUENTRADE QUANT BACKTESTING SKILL` *(Walk-Forward + PSR/DSR/Bootstrap)*
2. **Choose Target AI Agents** *(multi-select)*:
   - `Claude Code` (`~/.claude/skills`)
   - `OpenAI Codex` (`~/.agents/skills`)
   - `Antigravity` (`~/.gemini/config/skills`)
   - `Cursor` (`~/.cursor/skills`)
   - `OpenCode` (`~/.config/opencode/skills`)
   - `Hermes` (`~/.hermes/skills`)
   - `Local Project` (`./.agents/skills` & `./.claude/skills`)

To **update all currently installed skills to the latest version** anytime from your terminal:

```bash
curl -fsSL https://quentrade.com/quant-skill/latest/install | bash -s -- --update
# or simply run anywhere:
quentrade-skill update
```

### From npm Registry (Interactive Wizard / CLI)

`npm install -g` will not blindly spray files into every agent folder without your consent. After installing a package, run its CLI command to launch the interactive selector:

```bash
npm install -g quentrade-quant-rust
quentrade-quant-rust            # opens interactive skill (ALL / PINE / RUST / PYTHON) & agent wizard
quentrade-quant-rust update     # updates installed skills to @latest from npm registry
```

Or run directly without global installation via `npx`:

```bash
npx quentrade-quant-rust
```

> [!NOTE]
> For non-interactive automation (CI/Docker), pass explicit flags such as `install --agent antigravity,claude` or `curl ... | bash -s -- --skill all --agent codex,antigravity`.

### From GitHub Packages (`@quentradetrading`)

```bash
npm install -g \
  @quentradetrading/quentrade-quant-rust \
  --registry=https://npm.pkg.github.com
quentrade-quant-rust
```

### From Local Source / GitHub Clone

```bash
git clone https://github.com/quentradetrading/quentrade-quant-skills.git
cd quentrade-quant-skills
bash install.sh --source-dir .
```

---

## Installation Paths & CLI Flags

For non-interactive usage and scripting:

| AI Agent | `--agent` Flag | Global Skill Directory | Auto-Detect & Project Scope |
| :--- | :--- | :--- | :--- |
| Claude Code | `claude` | `~/.claude/skills` | Detects `~/.claude` · `--project`: `./.claude/skills` |
| OpenAI Codex | `codex` | `~/.agents/skills` | Detects `~/.codex` · `--project`: `./.agents/skills` |
| Cursor | `cursor` | `~/.cursor/skills` | Detects `~/.cursor` · `--project`: `./.agents/skills` |
| OpenCode | `opencode` | `~/.config/opencode/skills` | Detects `~/.config/opencode` · `--project`: `./.agents/skills` |
| Google Antigravity | `antigravity` | `~/.gemini/config/skills` | Detects `~/.gemini` · `--project`: `./.agents/skills` |
| Hermes | `hermes` | `~/.hermes/skills` | Detects `~/.hermes` · `--project`: `./.agents/skills` |

```bash
quentrade-quant-rust install --agent antigravity,cursor   # Install to specific agents
quentrade-quant-rust install --agent all                  # Install to all supported agents
quentrade-quant-rust install --project                    # Install to ./.claude/skills & ./.agents/skills
quentrade-quant-rust update                               # Update all installed Quentrade skills (@latest)
quentrade-quant-rust install --dry-run                    # Simulate without writing files
quentrade-quant-rust install --force                      # Overwrite existing non-marker folders
quentrade-quant-rust status                               # Check installation status & versions
quentrade-quant-rust uninstall                            # Remove skill before npm uninstall -g
```

> [!TIP]
> Run `<skill-name> update` (or `quentrade-skill update`) to refresh installed skills, and run `uninstall` prior to `npm uninstall -g`.

---

## Usage Examples

Start a new session with your AI coding agent and invoke the target skill:

```text
Use quentrade-quant-rust: build a Native Rust DSL strategy (?view=Signal+Bot) using Rolling VWAP + Supertrend with explicit TP/SL via ctx.pnl_pct().
```

```text
Use quentrade-quant-python: build a Python Signal Bot IDE strategy (?view=Signal+Bot) combining ATR breakout and MFI momentum.
```

```text
Use quentrade-quant-pine-script: create a BTCUSDT 15m breakout strategy with a 4H trend filter and Quentrade webhook alerts.
```

```text
Use quentrade-quant-backtesting: audit trades.csv across 40 parameter trials (Deflated Sharpe + 2x slippage stress test).
```

---

## Methodology & Exchange Coverage

- **Microstructure & Order Flow**: Volume Delta, Cumulative Volume Delta (CVD), Absorption, Order Book Imbalance, Microprice, Order Flow Imbalance (OFI), Market Impact.
- **Market Context & Risk**: Multi-Timeframe (HTF) Regime Filtering, Funding Rate & Open Interest, Options Gamma Exposure (GEX), Avellaneda-Stoikov Market Making, Fee Modeling, Position Sizing, Risk Guard.
- **Statistical Validation**: Walk-Forward Analysis, Probabilistic Sharpe Ratio (PSR), Deflated Sharpe Ratio (DSR), Sortino/Calmar/Quarter-Kelly, Block Bootstrap MDD.

### Supported Exchanges (in `core/exchanges.json`)

| Exchange | Markets | Exchange | Markets | Exchange | Markets |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Binance** | Spot, Futures | **Bybit** | Spot, Futures | **Indodax** | Spot |
| **OKX** | Spot, Futures | **MEXC** | Spot, Futures | **Tokocrypto** | Spot |
| **Bitget** | Spot, Futures | **Gate.io** | Spot, Futures | **Bittime** | Spot |
| **KuCoin** | Spot, Futures | **Bitunix** | Futures | **+4 more** | 15 total supported |

To update exchange metadata, edit [`core/exchanges.json`](./core/exchanges.json) and run `npm run sync`.

---

## Quentrade Integration

- **Signal Bot Strategy Builder IDE**: `?view=Signal+Bot` (`POST /api/v1/bots/signal/strategies/{validate,backtest}`) — backtests use period lookbacks (`period_days`: `7d`, `1m`, `3m`, `6m`, `1y`, `2y`, `5y` based on plan) across `Spot` (`allow_short: false`) and `Futures` (`allow_short: true`).
- **Webhook Endpoint**: `https://quentrade.com/api/v1/signal_bots/webhooks`
- **Full Contract Reference**: [`core/quentrade-integration.md`](./core/quentrade-integration.md)
- **Execution Safety**: All webhook clients and templates default to `dry-run` before explicit live activation.

---

## Development & Automated Releases

```text
quentrade-quant-skills/
├── .github/workflows/publish-npm.yml  # Auto sync, test, version bump, publish npm + GitHub Packages + Release
├── install.sh                         # Rich interactive curl-bash installer & updater (https://quentrade.com/quant-skill/latest/install)
├── core/                              # Shared core (installer, wizard, exchanges, protocol, catalogs & references)
├── indicator/                         # 65 indicators across python/, rust/, pine-script/ bundled into skills
├── strategy/                          # 5 multi-indicator + risk management templates across python/, rust/, pine-script/
├── packages/                          # 4 standalone npm packages (package-specific files in packages/<name>/skill/)
├── scripts/                           # sync.js to bundle core/, indicator/, & strategy/ and regenerate catalogs
└── test/                              # Automated JS installer tests & Python quantitative module tests
```

Edit shared files in `core/` or add new indicators/strategies under `indicator/{python,rust,pine-script}/` and `strategy/{python,rust,pine-script}/`, then sync and verify locally:

```bash
npm run sync
npm test
cargo test --manifest-path packages/quentrade-quant-rust/skill/assets/quant-core/Cargo.toml
```

### Auto-Publish Flow (npm, GitHub Packages & GitHub Releases)

Every `git push` to `main` touching `core/**`, `indicator/**`, `strategy/**`, `packages/**`, `install.sh`, or `scripts/**` automatically runs [`.github/workflows/publish-npm.yml`](./.github/workflows/publish-npm.yml):

1. Executes `node scripts/sync.js` & `npm test`.
2. Automatically increments the patch version (e.g., `0.1.9 -> 0.1.10`) if the local version already exists on npm.
3. Publishes updated packages to **npm Registry** (`quentrade-quant-*`) and scoped **GitHub Packages** (`@quentradetrading/quentrade-quant-*`).
4. Commits `[skip ci]` version bumps back to `main` and creates a **GitHub Release** (`v<version>`) with release notes.

---

## Limitations & Risk Warning

- Per-exchange historical data adapters are not bundled as turnkey bots; skills guide agents on building them according to exchange specifications.
- Endpoints listed in [`core/exchanges.json`](./core/exchanges.json) are documented with verification status rather than live-polled continuously.
- Pine Script templates have not been compiled inside TradingView's proprietary compiler in CI.
- Example webhook clients default to `dry-run` and require explicit credentials for live testing.
- Bundled indicators and strategy templates are engineering references, not guaranteed profitable systems.

> [!WARNING]
> **Risk Warning**: Cryptocurrency trading — especially leveraged futures — carries high risk and can result in total loss of capital. This project is a software engineering toolkit, **not financial or investment advice**.

---

## License

Released under the [MIT License](./LICENSE) © 2026 **QUENTRADE TRADING**.
