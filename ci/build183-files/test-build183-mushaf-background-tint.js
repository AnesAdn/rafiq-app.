'use strict';
const fs=require('fs'),path=require('path'),crypto=require('crypto'),root=path.resolve(__dirname,'..');
const read=f=>fs.readFileSync(path.join(root,f),'utf8'),fail=m=>{throw new Error('Build183 card background tint: '+m)};
const p=JSON.parse(read('package.json')),html=read('www/index.html'),css=read('www/build183.css'),js=read('www/build183.js');
if(p.release?.androidVersionCode!==183||p.release?.androidVersionName!=='v1')fail('release must be v1 / 183');
if(!p.scripts.verify.includes('test-build183-mushaf-background-tint.js'))fail('test missing from npm verify');
if(!html.includes('href="build183.css"')||!html.includes('src="build183.js"'))fail('assets not loaded');
for(const t of ['.q20-hero.b182-vibrant.b183-background-tint','radial-gradient(ellipse at 98% 4%',
 'radial-gradient(ellipse at 3% 78%','linear-gradient(138deg,var(--b183-top)',
 '--b183-top','--b183-mid','--b183-low','--b183-glow','--b183-glow-a','--b183-glow-b',
 ':root[data-theme="dark"]',':root[data-theme="dark"][data-bk="on"]','.b173-riwaya-control'])
 if(!css.includes(t))fail('missing background wash or mode variant: '+t);
for(const t of ['b183-background-tint','data-b183-mode','data-theme','data-bk','MutationObserver','rafiq:theme-changed','__rafiqGetMushafBackgroundHealth'])
 if(!js.includes(t))fail('live theme response missing: '+t);
if(!css.includes('color-mix(in srgb,var(--b182-accent')||!css.includes('var(--b182-harmony-a)')||!css.includes('var(--b182-harmony-b)'))fail('wash must follow app accent');
const hash=f=>crypto.createHash('sha256').update(fs.readFileSync(path.join(root,f))).digest('hex');
if(hash('www/quran-data.js')!=='1463ca424b3194085f8e092ef7fc9f3787ee019b4d5ef419d6b911f5ff7e357f')fail('Hafs data changed');
if(hash('www/warsh-data.js')!=='1a51640b5eb3d16f5c090645f4c28a521b089cb4b94b5f35300d2bdc749dc9cf')fail('Warsh data changed');
console.log('Build183 passed: visible accent-derived background tint; light/dark/AMOLED strength; live theme update; unchanged Hafs/Warsh datasets.');
