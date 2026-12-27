#!/usr/bin/env python3
"""Apply Build 132 Quran search and khatma progress improvements."""
from pathlib import Path
import json, re, sys

root = Path(sys.argv[1]).resolve()
html_path = root / "www/index.html"
html = html_path.read_text(encoding="utf-8")
engine = r'''var TOPICS=[
  {name:"الصبر والثبات",keys:["الابتلاء","قوة التحمل","الصابرون"],terms:["الصبر","اصبر","صابرين","صبروا","صابرات","ابتلاء","يصبر"]},
  {name:"الرحمة والمغفرة",keys:["رحمة الله","العفو الإلهي"],terms:["رحمة","الرحمن","الرحيم","ارحم","غفور","مغفرة","يغفر","عفو"]},
  {name:"التوبة والاستغفار",keys:["الرجوع إلى الله","طلب المغفرة"],terms:["توبة","توبوا","استغفر","غفار","التواب","يغفر","تواب"]},
  {name:"الرزق والتوكل",keys:["طلب الرزق","الثقة بالله"],terms:["رزق","يرزق","رزاق","توكل","متوكلين","رزقا","كفى بالله"]},
  {name:"الدعاء والذكر",keys:["الأذكار","الاستجابة","مناجاة الله"],terms:["ادع","دعاء","دعوا","اذكر","ذكر","يسبح","استجب","الداع"]},
  {name:"الشكر والنعم",keys:["الحمد","نعم الله"],terms:["اشكر","شكور","شكر","نعمة","انعم","يزيدنكم","الحمد"]},
  {name:"الوالدان والأسرة",keys:["بر الوالدين","الأبناء","العائلة"],terms:["الوالدين","والديه","والدينا","امهاتكم","ازواجكم","زوجاتكم","ابناؤكم","الاسرة"]},
  {name:"الأخلاق والإحسان",keys:["حسن الخلق","الرفق","الصدق"],terms:["احسان","محسنين","عدل","صدق","صادقين","امانة","عفو","كاظمين"]},
  {name:"الصلاة والعبادة",keys:["إقامة الصلاة","السجود","الخشوع"],terms:["الصلاة","صلوة","اقيموا","سجود","راكعين","اعبدوا","قانتين"]},
  {name:"الإنفاق والصدقة",keys:["الزكاة","مساعدة الفقراء","الصدقات"],terms:["انفقوا","ينفقون","صدقة","صدقات","زكاة","اموالهم","المساكين"]},
  {name:"الجنة والآخرة",keys:["النعيم","دار الآخرة","الفردوس"],terms:["الجنة","جنات","الفردوس","نعيم","الاخرة","المتقين"]},
  {name:"النار والتحذير",keys:["جهنم","العذاب","الوقاية من النار"],terms:["النار","جهنم","سعير","جحيم","عذاب","خالدين"]},
  {name:"الهداية والقرآن",keys:["الهدى","الهداية","الضلال والهدى"],terms:["هدى","يهدي","مهتدين","رشاد","القرآن","الفرقان"]},
  {name:"العلم والحكمة",keys:["طلب العلم","التعلم","التفكر"],terms:["علم","يعلمون","عليم","حكمة","حكيم","يتفكرون"]},
  {name:"العدل والحقوق",keys:["الإنصاف","القسط","حقوق الناس"],terms:["عدل","اعدلوا","قسط","مقسطين","شهادة","بالقسط","تظلمون"]},
  {name:"الأمانة والوفاء",keys:["العهود","الوفاء بالعهد","الميثاق"],terms:["امانات","عهد","اوفوا","ميثاق","نقضوا","الامانة"]},
  {name:"الزواج والمودة",keys:["الزوجان","المودة والرحمة","الحياة الزوجية"],terms:["ازواج","مودة","سكن","نكاح","نساءكم","محصنات"]},
  {name:"الصيام ورمضان",keys:["شهر رمضان","الصائمون","الصوم"],terms:["الصيام","صياما","الصائمين","رمضان","كتب عليكم الصيام"]},
  {name:"الحج والعمرة",keys:["مناسك الحج","البيت الحرام","الصفا والمروة"],terms:["الحج","العمرة","عرفات","الصفا","المروة","البيت"]},
  {name:"اليتيم والمحتاج",keys:["رعاية اليتيم","المساكين","الفقراء"],terms:["يتيم","اليتامى","المسكين","فقراء","ابن السبيل","السائل"]},
  {name:"التفكر في الخلق",keys:["آيات الكون","التدبر","خلق السماوات والأرض"],terms:["يتفكرون","يتدبرون","خلق السماوات","ينظرون","آيات"]},
  {name:"الخوف والرجاء",keys:["الخشية","الرجاء في الله","الخوف من الله"],terms:["يخافون","خافوا","يرجون","خوف","رغبا"]},
  {name:"النصر والفرج",keys:["الفرج بعد الشدة","النصر من الله","الفتح"],terms:["نصر","ينصر","فتح","فرج","مستضعفين"]},
  {name:"الشيطان والاستعاذة",keys:["وسوسة الشيطان","إبليس","الاستعاذة بالله"],terms:["الشيطان","ابليس","وسوس","نزغ","استعذ"]},
  {name:"الشفاء والمرض",keys:["الشفاء من الله","المرض","العافية"],terms:["شفاء","يشفي","مرض","مريض","سقم"]},
  {name:"الليل والنهار والوقت",keys:["أوقات اليوم","الليل","النهار"],terms:["ليل","نهار","الفجر","العصر","ضحى"]}
 ];
 function topicSearch(raw){
  var out=$$("rtopr"),rawText=String(raw||"").trim(),q=nq(rawText);if(!out)return;
  if(q.length<2){out.innerHTML='<p class="mut">اختر موضوعًا أو اكتب كلمة أو أكثر للبحث داخل آيات المصحف.</p>';return}
  if(!N)N=A.map(function(r){return nq(r[4])});
  var topic=TOPICS.find(function(t){return [t.name].concat(t.keys||[]).some(function(k){var x=nq(k);return x.length>=2&&(x===q||x.indexOf(q)>=0||q.indexOf(x)>=0)})});
  var terms=topic?topic.terms.map(nq).filter(function(x){return x.length>=2}):[];
  var tokens=topic?[]:rawText.split(/\s+/).map(nq).filter(function(x){return x.length>=2});
  var found=[];
  for(var i=0;i<N.length;i++){
   var score=0;
   if(topic){terms.forEach(function(term){if(N[i].indexOf(term)>=0)score+=term.length>4?3:2})}
   else{
    var matched=0;tokens.forEach(function(term){if(N[i].indexOf(term)>=0)matched++});
    if(matched){score=matched*3;if(tokens.length>1&&matched===tokens.length)score+=5;if(q.length>3&&N[i].indexOf(q)>=0)score+=7}
   }
   if(score)found.push({i:i,score:score});
  }
  found.sort(function(a,b){return b.score-a.score||a.i-b.i});found=found.slice(0,40);
  out.innerHTML=found.length?'<p class="mut b131-result-note">'+(topic?'نتائج البحث في موضوع: '+topic.name:'نتائج مطابقة لكلمات البحث')+' ('+found.length+') — هذه مطابقة لألفاظ في نص المصحف، وليست حصرًا لكل الآيات ذات الصلة أو تفسيرًا للآيات.</p>'+found.map(function(x){var r=A[x.i];return '<div class="rr b131-topic-result" data-p="'+r[2]+'" data-i="'+x.i+'"><div class="zk">'+r[4]+'</div><span class="mut">'+ref(x.i)+' · الجزء '+di(r[3])+' · الصفحة '+di(r[2])+'</span></div>'}).join(""):'<p class="mut">لم نعثر على آيات مطابقة. جرّب كلمة أقصر أو اختر موضوعًا من القائمة.</p>';
 }
 function search(v){'''
