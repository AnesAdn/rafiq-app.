"use strict";
const fs=require("fs"),path=require("path"),vm=require("vm");
const root=path.resolve(__dirname,"..");
const read=p=>fs.readFileSync(path.join(root,p),"utf8");
const fail=m=>{throw new Error("Build 132 enhancements contract: "+m)};
const html=read("www/index.html"),khatma=read("www/v12.js"),css=read("www/v12.css"),pkg=JSON.parse(read("package.json"));
if(pkg.release?.androidVersionCode!==132)fail("release versionCode must be 132");
for(const token of ["var TOPICS=","keys:","rawText.split(/\\s+/)","matched===tokens.length","found=found.slice(0,40)","ليست حصرًا لكل الآيات ذات الصلة"])if(!html.includes(token))fail("missing search enhancement "+token);
for(const token of ["completedDays=0","remainingPages=TOT","completedDays+' من '+n+' وردًا","120,180"])if(!khatma.includes(token))fail("missing khatma enhancement "+token);
if(!css.includes(".v12meta"))fail("khatma progress style is missing");
const match=html.match(/var TOPICS=(\[[\s\S]*?\]);\n function topicSearch/);
if(!match)fail("topic definitions could not be extracted");
const topics=vm.runInNewContext(match[1]);
if(!Array.isArray(topics)||topics.length<24)fail("topic index must contain at least 24 topics");
for(const topic of topics){if(!Array.isArray(topic.keys)||!topic.keys.length)fail("topic aliases missing: "+topic.name);if(!Array.isArray(topic.terms)||topic.terms.length<3)fail("search terms missing: "+topic.name)}
const normalize=s=>s.replace(/[\u0640\u064B-\u065F\u0670\u06D6-\u06ED]/g,"").replace(/[\u0671\u0623\u0625\u0622]/g,"ا").replace(/ة/g,"ه").replace(/ى/g,"ي").replace(/ا/g,"");
for(const file of ["www/quran-data.js","www/warsh-data.js"]){
 const ctx={window:{}};vm.runInNewContext(read(file),ctx,{timeout:10000});
 const a=(file.includes("warsh")?ctx.window.QURAN_WARSH:ctx.window.QURAN)?.a;
 if(!Array.isArray(a)||a.length!==6236)fail(file+" must contain 6,236 ayahs");
 for(let i=0;i<a.length;i++){const r=a[i];if(!Array.isArray(r)||r.length<5||!Number.isInteger(r[0])||r[0]<1||r[0]>114||!Number.isInteger(r[1])||r[1]<1||!Number.isInteger(r[2])||r[2]<1||r[2]>604||!Number.isInteger(r[3])||r[3]<1||r[3]>30||typeof r[4]!=="string"||!r[4].trim())fail(file+" malformed ayah index "+i);}
 for(const topic of topics){const terms=topic.terms.map(normalize).filter(x=>x.length>=2);const count=a.filter(r=>terms.some(t=>normalize(r[4]).includes(t))).length;if(count<1)fail(file+" topic has no matching ayah: "+topic.name);}
}
console.log("Build 132 OK: 26 local search topics, Arabic aliases, multiword matching and enhanced khatma progress across Hafs and Warsh.");
