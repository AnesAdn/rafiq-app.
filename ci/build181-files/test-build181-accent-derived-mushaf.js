'use strict';
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const root=path.resolve(__dirname,'..');
const read=f=>fs.readFileSync(path.join(root,f),'utf8');
const fail=m=>{throw new Error('Build181 accent-derived Mushaf contract: '+m);};
const pkg=JSON.parse(read('package.json')),html=read('www/index.html'),css=read('www/build181.css'),js=read('www/build181.js');
if(pkg.release?.androidVersionCode!==181||pkg.release?.androidVersionName!=='v1')fail('release identity must be v1 / 181');
if(!pkg.scripts.verify.includes('test-build181-accent-derived-mushaf.js'))fail('test is not in npm run verify');
if(!html.includes('href="build181.css"')||!html.includes('src="build181.js"'))fail('Build181 assets are not loaded');
for(const t of ['var(--b181-accent','#fffdf9','#0d1510','#020403','color-mix(in srgb,var(--b181-accent',
 '.q20-hero.b180-color-balanced.b181-accent-linked','.b173-riwaya-option.is-current',
 '.b173-riwaya-option.is-pending','.b173-warsh-download #v7wd','--b181-soft','--b181-mid','--b181-line'])
 if(!css.includes(t))fail('missing accent-derived palette/state: '+t);
for(const t of ["getComputedStyle(root).getPropertyValue('--ac')","root.getAttribute('data-theme')","root.getAttribute('data-ac')",
 "root.getAttribute('data-bk')","new MutationObserver","document.body","__rafiqGetMushafAccentHealth"])
 if(!js.includes(t))fail('live app-theme integration missing: '+t);
if(/--b181-(?:gold|jade)\s*:/.test(css))fail('tints must be derived from app accent, not fixed gold/jade');
if(!css.includes(':root[data-theme="dark"]')||!css.includes(':root[data-theme="dark"][data-bk="on"]'))fail('dark/AMOLED modes missing');
const hash=f=>crypto.createHash('sha256').update(fs.readFileSync(path.join(root,f))).digest('hex');
if(hash('www/quran-data.js')!=='1463ca424b3194085f8e092ef7fc9f3787ee019b4d5ef419d6b911f5ff7e357f')fail('Hafs data changed');
if(hash('www/warsh-data.js')!=='1a51640b5eb3d16f5c090645f4c28a521b089cb4b94b5f35300d2bdc749dc9cf')fail('Warsh data changed');
console.log('Build181 passed: card and controls derive color from live app accent; light/dark/AMOLED; unchanged Quran datasets.');
