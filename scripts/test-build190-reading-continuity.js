"use strict";
const fs = require('fs');
const path = require('path');
const root = path.resolve(__dirname, '..');
const read = p => fs.readFileSync(path.join(root, p), 'utf8');
const fail = message => { throw new Error('Build190 reading continuity: ' + message); };
const pkg = JSON.parse(read('package.json'));
const html = read('www/index.html');
const js = read('www/build190.js');
const css = read('www/build190.css');
const previous = read('www/build187.js');
if (pkg.release?.androidVersionCode !== 190 || pkg.release?.androidVersionName !== 'v1') fail('release identity must be v1 / 190');
if (!html.includes('href="build190.css"') || !html.includes('src="build190.js"')) fail('Build190 assets are not linked');
if (!html.includes('src="build187.js"') || html.indexOf('src="build190.js"') < html.indexOf('src="build187.js"')) fail('continuity layer must load after Build187');
if (!pkg.scripts.verify.includes('test-build190-reading-continuity.js')) fail('test must be included in npm verify');
for (const token of [
  'b190-progress-page','b190-progress-save-note','الصفحة ','من ',
  'aria-valuetext','aria-live','aria-atomic','aria-describedby',
  'getSurahName(position.surah)','استكمال القراءة من سورة ',
  'b190-reading-state','rafiqmushafpagechange','rafiqriwayachange',
  'requestAnimationFrame','MutationObserver','__rafiqGetBuild190ReadingContinuity'
]) if (!js.includes(token)) fail('missing dynamic/accessible continuity behavior: ' + token);
for (const token of [
  '.b190-progress-page','.b190-progress-save-note',
  'grid-template-columns:minmax(0,1fr) auto',
  ':root[data-theme="dark"]','[data-bk="on"]',
  'max-width:380px','prefers-reduced-motion:reduce','forced-colors:active',
  'focus-visible','touch-action:manipulation'
]) if (!css.includes(token)) fail('missing responsive or accessible styling: ' + token);
if (!previous.includes("window.__rafiqFocusQuranAyah(position.surah, position.ayah);")) fail('exact-ayah resume implementation was changed upstream');
if (!previous.includes("resume.hidden = !started;")) fail('resume button state contract was changed upstream');
if (!previous.includes("b149_reader_position_v1_")) fail('per-riwayah saved bookmark key was changed upstream');
if (/quran-data\.js|warsh-data\.js/.test(js + css)) fail('Build190 should not modify Quran source data');
console.log('Build190 passed: page context, local-save status, exact-surah resume metadata, accessible progress semantics, responsive RTL layout, dark/AMOLED, reduced-motion and high-contrast contracts.');