pat = re.compile(r'var TOPICS=\[[\s\S]*?\n \];\n function topicSearch\(raw\)\{[\s\S]*?\n \}\n function search\(v\)\{')
html, count = pat.subn(lambda _: engine, html, count=1)
if count != 1: raise SystemExit(f"Topic search insertion point mismatch: {count}")
html_path.write_text(html, encoding="utf-8")

kp = root / "www/v12.js"
k = kp.read_text(encoding="utf-8")
old = 'var n=p.days,today=dn(new Date())-p.start,idx=Math.min(n-1,Math.max(0,today)),dk=Object.keys(p.done),pages=0,st=0,first=-1,i;\n   dk.forEach(function(k){var q=rng(+k,n);pages+=q[1]-q[0]+1});'
new = 'var n=p.days,today=dn(new Date())-p.start,idx=Math.min(n-1,Math.max(0,today)),dk=Object.keys(p.done),pages=0,completedDays=0,remainingPages=TOT,st=0,first=-1,i;\n   dk.forEach(function(k){var day=+k;if(isFinite(day)&&Math.floor(day)===day&&day>=0&&day<n&&p.done[k]){var q=rng(day,n);pages+=q[1]-q[0]+1;completedDays++}});remainingPages=Math.max(0,TOT-pages);'
if k.count(old) != 1: raise SystemExit("Khatma progress calculation anchor mismatch")
k = k.replace(old, new, 1)
old = '[7,10,15,20,30,60,90].map(function(n){return\'<option value="\'+n+\'"\'+(n===30?" selected":"")+\'>خلال \'+n+\' يومًا</option>\'}).join("")'
new = '[5,7,10,15,20,30,40,60,90,120,180].map(function(n){return\'<option value="\'+n+\'"\'+(n===30?" selected":"")+\'>خلال \'+n+\' يومًا</option>\'}).join("")'
if k.count(old) != 1: raise SystemExit("Khatma duration selector anchor mismatch")
k = k.replace(old, new, 1)
old = '\'<small class="v12s">🔥 سلسلة \'+st+\' يوم</small>'
new = '\'<small class="v12s">🔥 سلسلة \'+st+\' يوم</small><small class="v12meta">✅ أنجزت \'+completedDays+\' من \'+n+\' وردًا · متبقّي \'+remainingPages+\' صفحة</small>'
if k.count(old) != 1: raise SystemExit("Khatma progress display anchor mismatch")
k = k.replace(old, new, 1)
kp.write_text(k, encoding="utf-8")

