'use strict';
const fs = require('fs');
const https = require('https');
const os = require('os');
const path = require('path');
const readline = require('readline');
const { spawnSync } = require('child_process');

const SKILL_CHOICES = [
  {
    key: 'all',
    label: 'QUENTRADE QUANT ALL SKILL',
    desc: 'Semua 4 skill (Pine Script + Rust + Python + Backtesting)',
    packages: [
      'quentrade-quant-pine-script',
      'quentrade-quant-rust',
      'quentrade-quant-python',
      'quentrade-quant-backtesting',
    ],
  },
  {
    key: 'pine',
    label: 'QUENTRADE QUANT PINE SKILL',
    desc: 'Pine Script v6 non-repaint + alert webhook Quentrade',
    packages: ['quentrade-quant-pine-script'],
  },
  {
    key: 'rust',
    label: 'QUENTRADE QUANT RUST SKILL',
    desc: 'Native Rust DSL Signal Bot + crate quant-core',
    packages: ['quentrade-quant-rust'],
  },
  {
    key: 'python',
    label: 'QUENTRADE QUANT PYTHON SKILL',
    desc: 'Python AST Sandbox + orderflow + stat-arb/carry research',
    packages: ['quentrade-quant-python'],
  },
  {
    key: 'backtesting',
    label: 'QUENTRADE QUANT BACKTESTING SKILL',
    desc: 'Walk-forward engine + PSR, DSR, Sortino, bootstrap MDD',
    packages: ['quentrade-quant-backtesting'],
  },
];

const AGENT_CHOICES = [
  { key: 'claude', label: 'Claude Code', relDir: '.claude/skills', detect: '.claude' },
  { key: 'codex', label: 'OpenAI Codex', relDir: '.agents/skills', detect: '.codex' },
  { key: 'antigravity', label: 'Antigravity', relDir: '.gemini/config/skills', detect: '.gemini' },
  { key: 'cursor', label: 'Cursor', relDir: '.cursor/skills', detect: '.cursor' },
  { key: 'opencode', label: 'OpenCode', relDir: '.config/opencode/skills', detect: '.config/opencode' },
  { key: 'hermes', label: 'Hermes', relDir: '.hermes/skills', detect: '.hermes' },
  { key: 'project', label: 'Project Lokal', relDir: './.agents/skills & ./.claude/skills', detect: null },
];

function theme(useColor) {
  if (!useColor) {
    const id = (t) => String(t);
    return { g: id, c: id, b: id, d: id, y: id, r: id, red: id };
  }
  const wrap = (seq) => (t) => `\x1b[${seq}m${t}\x1b[0m`;
  return {
    g: wrap('38;2;0;255;136'),
    c: wrap('38;2;0;212;255'),
    b: wrap('1'),
    d: wrap('2'),
    y: wrap('38;2;250;204;21'),
    red: wrap('38;2;248;113;113'),
    r: (t) => String(t),
  };
}

function banner(t, title, version) {
  console.log('');
  console.log(t.g(t.b('╭──────────────────────────────────────────────────────────────────────╮')));
  console.log(`${t.g(t.b('│'))}  ${t.b('QUENTRADE QUANT SKILLS')} ${t.c(`v${version}`)} ${t.d(`· ${title}`)}`);
  console.log(`${t.g(t.b('│'))}  ${t.d('Pine Script v6 · Native Rust DSL · Python AST · Stat Validation')}`);
  console.log(t.g(t.b('╰──────────────────────────────────────────────────────────────────────╯')));
}

function ask(rl, promptText) {
  return new Promise((resolve) => rl.question(promptText, (ans) => resolve(ans.trim())));
}

function fetchJson(url) {
  return new Promise((resolve, reject) => {
    const req = https.get(url, { headers: { 'User-Agent': 'quentrade-quant-skills' } }, (res) => {
      if (res.statusCode && res.statusCode >= 400) {
        reject(new Error(`HTTP ${res.statusCode}`));
        return;
      }
      let data = '';
      res.on('data', (ch) => { data += ch; });
      res.on('end', () => {
        try {
          resolve(JSON.parse(data));
        } catch (err) {
          reject(err);
        }
      });
    });
    req.on('error', reject);
    req.setTimeout(8000, () => req.destroy(new Error('timeout')));
  });
}

function parseIndices(raw, max) {
  const tokens = raw.split(/[\s,]+/).filter(Boolean);
  const picked = [];
  for (const tok of tokens) {
    const num = Number(tok);
    if (!Number.isInteger(num) || num < 1 || num > max) return null;
    if (!picked.includes(num - 1)) picked.push(num - 1);
  }
  return picked.length ? picked : null;
}

