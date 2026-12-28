#!/usr/bin/env python3
"""Apply Build 153 stability corrections to a verified Build 152 source tree."""
from pathlib import Path
import json
import re
import sys
import hashlib

if len(sys.argv) != 2:
    raise SystemExit("usage: apply-build153.py PROJECT_DIR")
root = Path(sys.argv[1]).resolve()

def read(rel):
    p = root / rel
    if not p.is_file():
        raise SystemExit("Build 153 missing file: " + rel)
    return p.read_text(encoding="utf-8")

def write(rel, value):
    (root / rel).write_text(value, encoding="utf-8")

def once(value, old, new, label):
    count = value.count(old)
    if count != 1:
        raise SystemExit(f"Build 153 expected one {label}, found {count}")
    return value.replace(old, new, 1)

# 1) Navigation and target focus: no repeated tab clicks, forced layout or long glow.
v8 = read("www/v8.js")
a = v8.index(" function focusQuickTarget(el){")
b = v8.index(" window.goTab=goto;", a)
replacement = ''' function focusQuickTarget(el){
  if(!el||!el.isConnected)return false;
  try{el.scrollIntoView({behavior:"auto",block:"center",inline:"nearest"})}catch(e){try{el.scrollIntoView()}catch(x){}}
  el.classList.add("v8flash");
  if(el.__b153FocusTimer)clearTimeout(el.__b153FocusTimer);
  el.__b153FocusTimer=setTimeout(function(){el.classList.remove("v8flash");el.__b153FocusTimer=0},650);
  if(!el.hasAttribute("tabindex"))el.setAttribute("tabindex","-1");
  try{el.focus({preventScroll:true})}catch(e){}
  return true;
 }
 function goto(view,key){
  view=String(view||"").trim();
  var v=document.getElementById("v-"+view),b=nav&&nav.querySelector('button[data-v="'+view+'"]');
  if(!v||!b)return false;
  var changed=!b.classList.contains("on");
  if(changed)b.click();
  var attempts=0;
  function arrive(){
   if(!v.isConnected)return;
   if(!v.classList.contains("on")){
    if(attempts++<4){setTimeout(arrive,70);return}
    return;
   }
   if(!key){if(!changed)window.scrollTo({top:0,behavior:"auto"});return}
   var el=resolveQuickTarget(view,key);
   if(el&&v.contains(el)){focusQuickTarget(el);return}
   if(attempts++<4)setTimeout(arrive,70);
  }
  setTimeout(function(){requestAnimationFrame(arrive)},changed?70:0);
  return true;
 }
'''
v8 = v8[:a] + replacement + v8[b:]
v8 = once(v8, 'NEWS_VERSION="v1-build152"', 'NEWS_VERSION="v1-build153"', "What's New version")

# 2) Organize Settings/More once after all feature scripts mount, not twice at startup.
old = ' function organize(){var tv=$$("v-tools"),sv=$$("v-settings");if(!tv||!sv)return;'
new = ' var organized=false;\n function organize(){if(organized)return;var tv=$$("v-tools"),sv=$$("v-settings");if(!tv||!sv)return;'
v8 = once(v8, old, new, "idempotent organizer")
old = '  var old=tv.querySelector(".v8j");if(old)old.remove()}\n organize();setTimeout(organize,900);'
new = '''  var old=tv.querySelector(".v8j");if(old)old.remove();
  organized=true;
 }
 /* Wait until the remaining feature scripts have mounted their cards. */
 if("requestIdleCallback" in window)window.requestIdleCallback(organize,{timeout:1400});
 else setTimeout(organize,900);'''
v8 = once(v8, old, new, "deferred organizer")
write("www/v8.js", v8)

# 3) Remove virtual intrinsic sizing from the adhkar list and transform layers from view roots.
v7 = read("www/v7.css")
v7 = once(v7, "#alist .card{content-visibility:auto;contain-intrinsic-size:auto 150px}",
          "#alist .card{content-visibility:visible;contain-intrinsic-size:none}", "adhkar card sizing")
v7 = once(v7,
          ".view.on{animation:navFade .18s cubic-bezier(.22,.61,.36,1)!important;will-change:opacity,transform;transform:translate3d(0,4px,0)}",
          ".view.on{animation:navFade .12s ease-out!important;will-change:auto!important;transform:none!important}",
          "active view compositor layer")
v7 = once(v7,
          "@keyframes navFade{from{opacity:.72;transform:translate3d(0,4px,0)}to{opacity:1;transform:translate3d(0,0,0)}}",
          "@keyframes navFade{from{opacity:.94}to{opacity:1}}",
          "non-transform view fade")
