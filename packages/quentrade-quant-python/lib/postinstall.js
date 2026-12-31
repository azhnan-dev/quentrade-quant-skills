'use strict';
// Tidak otomatis menyebar skill ke semua agent saat `npm install -g`.
// Menampilkan panduan agar user memilih skill & agent target lewat wizard interaktif atau `install.sh`.
const pkg = require('../package.json');

if (process.env.npm_config_global === 'true') {
  const g = '\x1b[38;2;0;255;136m';
  const c = '\x1b[38;2;0;212;255m';
  const b = '\x1b[1m';
  const d = '\x1b[2m';
  const r = '\x1b[0m';
  console.log('');
  console.log(`${g}${b}╭──────────────────────────────────────────────────────────────────╮${r}`);
  console.log(`${g}${b}│${r}  ${b}${pkg.name}${r} ${c}v${pkg.version}${r} berhasil terpasang di npm global     ${g}${b}│${r}`);
  console.log(`${g}${b}╰──────────────────────────────────────────────────────────────────╯${r}`);
  console.log(`  ${d}Skill belum disalin ke folder agent (supaya tidak asal pasang semua).${r}`);
  console.log(`  Jalankan wizard interaktif untuk memilih skill & agent AI target:`);
  console.log(`    ${g}›${r} ${b}${pkg.name}${r}              ${d}# pilih skill + agent secara interaktif${r}`);
  console.log(`    ${g}›${r} ${b}${pkg.name} update${r}       ${d}# update skill terpasang ke versi terbaru${r}`);
  console.log(`    ${g}›${r} ${b}curl -fsSL https://quentrade.com/quant-skill/latest/install | bash${r}`);
  console.log('');
}
