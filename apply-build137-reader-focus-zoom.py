#!/usr/bin/env python3
"""Build 137: immersive comfortable Mushaf mode and working persisted font zoom."""
from pathlib import Path
import json
import sys

root = Path(sys.argv[1]).resolve()
www = root / "www"
scripts = root / "scripts"
index_path = www / "index.html"
v5_path = www / "v5.js"
index = index_path.read_text(encoding="utf-8")
v5 = v5_path.read_text(encoding="utf-8")

if 'href="build136.css"' not in index:
    raise SystemExit("Build136 stylesheet anchor missing")
if 'href="build137.css"' not in index:
    index = index.replace(
        '<link rel="stylesheet" href="build136.css">',
        '<link rel="stylesheet" href="build136.css">\n<link rel="stylesheet" href="build137.css">', 1)

old_footer = '<div id="rpf" class="b135-page-footer"><span id="rppg" class="b135-page-medallion" aria-live="polite" aria-label="رقم الصفحة"></span></div>'
new_footer = '<div id="rpf" class="b135-page-footer"><button class="btn" id="b137-exit-focus" type="button" aria-label="إظهار أدوات المصحف">إظهار الأدوات</button><span id="rppg" class="b135-page-medallion" aria-live="polite" aria-label="رقم الصفحة"></span></div>'
if old_footer in index:
    index = index.replace(old_footer, new_footer, 1)
elif new_footer not in index:
    raise SystemExit("Build135 page footer anchor missing")

old_nav = '<div class="rdr" id="rdn"><button class="btn" id="rpv">▶ السابقة</button><input id="rpg" type="number" min="1" max="604" style="width:84px;text-align:center"><button class="btn" id="rnx">التالية ◀</button></div>'
new_nav = '<div class="rdr" id="rdn"><button class="btn" id="rpv">▶ السابقة</button><input id="rpg" type="number" min="1" max="604" style="width:84px;text-align:center"><button class="btn" id="rnx">التالية ◀</button><button class="btn b137-focus-zoom" id="b137-zoom-out" type="button" aria-label="تصغير خط المصحف">أ−</button><button class="btn b137-focus-zoom" id="b137-zoom-in" type="button" aria-label="تكبير خط المصحف">أ+</button></div>'
if old_nav in index:
    index = index.replace(old_nav, new_nav, 1)
elif new_nav not in index:
    raise SystemExit("Reader navigation row anchor missing")

# Comfortable layout becomes a true immersive reading mode; no extra font state is owned by v5.js.
old_v5 = '''  var layout=st.get("rd_layout","mushaf");if(layout!=="mushaf"&&layout!=="comfortable")layout="mushaf";rd.setAttribute("data-layout",layout);
  var layoutButton=$$("rdl");function syncLayoutButton(){if(!layoutButton)return;layoutButton.textContent=layout==="mushaf"?"عرض مريح":"عرض المصحف";layoutButton.setAttribute("aria-pressed",layout==="mushaf"?"true":"false")}
  if(layoutButton)layoutButton.addEventListener("click",function(){layout=layout==="mushaf"?"comfortable":"mushaf";rd.setAttribute("data-layout",layout);st.set("rd_layout",layout);syncLayoutButton()});syncLayoutButton();'''
new_v5 = '''  var layout=st.get("rd_layout","mushaf");if(layout!=="mushaf"&&layout!=="comfortable")layout="mushaf";rd.setAttribute("data-layout",layout);
  var layoutButton=$$("rdl"),focus=st.get("rd_focus",layout==="comfortable")===true,exitFocus=$$("b137-exit-focus");
  function syncFocus(){rd.classList.toggle("b137-focus-reading",focus);st.set("rd_focus",focus);if(exitFocus)exitFocus.setAttribute("aria-hidden",focus?"false":"true")}
  function syncLayoutButton(){if(!layoutButton)return;layoutButton.textContent=layout==="mushaf"?"عرض مريح بملء الشاشة":"عرض المصحف";layoutButton.setAttribute("aria-pressed",layout==="comfortable"?"true":"false")}
  syncFocus();
  if(layoutButton)layoutButton.addEventListener("click",function(){layout=layout==="mushaf"?"comfortable":"mushaf";rd.setAttribute("data-layout",layout);st.set("rd_layout",layout);focus=layout==="comfortable";syncFocus();syncLayoutButton()});syncLayoutButton();
  if(exitFocus)exitFocus.onclick=function(){focus=false;syncFocus()};
  window.__rafiqReaderFocusState=function(){return focus};'''
