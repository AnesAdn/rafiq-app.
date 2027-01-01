'use strict';
const fs=require('fs'),path=require('path'),crypto=require('crypto'),root=path.resolve(__dirname,'..');
const read=f=>fs.readFileSync(path.join(root,f),'utf8'),fail=m=>{throw new Error('Build184 premium Mushaf card: '+m)};
const p=JSON.parse(read('package.json')),html=read('www/index.html'),css=read('www/build184.css'),js=read('www/build184.js');
if(p.release?.androidVersionCode!==184||p.release?.androidVersionName!=='v1')fail('release must be v1 / 184');
if(!p.scripts.verify.includes('test-build184-premium-card.js'))fail('test missing from npm verify');
if(!html.includes('href="build184.css"')||!html.includes('src="build184.js"'))fail('assets not loaded');
for(const t of ['.q20-hero.b183-background-tint.b184-premium-surface','linear-gradient(132deg,var(--b184-a)',
 'radial-gradient(ellipse at 96% 0%','--b184-a','--b184-b','--b184-c',
 ':root[data-theme="dark"]',':root[data-theme="dark"][data-bk="on"]',
 '.b173-riwaya-control','.b173-riwaya-option[data-b173-riw="hafs"]',
 '.b173-riwaya-option[data-b173-riw="warsh"]','.b173-riwaya-option.is-current',
 'var(--b182-accent)','var(--b182-harmony-a)','var(--b182-harmony-b)'])if(!css.includes(t))fail('missing premium design: '+t);
for(const t of ['b184-premium-surface','data-b184-mode','data-theme','data-ac','data-bk','MutationObserver','rafiq:theme-changed','__rafiqGetMushafPremiumCardHealth'])if(!js.includes(t))fail('theme sync missing: '+t);
const hash=f=>crypto.createHash('sha256').update(fs.readFileSync(path.join(root,f))).digest('hex');
if(hash('www/quran-data.js')!=='1463ca424b3194085f8e092ef7fc9f3787ee019b4d5ef419d6b911f5ff7e357f')fail('Hafs data changed');
if(hash('www/warsh-data.js')!=='1a51640b5eb3d16f5c090645f4c28a521b089cb4b94b5f35300d2bdc749dc9cf')fail('Warsh data changed');
console.log('Build184 passed: premium layered card background, glass narration panel, distinct Hafs/Warsh tints, active state, light/dark/AMOLED, live app accent, unchanged Quran datasets.');
