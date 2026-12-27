#!/usr/bin/env python3
"""Apply the low-risk Build 130 experience/accessibility polish."""
from __future__ import annotations
import json
import sys
from pathlib import Path


def replace_once(path: Path, old: str, new: str, label: str) -> None:
    data = path.read_text(encoding="utf-8")
    count = data.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected one insertion point, found {count}")
    path.write_text(data.replace(old, new, 1), encoding="utf-8")


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit("usage: apply-build130-suite.py PROJECT_DIR")
    root = Path(sys.argv[1]).resolve()
    html = root / "www/index.html"
    package = root / "package.json"
    if not html.is_file() or not package.is_file():
        raise SystemExit("Build 130 project files were not found")

    quick = '''  <section class="card b130-quick" id="b130-quick" aria-label="وصول سريع">
   <div class="b130-quick-head"><b>وصول سريع</b><small>انتقل مباشرة إلى ما تحتاجه</small></div>
   <div class="b130-quick-grid">
    <button type="button" class="btn" data-b130-view="quran" data-b130-target="#qrd">📖 المصحف</button>
    <button type="button" class="btn" data-b130-view="quran" data-b130-target="#v23r">🎧 الاستماع</button>
    <button type="button" class="btn" data-b130-view="adhkar" data-b130-target="#atabs">📿 الأذكار</button>
    <button type="button" class="btn" data-b130-view="tools" data-b130-target="#qa">🧭 القبلة</button>
    <button type="button" class="btn" data-b130-view="tools" data-b130-target="#zakatCard">🪙 الزكاة</button>
   </div>
  </section>
'''
    replace_once(html, '  <div class="hero">', quick + '  <div class="hero">', "home quick actions")

    tafsir = '''  <section class="card b130-tafsir" id="b130-tafsir">
   <div class="b130-section-head"><b>📚 التفسير وعلوم القرآن</b><small>مصادر خارجية موثوقة</small></div>
   <p class="mut">افتح التفسير الذي تختاره من مصدره الأصلي. هذه الروابط تحتاج إلى اتصال بالإنترنت، ولا تغيّر نص المصحف أو روايته داخل التطبيق.</p>
   <div class="b130-source-list">
    <a class="btn" href="https://quran.ksu.edu.sa/m.php?l=ar" target="_blank" rel="noopener noreferrer">آيات — جامعة الملك سعود</a>
    <a class="btn" href="https://quran.com/ar/tafsirs" target="_blank" rel="noopener noreferrer">التفاسير — Quran.com</a>
    <a class="btn" href="https://www.altafsir.com/" target="_blank" rel="noopener noreferrer">موقع التفسير — آل البيت</a>
   </div>
   <small class="mut">قد تختلف مناهج المفسرين؛ راجع اسم التفسير ومؤلفه، واستفتِ أهل العلم في المسائل العملية والخلافية.</small>
  </section>
'''
    replace_once(html, '  <div class="card"><b>📖 المصحف الكامل</b><br>', tafsir + '  <div class="card"><b>📖 المصحف الكامل</b><br>', "tafsir sources")

    replace_once(
        html,
        '<button class="btn" id="qc">تفعيل البوصلة</button></div></div>',
        '<button class="btn" id="qc">تفعيل البوصلة</button></div><p id="b130-qibla-note" class="mut b130-note">لأفضل دقة: أبعد الهاتف عن المعادن والمغناطيس، واجعله أفقيًا ثم حرّكه برسم رقم 8. زاوية القبلة المعروضة محسوبة من الشمال، ويمكن الاستفادة منها عند تعذّر حساس البوصلة.</p></div>',
        "qibla calibration note",
    )
    replace_once(html, 'var head=null,qb=0;', 'var head=null,qb=0,compassListening=false;', "qibla listener state")
    replace_once(
        html,
        '$("#qc").onclick=async()=>{try{if(window.DeviceOrientationEvent&&DeviceOrientationEvent.requestPermission){if(await DeviceOrientationEvent.requestPermission()!="granted")return}',
        '$("#qc").onclick=async()=>{try{if(compassListening)return;if(window.DeviceOrientationEvent&&DeviceOrientationEvent.requestPermission){if(await DeviceOrientationEvent.requestPermission()!="granted")return}',
        "qibla duplicate-listener guard",
    )
    replace_once(
        html,
        'window.addEventListener("ondeviceorientationabsolute" in window?"deviceorientationabsolute":"deviceorientation",h,true)}catch(e){}};',
        'window.addEventListener("ondeviceorientationabsolute" in window?"deviceorientationabsolute":"deviceorientation",h,true);compassListening=true;$("#qc").textContent="البوصلة مفعّلة ✓"}catch(e){}};',
        "qibla listener activation state",
    )

    replace_once(html, '<link rel="stylesheet" href="build130.css">', '<link rel="stylesheet" href="build130.css">\n<link rel="stylesheet" href="build130-suite.css">', "suite stylesheet")
    replace_once(html, '<script src="v23.js"></script>', '<script src="v23.js"></script>\n<script src="build130-suite.js"></script>', "suite script")

    css = r'''/* Build 130 suite: accessibility and quick navigation */
.b130-quick{padding:12px 14px}.b130-quick-head,.b130-section-head{display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:8px}.b130-quick-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:7px}.b130-quick-grid .btn{margin:0;padding:9px 5px;font-size:13px;min-height:44px}.b130-tafsir{margin-top:12px}.b130-tafsir p{margin:7px 0 10px;font-size:13px}.b130-source-list{display:grid;grid-template-columns:1fr;gap:7px;margin:8px 0}.b130-source-list .btn{display:block;margin:0;text-align:center;text-decoration:none}.b130-note{font-size:12px;line-height:1.7;margin:10px 2px 0}.b130-access-row{display:flex;justify-content:space-between;align-items:center;gap:10px;padding:9px 0;border-bottom:1px solid var(--bd)}.b130-access-row label{flex:1}.b130-access-row select{width:46%;max-width:55%}.b130-access-help{font-size:12px;margin:0 0 8px}.b130-access-preview{border:1px dashed var(--bd);border-radius:12px;padding:10px;margin-top:9px;color:var(--mut);font-size:13px}
:root[data-b130-contrast="1"]{--mut:#45534b;--bd:#89978e}
:root[data-theme="dark"][data-b130-contrast="1"]{--mut:#d0ddd5;--bd:#75877c}
@media(prefers-color-scheme:dark){:root:not([data-theme="light"])[data-b130-contrast="1"]{--mut:#d0ddd5;--bd:#75877c}}
:root[data-b130-font="large"] .view{font-size:1.07rem}:root[data-b130-font="larger"] .view{font-size:1.13rem}
:root[data-b130-font="large"] #rp,:root[data-b130-font="large"] .q,:root[data-b130-font="large"] .zk,:root[data-b130-font="large"] .v23-hadith-text{font-size:1.12em!important}
:root[data-b130-font="larger"] #rp,:root[data-b130-font="larger"] .q,:root[data-b130-font="larger"] .zk,:root[data-b130-font="larger"] .v23-hadith-text{font-size:1.2em!important}
:root[data-b130-targets="1"] .btn,:root[data-b130-targets="1"] nav button,:root[data-b130-targets="1"] input,:root[data-b130-targets="1"] select,:root[data-b130-targets="1"] textarea{min-height:48px}
:root[data-b130-targets="1"] .btn{padding-block:11px}
:root[data-b130-motion="1"] *, :root[data-b130-motion="1"] *::before, :root[data-b130-motion="1"] *::after{animation-duration:.01ms!important;animation-iteration-count:1!important;transition-duration:.01ms!important;scroll-behavior:auto!important}
:root[data-b130-contrast="1"] :focus-visible{outline:3px solid var(--ac);outline-offset:2px}
@media(max-width:360px){.b130-quick-grid{grid-template-columns:repeat(2,minmax(0,1fr))}}
'''
    (root / "www/build130-suite.css").write_text(css, encoding="utf-8")

    js = r'''/* Build 130 suite: accessible controls, contextual study resources and home shortcuts. */
(function(){
 'use strict';
 var KEY='rafiq_accessibility_b130_v1',root=document.documentElement;
 function $(s){return document.querySelector(s)}
 function load(){try{var v=JSON.parse(localStorage.getItem(KEY)||'{}');return v&&typeof v==='object'?v:{}}catch(e){return{}}}
 var cfg=load();
 function apply(){
  root.dataset.b130Font=cfg.font==='large'||cfg.font==='larger'?cfg.font:'normal';
  root.dataset.b130Contrast=cfg.contrast?'1':'0';
  root.dataset.b130Targets=cfg.targets?'1':'0';
  root.dataset.b130Motion=cfg.motion?'1':'0';
 }
 function save(){try{localStorage.setItem(KEY,JSON.stringify(cfg))}catch(e){}apply()}
 apply();
 function accessCard(){
  var host=$('#v-settings');if(!host||$('#b130-access'))return;
  var c=document.createElement('section');c.className='card';c.id='b130-access';
  c.innerHTML='<h3 style="margin:0 0 6px">♿ سهولة الاستخدام</h3><p class="mut b130-access-help">خيارات للقراءة الأوضح والتحكم الأسهل. تحفظ محليًا على جهازك.</p>'+
   '<div class="b130-access-row"><label for="b130-font">حجم النص</label><select id="b130-font"><option value="normal">عادي</option><option value="large">كبير</option><option value="larger">كبير جدًا</option></select></div>'+
   '<div class="b130-access-row"><label for="b130-contrast">تباين أعلى</label><input id="b130-contrast" type="checkbox"></div>'+
   '<div class="b130-access-row"><label for="b130-targets">أزرار أكبر وأسهل للمس</label><input id="b130-targets" type="checkbox"></div>'+
   '<div class="b130-access-row"><label for="b130-motion">تقليل الحركة والمؤثرات</label><input id="b130-motion" type="checkbox"></div>'+
   '<div class="b130-access-preview" id="b130-access-preview">هذا مثال على شكل النص بعد تطبيق إعدادات سهولة الاستخدام.</div>';
  host.appendChild(c);
  var font=$('#b130-font'),contrast=$('#b130-contrast'),targets=$('#b130-targets'),motion=$('#b130-motion');
  font.value=root.dataset.b130Font;contrast.checked=!!cfg.contrast;targets.checked=!!cfg.targets;motion.checked=!!cfg.motion;
  font.onchange=function(){cfg.font=font.value;save()};
  contrast.onchange=function(){cfg.contrast=contrast.checked;save()};
  targets.onchange=function(){cfg.targets=targets.checked;save()};
  motion.onchange=function(){cfg.motion=motion.checked;save()};
 }
 function jump(view,target){
  var b=$('#nav button[data-v="'+view+'"]');if(b)b.click();
  window.setTimeout(function(){var e=target?$(target):null;if(e&&e.scrollIntoView){try{e.scrollIntoView({behavior:cfg.motion?'auto':'smooth',block:'start'})}catch(_){e.scrollIntoView(true)}}},180);
 }
 function homeShortcuts(){
  var card=$('#b130-quick');if(!card||card.dataset.ready==='1')return;card.dataset.ready='1';
  card.addEventListener('click',function(e){var b=e.target.closest('button[data-b130-view]');if(!b)return;jump(b.dataset.b130View,b.dataset.b130Target||'')});
 }
 function boot(){accessCard();homeShortcuts()}
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',boot,{once:true});else boot();
 var host=$('#v-settings');if(host&&window.MutationObserver){var mo=new MutationObserver(function(){if(!$('#b130-access'))accessCard()});mo.observe(host,{childList:true})}
 window.RafiqBuild130Suite={apply:apply,settings:function(){return Object.assign({},cfg)}};
})();
'''
    (root / "www/build130-suite.js").write_text(js, encoding="utf-8")

    test = r'''const fs = require('fs');
const path = require('path');
const root = path.join(__dirname, '..');
const html = fs.readFileSync(path.join(root, 'www/index.html'), 'utf8');
const js = fs.readFileSync(path.join(root, 'www/build130-suite.js'), 'utf8');
const css = fs.readFileSync(path.join(root, 'www/build130-suite.css'), 'utf8');
const fail = m => { throw new Error('Build 130 suite contract: ' + m); };
for (const token of ['b130-quick','data-b130-view="quran"','data-b130-view="adhkar"','data-b130-view="tools"','b130-tafsir','quran.ksu.edu.sa/m.php?l=ar','quran.com/ar/tafsirs','altafsir.com']) if (!html.includes(token)) fail('missing contextual resource or shortcut: ' + token);
for (const token of ['b130-access','b130-font','b130-contrast','b130-targets','b130-motion','rafiq_accessibility_b130_v1','scrollIntoView','MutationObserver']) if (!js.includes(token)) fail('missing accessible behavior: ' + token);
for (const token of ['data-b130-font="large"','data-b130-contrast="1"','data-b130-targets="1"','data-b130-motion="1"','focus-visible']) if (!css.includes(token)) fail('missing accessible style: ' + token);
if (!html.includes('b130-qibla-note') || !html.includes('compassListening=false') || !html.includes('if(compassListening)return')) fail('qibla calibration guidance or duplicate-listener protection is missing');
if ((html.match(/build130-suite\.js/g)||[]).length !== 1) fail('suite script must be loaded exactly once');
if ((html.match(/build130-suite\.css/g)||[]).length !== 1) fail('suite stylesheet must be loaded exactly once');
console.log('Build 130 suite OK: smart shortcuts, named tafsir sources, compass guidance, and persisted accessibility controls.');
'''
    (root / "scripts/test-build130-suite.js").write_text(test, encoding="utf-8")

    pkg = json.loads(package.read_text(encoding="utf-8"))
    verify = pkg.get("scripts", {}).get("verify", "")
    command = "node scripts/test-build130-suite.js"
    if command not in verify:
        pkg["scripts"]["verify"] = verify + (" && " if verify else "") + command
    package.write_text(json.dumps(pkg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("Build 130 suite applied: quick actions, external Tafsir references, Qibla calibration note, and accessibility options.")


if __name__ == "__main__":
    main()