if old_v5 in v5:
    v5 = v5.replace(old_v5, new_v5, 1)
elif new_v5 not in v5:
    raise SystemExit("Reader layout handler anchor missing in v5.js")

# Zoom handlers live in the main Quran reader closure in index.html.
old_zoom_candidates = [
    '$$("rdf1").onclick=function(){fs=Math.max(18,fs-2);st.set("rd_fs",fs);render(cur)};$$ ("rdf2").onclick=function(){fs=Math.min(44,fs+2);st.set("rd_fs",fs);render(cur)};',
    '$$("rdf1").onclick=function(){fs=Math.max(18,fs-2);st.set("rd_fs",fs);render(cur)}; $$("rdf2").onclick=function(){fs=Math.min(44,fs+2);st.set("rd_fs",fs);render(cur)};',
    '$$("rdf1").onclick=function(){fs=Math.max(18,fs-2);st.set("rd_fs",fs);render(cur)};$$("rdf2").onclick=function(){fs=Math.min(44,fs+2);st.set("rd_fs",fs);render(cur)};'
]
zoom_old = next((x for x in old_zoom_candidates if x in index), None)
if zoom_old is None:
    raise SystemExit("Existing zoom handler anchor missing in index.html")
zoom_new = '''function changeFontSize(delta){fs=Math.max(18,Math.min(44,fs+(Number(delta)||0)));fs=Math.round(fs/2)*2;st.set("rd_fs",fs);rp.style.setProperty("--b137-font-size",fs+"px");return fs}
 window.__rafiqReaderZoom=function(delta){return changeFontSize(delta)};
 $$("rdf1").onclick=function(){changeFontSize(-2)};$$("rdf2").onclick=function(){changeFontSize(2)};
 var b137zo=$$("b137-zoom-out"),b137zi=$$("b137-zoom-in");if(b137zo)b137zo.onclick=function(){changeFontSize(-2)};if(b137zi)b137zi.onclick=function(){changeFontSize(2)};'''
index = index.replace(zoom_old, zoom_new, 1)

old_render_font = 'rp.style.fontSize=fs+"px";rd.scrollTop=0;'
new_render_font = 'rp.style.fontSize=fs+"px";rp.style.setProperty("--b137-font-size",fs+"px");rd.scrollTop=0;'
if old_render_font not in index:
    raise SystemExit("Quran render font-size anchor missing in index.html")
index = index.replace(old_render_font, new_render_font, 1)

index_path.write_text(index, encoding="utf-8")
v5_path.write_text(v5, encoding="utf-8")

pkg_path = root / "package.json"
pkg = json.loads(pkg_path.read_text(encoding="utf-8"))
if pkg.get("release", {}).get("androidVersionCode") != 136:
    raise SystemExit("Expected Build 136 base release")
pkg["release"]["androidVersionCode"] = 137
verify = pkg.get("scripts", {}).get("verify", "")
if "test-build137-reader-focus-zoom.js" not in verify:
    verify += " && node scripts/test-build137-reader-focus-zoom.js"
pkg["scripts"]["verify"] = verify
pkg_path.write_text(json.dumps(pkg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

# The inherited verification suite pins the current build identity in several test contracts.
# Advance those assertions so the complete regression suite remains runnable on Build 137.
for test_file in scripts.glob("*.js"):
    source = test_file.read_text(encoding="utf-8")
    updated = source.replace("androidVersionCode !== 136", "androidVersionCode !== 137")
    updated = updated.replace("androidVersionCode!==136", "androidVersionCode!==137")
    updated = updated.replace("androidVersionCode === 136", "androidVersionCode === 137")
    updated = updated.replace("androidVersionCode===136", "androidVersionCode===137")
    if test_file.name == "verify-project.js":
        updated = updated.replace("Android versionCode 136", "Android versionCode 137")
    if updated != source:
        test_file.write_text(updated, encoding="utf-8")

print("Build 137 source patch applied: immersive comfortable reader and working zoom controls.")
