'use strict';
const assert = require('assert');
const fs = require('fs');
const os = require('os');
const path = require('path');

const root = path.resolve(__dirname, '..', 'packages');
for (const name of fs.readdirSync(root)) {
  const { run } = require(path.join(root, name, 'lib', 'installer.js'));
  const wizard = require(path.join(root, name, 'lib', 'wizard.js'));
  assert.ok(typeof wizard.runWizard === 'function' && typeof wizard.runUpdateFlow === 'function', `${name}: wizard hilang`);
  const home = fs.mkdtempSync(path.join(os.tmpdir(), 'qq-'));
  const env = { home, cwd: home, log: () => {} };
  const at = (...p) => path.join(home, ...p, name, 'SKILL.md');

  assert.strictEqual(run(['install', '--agent', 'all'], env), 0);
  for (const d of [['.claude', 'skills'], ['.agents', 'skills'], ['.cursor', 'skills'],
    ['.config', 'opencode', 'skills'], ['.gemini', 'config', 'skills'], ['.hermes', 'skills']]) {
    assert.ok(fs.existsSync(at(...d)), `${name} ${d.join('/')}`);
  }
  const md = fs.readFileSync(at('.claude', 'skills'), 'utf8');
  assert.ok(md.startsWith(`---\nname: ${name}\n`));
  for (const ref of md.match(/(references|scripts|assets)\/[\w.\-]+/g)) {
    assert.ok(fs.existsSync(path.join(root, name, 'skill', ref)), `${name}: ${ref} hilang`);
  }
  const catalogPath = path.join(home, '.claude', 'skills', name, 'references', 'indicator-catalog.md');
  assert.ok(fs.existsSync(catalogPath), `${name}: references/indicator-catalog.md belum terpasang`);
  const stratCatalogPath = path.join(home, '.claude', 'skills', name, 'references', 'strategy-catalog.md');
  assert.ok(fs.existsSync(stratCatalogPath), `${name}: references/strategy-catalog.md belum terpasang`);

  const langByPkg = {
    'quentrade-quant-python': ['python', '.py'],
    'quentrade-quant-rust': ['rust', '.rs'],
    'quentrade-quant-pine-script': ['pine-script', '.pine'],
  };
  if (langByPkg[name]) {
    const [lang, ext] = langByPkg[name];
    const srcIndicators = fs.readdirSync(path.join(root, '..', 'indicator', lang)).filter((f) => f.endsWith(ext));
    assert.ok(srcIndicators.length > 0, `${lang} indikator kosong`);
    const installedIdx = path.join(home, '.claude', 'skills', name, 'assets', 'indicators', 'INDEX.md');
    assert.ok(fs.existsSync(installedIdx), `${name}: assets/indicators/INDEX.md belum terpasang`);
    for (const file of srcIndicators) {
      assert.ok(
        fs.existsSync(path.join(home, '.gemini', 'config', 'skills', name, 'assets', 'indicators', file)),
        `${name}: indikator ${file} gagal terpasang`
      );
    }

    const srcStrategies = fs.readdirSync(path.join(root, '..', 'strategy', lang)).filter((f) => f.endsWith(ext));
    assert.ok(srcStrategies.length > 0, `${lang} strategi kosong`);
    const installedStratIdx = path.join(home, '.claude', 'skills', name, 'assets', 'strategies', 'INDEX.md');
    assert.ok(fs.existsSync(installedStratIdx), `${name}: assets/strategies/INDEX.md belum terpasang`);
    for (const file of srcStrategies) {
      assert.ok(
        fs.existsSync(path.join(home, '.gemini', 'config', 'skills', name, 'assets', 'strategies', file)),
        `${name}: strategi ${file} gagal terpasang`
      );
    }
  }
  assert.strictEqual(run(['uninstall'], env), 0);
  assert.ok(!fs.existsSync(at('.claude', 'skills')));

  // folder milik pengguna tidak boleh ditimpa atau dihapus
  const own = path.join(home, '.claude', 'skills', name);
  fs.mkdirSync(own, { recursive: true });
  fs.writeFileSync(path.join(own, 'punyaku'), 'x');
  assert.strictEqual(run(['install', '--agent', 'claude'], env), 2);
  assert.strictEqual(run(['uninstall', '--agent', 'claude'], env), 2);
  assert.ok(fs.existsSync(path.join(own, 'punyaku')));

  const project = path.join(home, 'proyek');
  assert.strictEqual(run(['install', '--project'], { ...env, cwd: project }), 0);
  assert.ok(fs.existsSync(path.join(project, '.agents', 'skills', name, 'SKILL.md')));
  assert.throws(() => run(['install', '--agent', 'x'], env));
  fs.rmSync(home, { recursive: true, force: true });
}
console.log('installer ok');
