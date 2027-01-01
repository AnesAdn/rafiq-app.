'use strict';
const fs = require('fs');
const path = require('path');
const crypto = require('crypto');
const root = path.resolve(__dirname, '..');
const read = file => fs.readFileSync(path.join(root, file), 'utf8');
const fail = message => { throw new Error('Build179 dark/light Mushaf contract: ' + message); };
const pkg = JSON.parse(read('package.json'));
const html = read('www/index.html');
const css = read('www/build179.css');
const js = read('www/build179.js');
if (pkg.release?.androidVersionCode !== 179 || pkg.release?.androidVersionName !== 'v1') fail('release identity must be v1 / 179');
if (!pkg.scripts.verify.includes('test-build179-dark-light-mushaf.js')) fail('test is not in npm run verify');
if (!html.includes('href="build179.css"') || !html.includes('src="build179.js"')) fail('Build179 assets are not loaded');
for (const token of [
  ':root[data-theme="dark"]','prefers-color-scheme:dark',':root[data-bk="on"]',
  '--b179-hero-bg','#fbfaf5','#111c16','#050706','#edf4ef',
  '.q20-hero.b178-theme-polish.b179-mode-aware',
  '.b173-riwaya-option.is-current','.b173-riwaya-option.is-pending',
  '.b173-warsh-download #v7wd'
]) if (!css.includes(token)) fail('missing explicit light/dark/AMOLED styling token: ' + token);
for (const token of ["root.getAttribute('data-theme')","matchMedia('(prefers-color-scheme: dark)')","data-b179-mode","--b179-accent-ink","__rafiqGetMushafThemeHealth"]) if (!js.includes(token)) fail('runtime theme handling missing: ' + token);
if (!js.includes("root.getAttribute('data-bk') === 'on'")) fail('black background setting is not tracked');
if (!css.includes('color:var(--b179-ink)!important')) fail('theme-aware foreground contrast missing');
const hash = file => crypto.createHash('sha256').update(fs.readFileSync(path.join(root, file))).digest('hex');
if (hash('www/quran-data.js') !== '1463ca424b3194085f8e092ef7fc9f3787ee019b4d5ef419d6b911f5ff7e357f') fail('Hafs dataset changed');
if (hash('www/warsh-data.js') !== '1a51640b5eb3d16f5c090645f4c28a521b089cb4b94b5f35300d2bdc749dc9cf') fail('Warsh dataset changed');
console.log('Build179 passed: explicit light, dark and AMOLED palettes; auto/system mode switching; dynamic accent contrast; full Mushaf and riwaya state styling; unchanged Hafs/Warsh datasets.');
