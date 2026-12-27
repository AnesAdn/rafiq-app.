"use strict";
const fs=require("fs"),path=require("path"),vm=require("vm");
const root=path.resolve(__dirname,"..");
const read=p=>fs.readFileSync(path.join(root,p),"utf8");
const fail=m=>{throw new Error("Build 131 Quran assistant contract: "+m)};
const html=read("www/index.html"),suite=read("www/build130-suite.js"),css=read("www/build131.css"),pkg=JSON.parse(read("package.json"));
if(pkg.release?.androidVersionCode!==131)fail("release versionCode must be 131");
for(const token of ['id="rdtopic"','data-m="t"','id="rtopq"','id="rtopr"','data-topic=','data-b131-topics="1"','href="build131.css"'])if(!html.includes(token))fail("missing UI feature "+token);
for(const token of ['function topicSearch(raw)','var TOPICS=','panel("t")','window.__rafiqOpenReaderPanel=function(mode)'])if(!html.includes(token))fail("missing local topic engine "+token);
if(!suite.includes("b.dataset.b131Topics")||!suite.includes("if(openTopics)")||!suite.includes('window.__rafiqOpenReaderPanel("t")'))fail("home assistant shortcut is not wired");
if(!css.includes('.b131-topic-result')||!css.includes('.b131-topic-chips'))fail("topic UI styles missing");
const match=html.match(/var TOPICS=(\[[\s\S]*?\]);\n function topicSearch/);
if(!match)fail("topic definitions could not be extracted");
const topics=vm.runInNewContext(match[1]);
if(!Array.isArray(topics)||topics.length<10)fail("topic index is incomplete");
const normalize=s=>s.replace(/[\u0640\u064B-\u065F\u0670\u06D6-\u06ED]/g,"").replace(/[\u0671\u0623\u0625\u0622]/g,"ا").replace(/ة/g,"ه").replace(/ى/g,"ي").replace(/ا/g,"");
for(const file of ["www/quran-data.js","www/warsh-data.js"]){
 const ctx={window:{}};vm.runInNewContext(read(file),ctx,{timeout:10000});
 const a=(file.includes("warsh")?ctx.window.QURAN_WARSH:ctx.window.QURAN)?.a;
 if(!Array.isArray(a)||a.length!==6236)fail(file+" must contain 6,236 ayahs");
 for(let i=0;i<a.length;i++){const r=a[i];if(!Array.isArray(r)||r.length<5||!Number.isInteger(r[0])||r[0]<1||r[0]>114||!Number.isInteger(r[1])||r[1]<1||!Number.isInteger(r[2])||r[2]<1||r[2]>604||!Number.isInteger(r[3])||r[3]<1||r[3]>30||typeof r[4]!=="string"||!r[4].trim())fail(file+" malformed ayah index "+i);}
 for(const topic of topics){const terms=topic.terms.map(normalize).filter(x=>x.length>=2);const count=a.filter(r=>terms.some(t=>normalize(r[4]).includes(t))).length;if(count<1)fail(file+" topic has no matching ayah: "+topic.name);}
}
console.log("Build 131 Quran assistant OK: local topic search, home integration, 6,236-ayah Hafs/Warsh data and matching topic terms.");
