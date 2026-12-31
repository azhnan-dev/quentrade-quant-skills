#!/usr/bin/env node
'use strict';
const os = require('os');
const { run, agents, MARKER, pkgDir, pkg } = require('../lib/installer');
const { runWizard, runUpdateFlow, theme } = (() => {
  const w = require('../lib/wizard');
  return {
    ...w,
    theme: (useColor) => {
      if (!useColor) {
        const id = (t) => String(t);
        return { g: id, c: id, b: id, d: id, y: id, red: id };
      }
      const wrap = (seq) => (t) => `\x1b[${seq}m${t}\x1b[0m`;
      return {
        g: wrap('38;2;0;255;136'),
        c: wrap('38;2;0;212;255'),
        b: wrap('1'),
        d: wrap('2'),
        y: wrap('38;2;250;204;21'),
        red: wrap('38;2;248;113;113'),
      };
    },
  };
})();

(async () => {
  try {
    const argv = process.argv.slice(2);
    const interactiveDefault = argv.length === 0 && process.stdin.isTTY && process.stdout.isTTY;
    if (interactiveDefault || argv[0] === 'wizard' || argv[0] === '--interactive' || argv[0] === '-i') {
      process.exitCode = await runWizard({ pkg, pkgRoot: pkgDir, agentsMap: agents, markerFile: MARKER, localRun: run });
      return;
    }
    if (argv[0] === 'update') {
      const useColor = Boolean(process.stdout.isTTY) && !process.env.NO_COLOR;
      process.exitCode = await runUpdateFlow({
        t: theme(useColor),
        pkg,
        pkgRoot: pkgDir,
        agentsMap: agents,
        markerFile: MARKER,
        home: os.homedir(),
        cwd: process.cwd(),
        localRun: run,
        extraArgs: argv.slice(1),
      });
      return;
    }
    process.exitCode = run(argv);
  } catch (err) {
    console.error(err.message);
    process.exitCode = 1;
  }
})();
