'use strict';
const fs=require('fs');
const path=require('path');
const crypto=require('crypto');
const root=path.resolve(__dirname,'..');
const read=f=>fs.readFileSync(path.join(root,f),'utf8');
const fail=m=>{throw new Error('Build180 balanced Quran-card colour contract: '+m);};
const pkg=JSON.parse(read('package.json'));
const html=read('www/index.html');
const css=read('www/build180.css');
const js=read('www/build180.js');
if(pkg.release?.androidVersionCode!==180||pkg.release?.androidVersionName!=='v1') fail('release identity must be v1 / 180');
if(!pkg.scripts.verify.includes('test-build180-balanced-colour-card.js')) fail('test is not in npm run verify');
if(!html.includes('href="build180.css"')||!html.includes('src="build180.js"')) fail('Build180 assets not loaded');
for(const token of [
  '--b180-gold:','#a9782d','--b180-teal:','#377d70',
  '--b180-gold:#e1bd77','--b180-teal:#6fc3ad',
  '--b180-active-wash:','[data-bk="on"]',
  '.b180-balanced-colour .b173-riwaya-control',
  '.b180-balanced-colour .b173-riwaya-option.is-current',
  '.b180-balanced-colour .b173-riwaya-current',
  '.b180-balanced-colour .b173-warsh-download #v7wd'
]) if(!css.includes(token)) fail('missing colour/mode/component contract: '+token);
for(const token of ["b180-balanced-colour","data-b180-accent","data-b180-mode","data-b180-black","__rafiqGetMushafColorBalance","document.body,{childList:true,subtree:true}"])
  if(!js.includes(token)) fail('runtime colour/theme observer missing: '+token);
if(/#ff00ff|#ff1493|hotpink/i.test(css)) fail('unrestrained neon colours are not allowed');
const hash=f=>crypto.createHash('sha256').update(fs.readFileSync(path.join(root,f))).digest('hex');
if(hash('www/quran-data.js')!=='1463ca424b3194085f8e092ef7fc9f3787ee019b4d5ef419d6b911f5ff7e357f') fail('Hafs data changed');
if(hash('www/warsh-data.js')!=='1a51640b5eb3d16f5c090645f4c28a521b089cb4b94b5f35300d2bdc749dc9cf') fail('Warsh data changed');
console.log('Build180 passed: balanced app-accent + muted gold + teal layering, dark/light/AMOLED palettes, dynamic card attachment, riwaya/download states and unchanged Quran datasets.');