v7 = once(v7,
          "nav{-webkit-backdrop-filter:none!important;backdrop-filter:none!important;background:color-mix(in srgb,var(--card) 96%,transparent)!important;will-change:transform}",
          "nav{-webkit-backdrop-filter:none!important;backdrop-filter:none!important;background:color-mix(in srgb,var(--card) 96%,transparent)!important;will-change:auto!important}",
          "navigation layer hint")
v7 = once(v7, "nav button,nav button svg{will-change:transform,color}",
          "nav button,nav button svg{will-change:auto!important}", "navigation child layer hints")
v7 = once(v7, ".view:not(.on){content-visibility:hidden}",
          ".view:not(.on){content-visibility:visible!important}", "inactive view containment")
write("www/v7.css", v7)

# 4) Keep directional tab navigation transform-free; avoid search-result forced reflow.
v8css = read("www/v8.css")
v8css += '\n/* Build 153: fixed sheets and menus remain viewport-relative during tab changes. */\nbody[data-dir="1"] .view.on,body[data-dir="-1"] .view.on{animation:navFade .12s ease-out!important;transform:none!important;will-change:auto!important}\n'
write("www/v8.css", v8css)

v9 = read("www/v9.js")
old = 'm.scrollIntoView({behavior:"smooth",block:"center"});m.classList.remove("v8flash");void m.offsetWidth;m.classList.add("v8flash")'
new = 'm.scrollIntoView({behavior:"auto",block:"center"});m.classList.add("v8flash");setTimeout(function(){m.classList.remove("v8flash")},650)'
v9 = once(v9, old, new, "search menu focus")
write("www/v9.js", v9)

# 5) Lightweight visual rules: fixed dialogs stay in the viewport and list rows are measurable.
build153_css = """html{scroll-behavior:auto!important;overscroll-behavior-y:contain}
/* Build 153 — menu stability and low-cost rendering. */
.view:not(.on){content-visibility:visible!important}
.view:not(.on) *{animation-play-state:running!important}
.view.on{transform:none!important;will-change:auto!important;animation:b153-view-fade .12s ease-out!important}
body[data-dir="1"] .view.on,body[data-dir="-1"] .view.on{transform:none!important;will-change:auto!important;animation:b153-view-fade .12s ease-out!important}
@keyframes b153-view-fade{from{opacity:.96}to{opacity:1}}
#alist .card{content-visibility:visible!important;contain:none!important;contain-intrinsic-size:none!important}
nav{will-change:auto!important;transform:none!important;-webkit-backdrop-filter:none!important;backdrop-filter:none!important}
nav button,nav button svg{will-change:auto!important}
#v7m,#v11o,.v8nw,.v23-reader-backdrop,#rd .b149-bookmark-overlay{backdrop-filter:none!important;-webkit-backdrop-filter:none!important}
.v8flash{outline:2px solid color-mix(in srgb,var(--gold,#b8892e) 60%,transparent)!important;outline-offset:3px;animation:none!important}
@media(max-width:600px){
 .hero .sky,.hero .cl,.hero .ss,.hero .lights,.hero .scene,.hero .win{animation:none!important}
 #list .row.cur,.hero.soon .ring{animation:none!important}
 body::after{animation:none!important}
}
@media(prefers-reduced-motion:reduce){.view.on,body[data-dir] .view.on{animation:none!important;transform:none!important}.v8flash{transition:none!important}}
"""
write("www/build153.css", build153_css)
html = read("www/index.html")
html = once(html, '<link rel="stylesheet" href="build152.css">',
            '<link rel="stylesheet" href="build152.css">\n<link rel="stylesheet" href="build153.css">',
            "Build 153 stylesheet link")
write("www/index.html", html)

# 6) Advance release metadata and retain every previous regression test.
pkg = json.loads(read("package.json"))
pkg.setdefault("release", {})["androidVersionCode"] = 153
pkg["release"]["androidVersionName"] = "v1"
if "node scripts/test-build153-menu-stability.js" not in pkg["scripts"]["verify"]:
    pkg["scripts"]["verify"] += " && node scripts/test-build153-menu-stability.js"
write("package.json", json.dumps(pkg, ensure_ascii=False, indent=2) + "\n")

for p in (root / "scripts").glob("*.js"):
    s = p.read_text(encoding="utf-8")
    s = re.sub(r"(androidVersionCode\s*!==\s*)152\b", r"\g<1>153", s)
    s = re.sub(r"(androidVersionCode\s*===\s*)152\b", r"\g<1>153", s)
    s = s.replace('NEWS_VERSION="v1-build152"', 'NEWS_VERSION="v1-build153"')
    s = s.replace("Android versionCode 152", "Android versionCode 153")
    s = s.replace("1.0.0 / v1 / 152", "1.0.0 / v1 / 153")
    p.write_text(s, encoding="utf-8")

