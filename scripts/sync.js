'use strict';
// Menyalin core/ dan seluruh indicator/{python,rust,pine-script} ke setiap paket agar paket npm berdiri sendiri.
// Saat pengguna menambah ratusan indikator baru ke indicator/, jalankan `node scripts/sync.js` untuk mengindeks & membundel ulang.
// Gunakan `--check` di CI / npm test untuk memastikan semua paket dan katalog sinkron.
const fs = require('fs');
const path = require('path');

const root = path.resolve(__dirname, '..');
const check = process.argv.includes('--check');

const coreFiles = [
  ['core/installer.js', 'lib/installer.js'],
  ['core/wizard.js', 'lib/wizard.js'],
  ['core/cli.js', 'bin/cli.js'],
  ['core/postinstall.js', 'lib/postinstall.js'],
  ['LICENSE', 'LICENSE'],
  ...['quant-protocol.md', 'quant-multi-asset.md', 'orderflow.md', 'quentrade-integration.md', 'indicator-catalog.md', 'strategy-catalog.md', 'exchanges.json']
    .map((f) => [`core/${f}`, `skill/references/${f}`]),
];

const indicatorTargets = [
  { lang: 'python', ext: '.py', pkg: 'quentrade-quant-python', label: 'Python Signal Bot (`def on_bar(ctx):`)' },
  { lang: 'rust', ext: '.rs', pkg: 'quentrade-quant-rust', label: 'Rust Native DSL (`fn on_bar(ctx: &mut StrategyCtx)`)' },
  { lang: 'pine-script', ext: '.pine', pkg: 'quentrade-quant-pine-script', label: 'Pine Script v6 (`//@version=6` + Webhook)' },
];

const IGNORE_DIRS = new Set(['__pycache__', '.git', 'node_modules', 'target', '.venv', 'venv']);

function walkIndicatorFiles(baseDir, ext, relDir = '') {
  if (!fs.existsSync(baseDir)) return [];
  const entries = fs.readdirSync(baseDir, { withFileTypes: true }).sort((a, b) => a.name.localeCompare(b.name, 'en'));
  const results = [];
  for (const entry of entries) {
    if (entry.name.startsWith('.') || IGNORE_DIRS.has(entry.name)) continue;
    const abs = path.join(baseDir, entry.name);
    const rel = relDir ? `${relDir}/${entry.name}` : entry.name;
    if (entry.isDirectory()) {
      results.push(...walkIndicatorFiles(abs, ext, rel));
    } else if (entry.isFile() && entry.name.endsWith(ext)) {
      results.push({ abs, rel });
    }
  }
  return results;
}

function collectExistingFiles(dir, relDir = '') {
  if (!fs.existsSync(dir)) return [];
  const entries = fs.readdirSync(dir, { withFileTypes: true }).sort((a, b) => a.name.localeCompare(b.name, 'en'));
  const results = [];
  for (const entry of entries) {
    const abs = path.join(dir, entry.name);
    const rel = relDir ? `${relDir}/${entry.name}` : entry.name;
    if (entry.isDirectory()) {
      results.push(...collectExistingFiles(abs, rel));
    } else if (entry.isFile()) {
      results.push(rel);
    }
  }
  return results;
}

function titleFromStem(stem) {
  return stem
    .replace(/[-_]+/g, ' ')
    .replace(/([a-z])([A-Z])/g, '$1 $2')
    .replace(/\s+/g, ' ')
    .trim();
}