function scanInstalled(agentsMap, home, cwd, markerFile) {
  const found = [];
  const allTargets = [
    ...Object.entries(agentsMap(home)).map(([k, v]) => ({ agentKey: k, dir: v.dir, project: false })),
    { agentKey: 'claude (project)', dir: path.join(cwd, '.claude', 'skills'), project: true },
    { agentKey: 'agents (project)', dir: path.join(cwd, '.agents', 'skills'), project: true },
  ];
  for (const t of allTargets) {
    if (!fs.existsSync(t.dir)) continue;
    for (const entry of fs.readdirSync(t.dir, { withFileTypes: true })) {
      if (!entry.isDirectory() || !entry.name.startsWith('quentrade-quant-')) continue;
      const mPath = path.join(t.dir, entry.name, markerFile);
      if (!fs.existsSync(mPath)) continue;
      try {
        const meta = JSON.parse(fs.readFileSync(mPath, 'utf8'));
        found.push({ pkgName: entry.name, version: meta.version || '?', agentKey: t.agentKey, project: t.project });
      } catch (_) {}
    }
  }
  return found;
}

function findLocalSibling(pkgRoot, targetPkg) {
  const siblingInRepo = path.resolve(pkgRoot, '..', targetPkg, 'bin', 'cli.js');
  if (fs.existsSync(siblingInRepo)) return { type: 'node', bin: siblingInRepo };
  const globalModulesSibling = path.resolve(pkgRoot, '..', targetPkg, 'bin', 'cli.js');
  if (fs.existsSync(globalModulesSibling)) return { type: 'node', bin: globalModulesSibling };
  return null;
}

function runPackageCli(pkgRoot, targetPkg, cliArgs) {
  const local = findLocalSibling(pkgRoot, targetPkg);
  if (local) {
    const res = spawnSync(process.execPath, [local.bin, ...cliArgs], { stdio: 'inherit' });
    return res.status === 0;
  }
  const res = spawnSync('npx', ['--yes', `${targetPkg}@latest`, ...cliArgs], {
    stdio: 'inherit',
    shell: process.platform === 'win32',
  });
  return res.status === 0;
}

async function runUpdateFlow({ t, pkg, pkgRoot, agentsMap, markerFile, home, cwd, localRun, extraArgs = [] }) {
  const installed = scanInstalled(agentsMap, home, cwd, markerFile);
  if (!installed.length) {
    console.log(`\n  ${t.y('!')} Belum ada skill Quentrade yang terpasang dengan marker ${markerFile}.`);
    console.log(`    Jalankan mode ${t.b('Install Skill')} atau: ${t.c('curl -fsSL https://quentrade.com/quant-skill/latest/install | bash')}\n`);
    return 0;
  }

  const byPkg = new Map();
  for (const item of installed) {
    if (!byPkg.has(item.pkgName)) byPkg.set(item.pkgName, []);
    byPkg.get(item.pkgName).push(item);
  }

  console.log(`\n  ${t.b('Memeriksa versi terbaru di npm registry...')}`);
  let okAll = true;
  for (const [pkgName, entries] of byPkg.entries()) {
    let latestVer = null;
    try {
      const info = await fetchJson(`https://registry.npmjs.org/${pkgName}/latest`);
      latestVer = info.version || null;
    } catch (_) {}

    const globalAgents = [...new Set(entries.filter((e) => !e.project).map((e) => e.agentKey))];
    const hasProject = entries.some((e) => e.project);
    const localInstalledVers = [...new Set(entries.map((e) => e.version))].join(', ');
    const verLabel = latestVer ? `v${localInstalledVers} -> ${t.g(`v${latestVer}`)}` : `v${localInstalledVers} -> @latest`;
    console.log(`  ${t.c('•')} ${t.b(pkgName)} (${verLabel})`);

    if (globalAgents.length) {
      if (pkgName === pkg.name && latestVer === pkg.version) {
        const st = localRun(['install', '--agent', globalAgents.join(','), ...extraArgs]);
        if (st !== 0) okAll = false;
      } else {
        const ok = runPackageCli(pkgRoot, pkgName, ['install', '--agent', globalAgents.join(','), ...extraArgs]);
        if (!ok) okAll = false;
      }
    }
    if (hasProject) {
      if (pkgName === pkg.name && latestVer === pkg.version) {
        const st = localRun(['install', '--project', ...extraArgs]);
        if (st !== 0) okAll = false;
      } else {
        const ok = runPackageCli(pkgRoot, pkgName, ['install', '--project', ...extraArgs]);
        if (!ok) okAll = false;
      }
    }
  }
  console.log(okAll ? `\n  ${t.g('✓ Update selesai.')}\n` : `\n  ${t.y('! Sebagian target gagal di-update.')}\n`);
  return okAll ? 0 : 2;
}