p = root / "scripts/test-build150-shortcuts.js"
s = read("scripts/test-build150-shortcuts.js")
s = once(s, "'requestAnimationFrame(function(){requestAnimationFrame(arrive)})'",
         "'requestAnimationFrame(arrive)'", "single-frame quick navigation")
write("scripts/test-build150-shortcuts.js", s)
s = read("scripts/test-build152-navigation-design.js")
s = once(s, "attempts++<12", "attempts++<4", "bounded retry count")
write("scripts/test-build152-navigation-design.js", s)

test = r'''// Build 153 menu stability, tab rendering and WebView performance regression.
const fs=require('fs'),path=require('path');
const root=path.resolve(__dirname,'..');
const read=p=>fs.readFileSync(path.join(root,p),'utf8');
const fail=m=>{throw Error('Build153: '+m)};
const pkg=JSON.parse(read('package.json'));
if(pkg.release?.androidVersionCode!==153||pkg.release?.androidVersionName!=='v1')fail('release identity');
if(!pkg.scripts.verify.includes('test-build153-menu-stability.js'))fail('verification chain');
const html=read('www/index.html'),css=read('www/build153.css'),v8=read('www/v8.js'),v9=read('www/v9.js'),v7=read('www/v7.css');
if(!html.includes('href="build153.css"'))fail('stylesheet must load');
if(!css.includes('.view:not(.on){content-visibility:visible!important}'))fail('remove hidden-view containment');
if(!css.includes('.view.on{transform:none!important;will-change:auto!important'))fail('active view must not create fixed-position containing block');
if(!css.includes('#alist .card{content-visibility:visible!important;contain:none!important'))fail('adhkar cards must use normal layout flow');
if(!css.includes('backdrop-filter:none!important'))fail('heavy modal blur disabled');
if(!css.includes('@media(max-width:600px)'))fail('mobile low-cost effects');
if(!v8.includes('if("requestIdleCallback" in window)window.requestIdleCallback(organize,{timeout:1400})'))fail('deferred organizer');
if(v8.includes('organize();setTimeout(organize,900)'))fail('duplicate organizer execution');
if(!v8.includes('var organized=false;')||!v8.includes('if(organized)return'))fail('organizer must be idempotent');
if((v8.match(/function organize\(\)/g)||[]).length!==1)fail('only one organizer function may exist');
if(v8.includes('void el.offsetWidth')||v9.includes('void m.offsetWidth'))fail('forced layout in section/search menu');
if(!v9.includes('m.scrollIntoView({behavior:"auto",block:"center"})'))fail('search result must not animate a long list scroll');
if(!v8.includes('NEWS_VERSION="v1-build153"'))fail("What's New version");
if(v7.includes('transform:translate3d(0,4px,0)'))fail('active tab must not be transformed');
for(const id of ['tasbihCard','b133-qibla-card','zakatCard'])if(!v8.includes(id))fail('shortcut target '+id);
for(const f of ['www/quran-data.js','www/warsh-data.js'])if(!fs.existsSync(path.join(root,f)))fail('missing Quran dataset '+f);
console.log('Build153 passed: stable menus, normal-flow lists, viewport-safe overlays and reduced mobile rendering work.');
'''
write("scripts/test-build153-menu-stability.js", test)

release_notes = """# Build 153 — Menu Stability and Smooth WebView Rendering

- Fix menu reflow by organizing the More and Settings cards once after feature scripts mount.
- Remove virtual intrinsic sizing from long adhkar lists so filters and scrolling use real row heights.
- Remove transformed active-tab roots that could trap fixed dialogs and popup sheets in WebView.
- Avoid repeated synthetic tab clicks and forced layout while focusing navigation/search targets.
- Reduce non-essential mobile animation and backdrop blur without disabling audio playback indicators.
- Preserve previous quick shortcuts, offline recitation, Tajweed and Mushaf improvements.
- Keep both Quran datasets unchanged.

Testing build only. Do not publish to Google Play without explicit approval.
"""
write("RELEASE_NOTES_V1_BUILD153.md", release_notes)

expected = {
    "www/quran-data.js": "1463ca424b3194085f8e092ef7fc9f3787ee019b4d5ef419d6b911f5ff7e357f",
    "www/warsh-data.js": "1a51640b5eb3d16f5c090645f4c28a521b089cb4b94b5f35300d2bdc749dc9cf",
}
for rel, digest in expected.items():
    actual = hashlib.sha256((root / rel).read_bytes()).hexdigest()
    if actual != digest:
        raise SystemExit("Build 153 modified protected Quran dataset: " + rel)
print("Build 153 source patch applied; Quran datasets preserved.")
