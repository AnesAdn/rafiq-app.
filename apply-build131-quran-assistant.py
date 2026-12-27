#!/usr/bin/env python3
"""Apply Build 131 local Quran topic discovery and assistant UI."""
from pathlib import Path
import json
import sys

root = Path(sys.argv[1]).resolve()
html = root / "www/index.html"
pkgp = root / "package.json"
s = html.read_text(encoding="utf-8")

def once(old, new, label):
    global s
    n = s.count(old)
    if n != 1:
        raise SystemExit(f"{label}: expected exactly one anchor, found {n}")
    s = s.replace(old, new, 1)

once('<button class="btn" id="rdm">🔖 علاماتي</button>',
     '<button class="btn" id="rdm">🔖 علاماتي</button><button class="btn" id="rdtopic">🧭 مواضيع</button>',
     "reader topic button")

once("function search(v){", """var TOPICS=[
  {name:"الصبر والثبات",terms:["الصبر","اصبر","صابرين","صبروا","صابرات","ابتلاء"]},
  {name:"الرحمة والمغفرة",terms:["رحمة","الرحمن","الرحيم","ارحم","غفور","مغفرة","يغفر"]},
  {name:"التوبة والاستغفار",terms:["توبة","توبوا","استغفر","غفار","التواب","يغفر"]},
  {name:"الرزق والتوكل",terms:["رزق","يرزق","رزاق","توكل","متوكلين","رزقا"]},
  {name:"الدعاء والذكر",terms:["ادع","دعاء","دعوا","اذكر","ذكر","يسبح","استجب"]},
  {name:"الشكر والنعم",terms:["اشكر","شكور","شكر","نعمة","انعم","يزيدنكم"]},
  {name:"الوالدان والأسرة",terms:["الوالدين","والديه","والدينا","امهاتكم","ازواجكم","زوجاتكم","ابناؤكم","الاسرة"]},
  {name:"الأخلاق والإحسان",terms:["احسان","محسنين","عدل","صدق","صادقين","امانة","عفو","كاظمين"]},
  {name:"الصلاة والعبادة",terms:["الصلاة","صلوة","اقيموا","سجود","راكعين","اعبدوا"]},
  {name:"الإنفاق والصدقة",terms:["انفقوا","ينفقون","صدقة","صدقات","زكاة","اموالهم"]},
  {name:"الجنة والآخرة",terms:["الجنة","جنات","الفردوس","نعيم","الاخرة","المتقين"]},
  {name:"النار والتحذير",terms:["النار","جهنم","سعير","جحيم","عذاب","خالدين"]}
 ];
 function topicSearch(raw){
  var out=$$("rtopr"),q=nq(String(raw||"").trim());if(!out)return;
  if(q.length<2){out.innerHTML='<p class="mut">اختر موضوعًا أو اكتب كلمتين على الأقل للبحث داخل آيات المصحف.</p>';return}
  if(!N)N=A.map(function(r){return nq(r[4])});
  var topic=TOPICS.find(function(t){return nq(t.name).indexOf(q)>=0||q.indexOf(nq(t.name))>=0});
  var terms=(topic?topic.terms:[String(raw).trim()]).map(nq).filter(function(x){return x.length>=2});
  var found=[];
  for(var i=0;i<N.length&&found.length<40;i++){
   var score=0;terms.forEach(function(term){if(term&&N[i].indexOf(term)>=0)score+=term.length>3?2:1});
   if(score)found.push({i:i,score:score});
  }
  found.sort(function(a,b){return b.score-a.score||a.i-b.i});
  out.innerHTML=found.length?'<p class="mut b131-result-note">'+(topic?'نتائج البحث في موضوع: '+topic.name:'نتائج مطابقة لألفاظ البحث')+' — لا تمثل هذه القائمة حصرًا لكل الآيات ذات الصلة.</p>'+found.map(function(x){var r=A[x.i];return '<div class="rr b131-topic-result" data-p="'+r[2]+'" data-i="'+x.i+'"><div class="zk">'+r[4]+'</div><span class="mut">'+ref(x.i)+' · الجزء '+di(r[3])+' · الصفحة '+di(r[2])+'</span></div>'}).join(""):'<p class="mut">لم نعثر على آيات مطابقة في نص الرواية المختارة. جرّب كلمة أخرى.</p>';
 }
 function search(v){""", "insert topic engine")

