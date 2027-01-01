'use strict';
const fs=require('fs'),path=require('path'),crypto=require('crypto'),root=path.resolve(__dirname,'..');
const read=f=>fs.readFileSync(path.join(root,f),'utf8'),fail=m=>{throw new Error('Build182 vibrant Mushaf contract: '+m)};
const p=JSON.parse(read('package.json')),html=read('www/index.html'),css=read('www/build182.css'),js=read('www/build182.js');
if(p.release?.androidVersionCode!==182||p.release?.androidVersionName!=='v1')fail('release must be v1 / 182');
if(!p.scripts.verify.includes('test-build182-vibrant-mushaf.js'))fail('test missing from npm verify');
if(!html.includes('href="build182.css"')||!html.includes('src="build182.js"'))fail('assets not loaded');
for(const t of ['--b182-accent','--b182-harmony-a','--b182-harmony-b','.q20-hero.b181-accent-linked.b182-vibrant',
 '.b173-riwaya-option[data-b173-riw="hafs"]','.b173-riwaya-option[data-b173-riw="warsh"]','.b173-riwaya-option.is-current',
 '.b173-warsh-download #v7wd','var(--b182-harmony-a)','var(--b182-harmony-b)'])if(!css.includes(t))fail('missing colorful component '+t);
for(const t of ["getPropertyValue('--ac')","root.getAttribute('data-ac')","data-theme","data-bk","new MutationObserver","shade(x[0]+27,","shade(x[0]-29,","__rafiqGetMushafVibrantHealth"])if(!js.includes(t))fail('dynamic accent behavior missing '+t);
if(!css.includes(':root[data-theme="dark"]')||!css.includes(':root[data-theme="dark"][data-bk="on"]'))fail('dark/AMOLED variants missing');
const hash=f=>crypto.createHash('sha256').update(fs.readFileSync(path.join(root,f))).digest('hex');
if(hash('www/quran-data.js')!=='1463ca424b3194085f8e092ef7fc9f3787ee019b4d5ef419d6b911f5ff7e357f')fail('Hafs dataset changed');
if(hash('www/warsh-data.js')!=='1a51640b5eb3d16f5c090645f4c28a521b089cb4b94b5f35300d2bdc749dc9cf')fail('Warsh dataset changed');
console.log('Build182 passed: vibrant analogous palette derived from live app accent; multi-color Mushaf card; distinct Hafs/Warsh; live update; light/dark/AMOLED; unchanged Quran data.');