cssp = root / "www/v12.css"
css = cssp.read_text(encoding="utf-8")
if ".v12meta" not in css: css += "\n#v12 .v12meta{display:block;font-size:11px;line-height:1.8;color:var(--mut);margin-top:4px}\n"
cssp.write_text(css, encoding="utf-8")

pp = root / "package.json"
pkg = json.loads(pp.read_text(encoding="utf-8"))
pkg.setdefault("release", {})["androidVersionCode"] = 132
cmd = "node scripts/test-build132-enhancements.js"
verify = pkg["scripts"]["verify"].split(" && ")
if cmd not in verify: verify.append(cmd)
pkg["scripts"]["verify"] = " && ".join(verify)
pp.write_text(json.dumps(pkg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

for rel in [
 "scripts/verify-project.js","scripts/test-build116-hardening.js",
 "scripts/test-build128-fixes.js","scripts/test-build129-reminders.js",
 "scripts/test-app-experience.js","scripts/test-release-integrity.js",
 "scripts/test-native-media-contract.js","scripts/test-daily-rewards.js",
 "scripts/test-build130-mushaf-zakat.js","scripts/test-build131-quran-assistant.js"
]:
 p = root / rel
 s = p.read_text(encoding="utf-8")
 s = re.sub(r'(androidVersionCode\s*!==?\s*)131\b', r'\g<1>132', s)
 s = s.replace("Android versionCode 131", "Android versionCode 132")
 s = s.replace("must be 131", "must be 132")
 s = s.replace("/ 131", "/ 132")
 s = s.replace("1.0.0 / v1 / 131", "1.0.0 / v1 / 132")
 p.write_text(s, encoding="utf-8")

(root / "RELEASE_NOTES_V1_BUILD132.md").write_text(
 """# Build 132 — Expanded Quran search and khatma progress

- Expand the Quran topic index with 14 additional search categories and Arabic aliases.
- Search by multiple words, rank exact phrase matches higher, and keep the results tied to the selected Hafs or Warsh text.
- Keep the search fully offline and clearly label results as text matches, not tafsir or fatwa.
- Improve the existing khatma card with more duration choices and a count of completed daily portions and remaining pages.
- Preserve the Quran source datasets, adhan behavior, and existing reminder preferences.
""", encoding="utf-8")
print("Build 132 enhancements applied.")