once('var h=\\'<div class="rdr"><button class="btn" data-m="s">السور</button><button class="btn" data-m="j">الأجزاء</button><button class="btn" data-m="f">🔍 بحث</button><button class="btn" data-m="b">🔖 علاماتي</button>',
     'var h=\\'<div class="rdr"><button class="btn" data-m="s">السور</button><button class="btn" data-m="j">الأجزاء</button><button class="btn" data-m="f">🔍 بحث</button><button class="btn" data-m="t">🧭 مواضيع</button><button class="btn" data-m="b">🔖 علاماتي</button>',
     "reader panel topic tab")

once('if(mode==="f")h+=\\'<input id="rsq" placeholder="ابحث عن آية أو اكتب 2:255 للوصول المباشر…" style="width:100%;margin:8px 0"><div id="rsr"></div>\\';',
     'if(mode==="f")h+=\\'<input id="rsq" placeholder="ابحث عن آية أو اكتب 2:255 للوصول المباشر…" style="width:100%;margin:8px 0"><div id="rsr"></div>\\';\\n  if(mode==="t")h+=\\'<div class="b131-topic-intro"><b>🧭 مساعد البحث الموضوعي في القرآن</b><p class="mut">يبحث مباشرة في نص المصحف المحفوظ على جهازك، ويعرض الآيات مع مراجعها. التوسعات الموضوعية تقترح ألفاظًا قريبة ولا تُعد تفسيرًا أو فتوى.</p><div class="b131-topic-chips">\\'+TOPICS.map(function(t){return \\'<button class="btn" type="button" data-topic="\\'+t.name+\\'">\\'+t.name+\\'</button>\\'}).join("")+\\'</div><input id="rtopq" type="search" placeholder="ابحث بكلمة من القرآن أو موضوع…" style="width:100%;margin:8px 0"><div id="rtopr"></div></div>\\';',
     "topic panel content")

once('if(mode==="f"){var q=$$("rsq");q.focus();q.oninput=function(){search(q.value)}}',
     'if(mode==="f"){var q=$$("rsq");q.focus();q.oninput=function(){search(q.value)}}\\n  if(mode==="t"){var tq=$$("rtopq");if(tq){tq.focus();tq.oninput=function(){topicSearch(tq.value)}}}',
     "topic search binding")

once('$$("rdm").onclick=function(){panel("b")};',
     '$$("rdm").onclick=function(){panel("b")};$$("rdtopic").onclick=function(){panel("t")};',
     "reader topic toolbar handler")

once('pn.addEventListener("click",function(e){var m=e.target.closest("[data-m]"),r=e.target.closest(".rr");\\n  if(m)return panel(m.dataset.m);',
     'pn.addEventListener("click",function(e){var m=e.target.closest("[data-m]"),r=e.target.closest(".rr"),topic=e.target.closest("[data-topic]");\\n  if(m)return panel(m.dataset.m);if(topic){var input=$$("rtopq");if(input){input.value=topic.dataset.topic;topicSearch(topic.dataset.topic)}return}',
     "topic chip handler")

once('<button type="button" class="btn" data-b130-view="quran" data-b130-target="#qrd">📖 المصحف</button>',
     '<button type="button" class="btn" data-b130-view="quran" data-b130-target="#qrd" data-b131-topics="1">🧭 مساعد القرآن</button><button type="button" class="btn" data-b130-view="quran" data-b130-target="#qrd">📖 المصحف</button>',
     "home Quran assistant shortcut")

once('<link rel="stylesheet" href="build130-suite.css">',
     '<link rel="stylesheet" href="build130-suite.css">\\n<link rel="stylesheet" href="build131.css">',
     "Build 131 stylesheet load")
