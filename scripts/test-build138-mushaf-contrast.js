'use strict';
const fs=require('fs');
const path=require('path');
const root=path.resolve(__dirname,'..');
const read=p=>fs.readFileSync(path.join(root,p),'utf8');
const fail=m=>{throw new Error('Build 138 contrast test: '+m)};
const pkg=JSON.parse(read('package.json'));
const html=read('www/index.html');
const css=read('www/build138.css');
const native=read('native-assets/widget/MainActivity.java.tpl');
if(pkg.release?.androidVersionCode!==138)fail('versionCode must be 138');
if(!html.includes('href="build138.css"'))fail('Build138 stylesheet missing from index');
for(const selector of [
 '#rd.b134-reader-active #rp .ay',
 '#rd.b137-focus-reading #rp .ay',
 '#rd.b137-focus-reading #rp::before',
 '#rd.b137-focus-reading #rp::after'
])if(!css.includes(selector))fail('missing contrast/overlay rule '+selector);
if(!css.includes('-webkit-text-fill-color:#2a2118!important'))fail('default Quran text fill is not explicitly dark');
if(!css.includes('color:#e9e2cc!important;-webkit-text-fill-color:#e9e2cc!important'))fail('night palette contrast missing');
if(!css.includes('color:#d8d2bd!important;-webkit-text-fill-color:#d8d2bd!important'))fail('black palette contrast missing');
if(!css.includes('content:none!important')||!css.includes('display:none!important'))fail('legacy page pseudo elements not fully disabled');
if(!css.includes('animation:none!important')||!css.includes('opacity:1!important'))fail('page fade transition could still hide Quran text');
if(!html.includes('id="rppg" class="b135-page-medallion"'))fail('dedicated single page footer missing');
if(!native.includes('OnBackPressedCallback')||!native.includes("document.getElementById('rdx')"))fail('native Android Back to Mushaf close contract missing');
if(!read('www/quran-data.js').length||!read('www/warsh-data.js').length)fail('Quran edition data missing');
console.log('Build 138 readable text palette and pseudo-overlay removal contract OK.');
