"use strict";
const fs = require('fs');
const path = require('path');
const root = path.resolve(__dirname, '..');
const read = p => fs.readFileSync(path.join(root, p), 'utf8');
const fail = message => { throw new Error('Build189 Quran card colors: ' + message); };
const pkg = JSON.parse(read('package.json'));
const html = read('www/index.html');
const css = read('www/build189.css');
const progressJs = read('www/build187.js');
if (pkg.release?.androidVersionCode !== 189 || pkg.release?.androidVersionName !== 'v1') fail('release identity must be v1 / 189');
if (!html.includes('href="build189.css"') || !html.includes('href="build187.css"')) fail('color refinement stylesheet must load after the existing reader card');
if (!pkg.scripts.verify.includes('test-build189-quran-card-colors.js')) fail('test must be part of complete verification');
for (const token of [
  '.q20-hero.b187-progress-enhanced',
  '--b189-ink:#20372c', '--b189-muted:#68796e', '--b189-primary:var(--b182-deep',
  'var(--b182-accent-ink,#fff)', 'background:var(--b182-accent,#1d7655)!important;',
  'radial-gradient(ellipse at 96% 0%', 'linear-gradient(142deg,#fffdf8',
  '.b187-reading-progress', '.b187-progress-mark', '.b187-progress-percent',
  'button#q20-resume:not([hidden])', 'button#q20-start',
  'data-b187-started="true"', 'color:#e0c487!important',
  ':root[data-theme="dark"]', ':root[data-theme="dark"][data-bk="on"]',
  'prefers-reduced-motion:reduce', 'button:focus-visible', '@media(prefers-color-scheme:light)', ':root:not([data-theme="dark"])', 'b181-accent-linked.b182-vibrant.b184-premium-surface.b185-soft-accent.b186-card-finish.b187-progress-enhanced'
]) if (!css.includes(token)) fail('missing refined style or theme state: ' + token);
if (/var\(--b182-harmony-a[^;]*var\(--b182-harmony-b/.test(css)) fail('reading resume and progress should not use competing rainbow gradients');
if (!progressJs.includes("resume.textContent = position ? 'تابع من الآية '")) fail('resume action text/behavior must remain unchanged');
if (!progressJs.includes("resume.hidden = !started;")) fail('resume visibility contract must remain unchanged');
console.log('Build189 passed: Quran hero, resume CTA and reading-progress tile use a restrained accent/gold palette with separate light, dark and AMOLED surfaces; resume behavior is unchanged.');