function extractSummary(lang, content, rel) {
  const lines = content.split(/\r?\n/).slice(0, 20);
  if (lang === 'python') {
    for (const raw of lines) {
      const line = raw.trim();
      if (!line) continue;
      if (line.startsWith('#')) {
        const text = line.replace(/^#+\s*/, '').trim();
        if (!text || /^Compatible with/i.test(text) || /^Webhook URL/i.test(text)) continue;
        return text.replace(/^Quentrade Signal Bot Strategy\s*[—-]\s*/i, '').trim();
      }
      if (line.startsWith('"""') || line.startsWith("'''")) {
        const doc = line.replace(/^("""|''')/, '').replace(/("""|''')$/, '').trim();
        if (doc) return doc;
      }
    }
  } else if (lang === 'rust') {
    for (const raw of lines) {
      const line = raw.trim();
      if (!line) continue;
      if (line.startsWith('//')) {
        const text = line.replace(/^\/\/[!\/]?\s*/, '').trim();
        if (!text || /^Compatible with/i.test(text)) continue;
        return text
          .replace(/^Quentrade Signal Bot Strategy\s*[—-]\s*/i, '')
          .replace(/\s*\([^)]*Native Rust DSL\)\s*$/i, '')
          .trim();
      }
    }
  } else if (lang === 'pine-script') {
    for (const raw of lines) {
      const line = raw.trim();
      const match = line.match(/^(?:strategy|indicator)\(\s*"([^"]+)"/);
      if (match) {
        return match[1].replace(/\s*\(Quentrade Webhook\)\s*$/i, '').trim();
      }
    }
    for (const raw of lines) {
      const line = raw.trim();
      if (line.startsWith('//')) {
        const text = line.replace(/^\/\/\s*/, '').trim();
        if (!text || /^@version/i.test(text) || /^Webhook URL/i.test(text) || /^TradingView Alert Condition/i.test(text)) continue;
        return text;
      }
    }
  }
  return titleFromStem(path.basename(rel, path.extname(rel)));
}

function inferCategory(slug, summary, rel) {
  const dirPart = path.dirname(rel);
  if (dirPart && dirPart !== '.') {
    return titleFromStem(dirPart.split('/').join(' / '));
  }
  const text = `${slug} ${summary}`.toLowerCase();
  if (/(advance-decline|breadth|adl|adr|market-breadth|regime)/.test(text)) return 'Breadth & Regime';
  if (/(seasonality|intraday|session|activity|calendar)/.test(text)) return 'Session & Seasonality';
  if (/(volatility|cones|atr|bollinger|keltner|squeeze|stddev)/.test(text)) return 'Volatility & Reversion';
  if (/(accumulation|distribution|obv|cvd|delta|ofi|flow|mfi|volume)/.test(text)) return 'Volume & Flow';
  if (/(high-low|breakout|channel|donchian|pivot|support|resistance|profile|vwap)/.test(text)) return 'Level & Breakout';
  if (/(alma|moving-average|ema|sma|aroon|supertrend|ichimoku|trend|macd|adx)/.test(text)) return 'Trend & MA';
  if (/(rsi|stoch|cci|roc|momentum|oscillator|williams)/.test(text)) return 'Momentum & Oscillator';
  return 'Quantitative Signal';
}

function sanitizeCell(value) {
  return String(value).replace(/\|/g, '/').replace(/\s+/g, ' ').trim();
}

function buildCollectionData(baseFolder) {
  const bySlug = new Map();
  const perLang = new Map();

  for (const cfg of indicatorTargets) {
    const srcDir = path.join(root, baseFolder, cfg.lang);
    const files = walkIndicatorFiles(srcDir, cfg.ext);
    perLang.set(cfg.lang, files);

    for (const file of files) {
      const noExt = file.rel.slice(0, -cfg.ext.length);
      const slug = noExt.toLowerCase();
      const content = fs.readFileSync(file.abs, 'utf8');
      const summary = extractSummary(cfg.lang, content, file.rel);
      const category = inferCategory(noExt, summary, file.rel);
      if (!bySlug.has(slug)) {
        bySlug.set(slug, {
          name: titleFromStem(path.basename(noExt)),
          category,
          summary,
          files: {},
        });
      }
      const item = bySlug.get(slug);
      if (summary && summary.length > item.summary.length) item.summary = summary;
      item.files[cfg.lang] = file.rel;
    }
  }

  const catalogEntries = [...bySlug.values()].sort((a, b) => a.name.localeCompare(b.name, 'en'));
  return { perLang, catalogEntries };
}

function renderCatalogMarkdown(catalogEntries) {
  const lines = [
    '# Katalog Indikator Quentrade',
    '',
    `Dokumen ini dibuat otomatis oleh \`scripts/sync.js\` dari \`indicator/{python,rust,pine-script}\` (${catalogEntries.length} keluarga indikator).`,
    '',
    '## Cara Menggunakan & Menggabungkan Indikator (Skala Ratusan Indikator)',
    '',
    '1. **Jangan memuat semua file sekaligus**: Pindai tabel di bawah terlebih dahulu berdasarkan **Kategori** dan **Ringkasan**, lalu pilih 2–4 indikator yang saling melengkapi.',
    '2. **Susun berlapis lintas kategori** (lihat `references/orderflow.md`):',
    '   - **Layer 1 — Izin Arah / Rezim**: maksimal 1 indikator dari `Trend & MA` atau `Breadth & Regime`.',
    '   - **Layer 2 — Lokasi / Level**: maksimal 1 indikator dari `Level & Breakout` atau `Session & Seasonality`.',
    '   - **Layer 3 — Pemicu / Filter**: 1–2 indikator dari `Volume & Flow`, `Volatility & Reversion`, atau `Momentum & Oscillator`.',
    '3. **Baca implementasi spesifiknya**: Buka file di `assets/indicators/<nama>` pada skill bahasa target agar rumus, batas sandbox (`def on_bar(ctx):` / `fn on_bar(ctx: &mut StrategyCtx)` / `//@version=6` + `f_qt_msg`), dan konvensi non-repaint sesuai standar Quentrade.',
    '4. **Uji ablasi (Ablation)**: Uji baseline vs kombinasi layer lewat backtest; buang indikator yang tidak meningkatkan ekspektasi out-of-sample bersih setelah fee dan slippage.',
    '',
    '## Daftar Indikator Tersedia',
    '',
    '| Indikator | Kategori | Ringkasan | File (`python` / `rust` / `pine`) |',
    '| --- | --- | --- | --- |',
  ];

  for (const item of catalogEntries) {
    const refs = ['python', 'rust', 'pine-script']
      .filter((l) => item.files[l])
      .map((l) => `\`${item.files[l]}\``)
      .join(', ');
    lines.push(
      `| ${sanitizeCell(item.name)} | ${sanitizeCell(item.category)} | ${sanitizeCell(item.summary)} | ${refs} |`
    );
  }
  lines.push('');
  return lines.join('\n');
}

function renderLangIndexMarkdown(cfg, files) {
  const lines = [
    `# Indeks Indikator — ${cfg.label}`,
    '',
    `Total ${files.length} file indikator siap pakai di direktori \`assets/indicators/\`. Baca tabel ini untuk memilih 2–4 file relevan sebelum membaca isi kodenya.`,
    '',
    '| File | Kategori | Ringkasan |',
    '| --- | --- | --- |',
  ];
  for (const file of files) {
    const noExt = file.rel.slice(0, -cfg.ext.length);
    const content = fs.readFileSync(file.abs, 'utf8');
    const summary = extractSummary(cfg.lang, content, file.rel);
    const category = inferCategory(noExt, summary, file.rel);
    lines.push(`| \`${file.rel}\` | ${sanitizeCell(category)} | ${sanitizeCell(summary)} |`);
  }
  lines.push('');
  return lines.join('\n');
}

function renderStrategyCatalogMarkdown(catalogEntries) {
  const lines = [
    '# Katalog Strategi Multi-Indikator Quentrade',
    '',
    `Dokumen ini dibuat otomatis oleh \`scripts/sync.js\` dari \`strategy/{python,rust,pine-script}\` (${catalogEntries.length} strategi produksi lengkap dengan manajemen risiko).`,
    '',
    '| Strategi | Fokus / Kategori | Ringkasan | File (`python` / `rust` / `pine`) |',
    '| --- | --- | --- | --- |',
  ];

  for (const item of catalogEntries) {
    const refs = ['python', 'rust', 'pine-script']
      .filter((l) => item.files[l])
      .map((l) => `\`${item.files[l]}\``)
      .join(', ');
    lines.push(
      `| ${sanitizeCell(item.name)} | ${sanitizeCell(item.category)} | ${sanitizeCell(item.summary)} | ${refs} |`
    );
  }
  lines.push('');
  return lines.join('\n');
}

function renderStrategyIndexMarkdown(cfg, files) {
  const lines = [
    `# Indeks Strategi Multi-Indikator — ${cfg.label}`,
    '',
    `Total ${files.length} strategi siap pakai di direktori \`assets/strategies/\` (masing-masing lengkap dengan filter rezim, setup/level, trigger, dan kontrol SL/TP/trailing).`,
    '',
    '| File | Kategori | Ringkasan |',
    '| --- | --- | --- |',
  ];
  for (const file of files) {
    const noExt = file.rel.slice(0, -cfg.ext.length);
    const content = fs.readFileSync(file.abs, 'utf8');
    const summary = extractSummary(cfg.lang, content, file.rel);
    const category = inferCategory(noExt, summary, file.rel);
    lines.push(`| \`${file.rel}\` | ${sanitizeCell(category)} | ${sanitizeCell(summary)} |`);
  }
  lines.push('');
  return lines.join('\n');
}

function syncFileContent(destPath, expectedBuf, label, modeExec = false) {
  if (check) {
    if (!fs.existsSync(destPath) || !fs.readFileSync(destPath).equals(expectedBuf)) {
      console.error(`tidak sinkron: ${label}`);
      return 1;
    }
    return 0;
  }
  fs.mkdirSync(path.dirname(destPath), { recursive: true });
  fs.writeFileSync(destPath, expectedBuf);
  if (modeExec) fs.chmodSync(destPath, 0o755);
  return 0;
}

let stale = 0;
const { perLang, catalogEntries } = buildCollectionData('indicator');
const { perLang: stratPerLang, catalogEntries: stratCatalogEntries } = buildCollectionData('strategy');

// 1. Sinkronisasi / cek core/indicator-catalog.md & core/strategy-catalog.md
const catalogBuf = Buffer.from(renderCatalogMarkdown(catalogEntries), 'utf8');
stale += syncFileContent(path.join(root, 'core', 'indicator-catalog.md'), catalogBuf, 'core/indicator-catalog.md');

const stratCatalogBuf = Buffer.from(renderStrategyCatalogMarkdown(stratCatalogEntries), 'utf8');
stale += syncFileContent(path.join(root, 'core', 'strategy-catalog.md'), stratCatalogBuf, 'core/strategy-catalog.md');

// 2. Sinkronisasi / cek core/ -> packages/*/
for (const name of fs.readdirSync(path.join(root, 'packages')).sort()) {
  for (const [from, to] of coreFiles) {
    const src = from === 'core/indicator-catalog.md'
      ? catalogBuf
      : from === 'core/strategy-catalog.md'
        ? stratCatalogBuf
        : fs.readFileSync(path.join(root, from));
    const dest = path.join(root, 'packages', name, to);
    stale += syncFileContent(dest, src, `${name}/${to}`, to === 'bin/cli.js');
  }
}

// 3. Sinkronisasi / cek indicator/<lang>/ & strategy/<lang>/ -> packages/<pkg>/skill/assets/
function syncAssetCollection(subDir, dataMap, indexRenderer) {
  for (const cfg of indicatorTargets) {
    const files = dataMap.get(cfg.lang) || [];
    const destRoot = path.join(root, 'packages', cfg.pkg, 'skill', 'assets', subDir);
    const expectedRelSet = new Set(['INDEX.md', ...files.map((f) => f.rel)]);

    for (const file of files) {
      const src = fs.readFileSync(file.abs);
      const dest = path.join(destRoot, file.rel);
      stale += syncFileContent(dest, src, `${cfg.pkg}/skill/assets/${subDir}/${file.rel}`);
    }

    const indexBuf = Buffer.from(indexRenderer(cfg, files), 'utf8');
    stale += syncFileContent(path.join(destRoot, 'INDEX.md'), indexBuf, `${cfg.pkg}/skill/assets/${subDir}/INDEX.md`);

    const existing = collectExistingFiles(destRoot);
    for (const rel of existing) {
      if (!expectedRelSet.has(rel)) {
        if (check) {
          console.error(`file usang belum dihapus: ${cfg.pkg}/skill/assets/${subDir}/${rel}`);
          stale++;
        } else {
          fs.rmSync(path.join(destRoot, rel), { force: true });
        }
      }
    }
  }
}

syncAssetCollection('indicators', perLang, renderLangIndexMarkdown);
syncAssetCollection('strategies', stratPerLang, renderStrategyIndexMarkdown);

process.exitCode = stale ? 1 : 0;