html.write_text(s, encoding="utf-8")

suite = root / "www/build130-suite.js"
js = suite.read_text(encoding="utf-8")
old = "window.setTimeout(function(){var e=target?$(target):null;if(e&&e.scrollIntoView){try{e.scrollIntoView({behavior:cfg.motion?'auto':'smooth',block:'start'})}catch(_){e.scrollIntoView(true)}}},180);"
if js.count(old) != 1:
    raise SystemExit("home shortcut jump insertion point mismatch")
js = js.replace(old, old + "if(b.dataset.b131Topics==='1')window.setTimeout(function(){if(window.__rafiqOpenReaderPanel)window.__rafiqOpenReaderPanel(\\"t\\")},260);", 1)
suite.write_text(js, encoding="utf-8")

css = """/* Build 131 Quran topic assistant */
.b131-topic-intro{padding:10px 4px}.b131-topic-intro p{font-size:13px;line-height:1.7;margin:5px 0 9px}.b131-topic-chips{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0}.b131-topic-chips .btn{margin:0;min-height:38px;padding:7px 10px;font-size:13px}.b131-topic-result{display:block;padding:12px 10px;margin:7px 0;border:1px solid var(--bd);border-radius:12px;cursor:pointer}.b131-topic-result .zk{white-space:normal;line-height:1.9;font-size:18px}.b131-topic-result .mut{display:block;font-size:12px;margin-top:6px}.b131-result-note{font-size:12px;line-height:1.6;margin:8px 3px}
"""
(root / "www/build131.css").write_text(css, encoding="utf-8")

pkg = json.loads(pkgp.read_text(encoding="utf-8"))
pkg["release"]["androidVersionCode"] = 131
verify_cmd = "node scripts/test-build131-quran-assistant.js"
if verify_cmd not in pkg["scripts"]["verify"]:
    pkg["scripts"]["verify"] += " && " + verify_cmd
pkgp.write_text(json.dumps(pkg, ensure_ascii=False, indent=2) + "\\n", encoding="utf-8")

updates = {
 "scripts/verify-project.js": [("androidVersionCode !== 130","androidVersionCode !== 131"),("Android versionCode 130","Android versionCode 131")],
 "scripts/test-release-integrity.js": [("androidVersionCode !== 130","androidVersionCode !== 131"),("v1 / 130","v1 / 131")],
 "scripts/test-build130-mushaf-zakat.js": [("androidVersionCode !== 130","androidVersionCode !== 131"),("v1 / 130","v1 / 131")],
 "scripts/test-build128-fixes.js": [("androidVersionCode!==130","androidVersionCode!==131"),("v1 / 130","v1 / 131")],
 "scripts/test-native-media-contract.js": [("androidVersionCode !== 130","androidVersionCode !== 131"),("v1 / 130","v1 / 131")],
 "scripts/test-app-experience.js": [("androidVersionCode !== 130","androidVersionCode !== 131"),("v1 / 130","v1 / 131")],
 "scripts/test-build129-reminders.js": [("androidVersionCode !== 130","androidVersionCode !== 131"),("version code must be 130","version code must be 131")],
 "scripts/test-build116-hardening.js": [("androidVersionCode !== 130","androidVersionCode !== 131"),("versionCode must be 130","versionCode must be 131")],
 "scripts/test-daily-rewards.js": [("androidVersionCode!==130","androidVersionCode!==131"),("versionCode 130","versionCode 131")]
}
for rel, pairs in updates.items():
    p = root / rel
    text = p.read_text(encoding="utf-8")
    for a,b in pairs:
        text = text.replace(a,b)
    p.write_text(text, encoding="utf-8")