async function runWizard({ pkg, pkgRoot, agentsMap, markerFile, localRun }) {
  const home = os.homedir();
  const cwd = process.cwd();
  const useColor = Boolean(process.stdout.isTTY) && !process.env.NO_COLOR;
  const t = theme(useColor);

  banner(t, 'Interactive Installer & Updater', pkg.version);

  const rl = readline.createInterface({ input: process.stdin, output: process.stdout });
  try {
    console.log(`\n  ${t.b('Pilih Aksi:')}`);
    console.log(`    ${t.g('1)')} Install / Pilih Skill`);
    console.log(`    ${t.c('2)')} Update Skill Terpasang ke Versi Terbaru`);
    console.log(`    ${t.d('3)')} Cek Status Skill Terpasang`);
    console.log(`    ${t.red('4)')} Uninstall Skill\n`);

    const actionAns = (await ask(rl, `  ${t.b('Pilihan [1-4]')} ${t.d('(Enter = 1)')}: `)) || '1';
    if (actionAns === '2') {
      rl.close();
      return await runUpdateFlow({ t, pkg, pkgRoot, agentsMap, markerFile, home, cwd, localRun });
    }
    if (actionAns === '3') {
      rl.close();
      return localRun(['status']);
    }

    const mode = actionAns === '4' ? 'uninstall' : 'install';

    console.log(`\n  ${t.b('Step 1 — Pilih Skill Quentrade:')}`);
    SKILL_CHOICES.forEach((item, idx) => {
      const badge = item.key === 'all' ? t.g(' (Rekomendasi)') : '';
      console.log(`    ${t.g(`${idx + 1})`)} ${t.b(item.label)}${badge}`);
      console.log(`       ${t.d(item.desc)}`);
    });
    console.log('');
    const skillRaw = (await ask(rl, `  ${t.b('Pilih nomor skill')} ${t.d('(bisa multi mis. 2,4 · Enter = 1 ALL)')}: `)) || '1';
    const skillIdxs = parseIndices(skillRaw, SKILL_CHOICES.length);
    if (!skillIdxs) {
      console.log(`  ${t.red('× Pilihan skill tidak valid.')}`);
      return 1;
    }
    const selectedPkgs = [];
    for (const idx of skillIdxs) {
      for (const p of SKILL_CHOICES[idx].packages) {
        if (!selectedPkgs.includes(p)) selectedPkgs.push(p);
      }
    }

    console.log(`\n  ${t.b('Step 2 — Pilih Target AI Agent:')}`);
    const detectedDefaults = [];
    AGENT_CHOICES.forEach((ag, idx) => {
      const isDetected = ag.detect ? fs.existsSync(path.join(home, ag.detect)) : false;
      if (isDetected) detectedDefaults.push(String(idx + 1));
      const tag = isDetected ? t.g(' [terdeteksi]') : '';
      console.log(`    ${t.c(`${idx + 1})`)} ${ag.label.padEnd(14)} ${t.d(ag.relDir)}${tag}`);
    });
    console.log(`    ${t.g('a)')} Semua Agent Global (All)\n`);

    const defaultHint = detectedDefaults.length ? detectedDefaults.join(',') : '1,2';
    const agRaw = (await ask(rl, `  ${t.b('Pilih target agent')} ${t.d(`(mis. 1,3 / a · Enter = ${defaultHint})`)}: `)) || defaultHint;

    let agentTargets = [];
    let useProject = false;
    if (agRaw.toLowerCase() === 'a' || agRaw.toLowerCase() === 'all') {
      agentTargets = ['all'];
    } else {
      const idxs = parseIndices(agRaw, AGENT_CHOICES.length);
      if (!idxs) {
        console.log(`  ${t.red('× Pilihan agent tidak valid.')}`);
        return 1;
      }
      for (const idx of idxs) {
        const ch = AGENT_CHOICES[idx];
        if (ch.key === 'project') useProject = true;
        else agentTargets.push(ch.key);
      }
    }

    rl.close();

    console.log(`\n  ${t.b('Menjalankan ' + mode + '...')}`);
    let allOk = true;
    for (const pName of selectedPkgs) {
      const argsList = [];
      if (agentTargets.length) argsList.push([mode, '--agent', agentTargets.join(',')]);
      if (useProject) argsList.push([mode, '--project']);
      for (const cliArgs of argsList) {
        if (pName === pkg.name) {
          if (localRun(cliArgs) !== 0) allOk = false;
        } else if (!runPackageCli(pkgRoot, pName, cliArgs)) {
          allOk = false;
        }
      }
    }
    console.log(allOk
      ? `\n  ${t.g('✓ Semua proses selesai!')} ${t.d(`Tip: jalankan "${pkg.name} update" kapan saja untuk update terbaru.`)}\n`
      : `\n  ${t.y('! Selesai dengan beberapa target dilewati.')}\n`);
    return allOk ? 0 : 2;
  } finally {
    try { rl.close(); } catch (_) {}
  }
}

module.exports = { runWizard, runUpdateFlow, SKILL_CHOICES, AGENT_CHOICES };