test = r'''\"use strict\";
const fs=require(\"fs\"),path=require(\"path\"),vm=require(\"vm\");
const root=path.resolve(__dirname,\"..\");
const read=p=>fs.readFileSync(path.join(root,p),\"utf8\");
const fail=m=>{throw new Error(\"Build 131 Quran assistant contract: \"+m)};
const html=read(\"www/index.html\"),suite=read(\"www/build130-suite.js\"),css=read(\"www/build131.css\"),pkg=JSON.parse(read(\"package.json\"));
if(pkg.release?.androidVersionCode!==131)fail(\"release versionCode must be 131\");
for(const token of ['id=\"rdtopic\"','data-m=\"t\"','id=\"rtopq\"','id=\"rtopr\"','data-topic=','data-b131-topics=\"1\"','href=\"build131.css\"'])if(!html.includes(token))fail(\"missing UI feature \"+token);
for(const token of ['function topicSearch(raw)','var TOPICS=','panel(\"t\")','window.__rafiqOpenReaderPanel=function(mode)'])if(!html.includes(token))fail(\"missing local topic engine \"+token);
if(!suite.includes('b131Topics')||!suite.includes('window.__rafiqOpenReaderPanel(\"t\")'))fail(\"home assistant shortcut is not wired\");
if(!css.includes('.b131-topic-result')||!css.includes('.b131-topic-chips'))fail(\"topic UI styles missing\");
const match=html.match(/var TOPICS=(\\[[\\s\\S]*?\\]);\\n function topicSearch/);
if(!match)fail(\"topic definitions could not be extracted\");
const topics=vm.runInNewContext(match[1]);
if(!Array.isArray(topics)||topics.length<10)fail(\"topic index is incomplete\");
const normalize=s=>s.replace(/[\\u0640\\u064B-\\u065F\\u0670\\u06D6-\\u06ED]/g,\"\").replace(/[\\u0671\\u0623\\u0625\\u0622]/g,\"ا\").replace(/ة/g,\"ه\").replace(/ى/g,\"ي\").replace(/ا/g,\"\");
for(const file of [\"www/quran-data.js\",\"www/warsh-data.js\"]){
 const ctx={window:{}};vm.runInNewContext(read(file),ctx,{timeout:10000});
 const a=(file.includes(\"warsh\")?ctx.window.QURAN_WARSH:ctx.window.QURAN)?.a;
 if(!Array.isArray(a)||a.length!==6236)fail(file+\" must contain 6,236 ayahs\");
 for(let i=0;i<a.length;i++){const r=a[i];if(!Array.isArray(r)||r.length<5||!Number.isInteger(r[0])||r[0]<1||r[0]>114||!Number.isInteger(r[1])||r[1]<1||!Number.isInteger(r[2])||r[2]<1||r[2]>604||!Number.isInteger(r[3])||r[3]<1||r[3]>30||typeof r[4]!==\"string\"||!r[4].trim())fail(file+\" malformed ayah index \"+i);}
 for(const topic of topics){const terms=topic.terms.map(normalize).filter(x=>x.length>=2);const count=a.filter(r=>terms.some(t=>normalize(r[4]).includes(t))).length;if(count<1)fail(file+\" topic has no matching ayah: \"+topic.name);}
}
console.log(\"Build 131 Quran assistant OK: local topic search, home integration, 6,236-ayah Hafs/Warsh data and matching topic terms.\");
'''
(root / "scripts/test-build131-quran-assistant.js").write_text(test, encoding="utf-8")
(root / "RELEASE_NOTES_V1_BUILD131.md").write_text("""# Build 131 — Quran topic assistant

- Add a local Quran topic assistant inside the Mushaf reader.
- Search actual ayah text in the currently selected recitation, Hafs or Warsh.
- Add curated topic prompts with Arabic synonym terms; each result links to the original ayah and its surah/page/juz reference.
- Label topic results clearly as word matches and not a complete thematic tafsir, fatwa, or AI-generated religious answer.
- Add direct access from the home dashboard and reader toolbar.
- Preserve both source Quran datasets byte-for-byte; no online dependency for the topic search.
- Keep release shrink/minify settings unchanged for stability.
""", encoding="utf-8")
print("Build 131 Quran assistant patch applied.")
