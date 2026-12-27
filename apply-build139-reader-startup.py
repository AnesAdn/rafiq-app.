#!/usr/bin/env python3
"""Build 139: fix startup auto-opening of Mushaf by scoping immersive mode to an active reader."""
from pathlib import Path
import json
import sys

root=Path(sys.argv[1]).resolve()
www=root/'www'
scripts=root/'scripts'
index_path=www/'index.html'
v5_path=www/'v5.js'
index=index_path.read_text(encoding='utf-8')
v5=v5_path.read_text(encoding='utf-8')

anchor='<link rel="stylesheet" href="build138.css">'
if anchor not in index:
    raise SystemExit('Build138 stylesheet anchor missing')
if 'href="build139.css"' not in index:
    index=index.replace(anchor,anchor+'\n<link rel="stylesheet" href="build139.css">',1)

boot_anchor='var A=Q.a,$$=function(i){return document.getElementById(i)},rd=$$("rd"),rp=$$("rp"),pn=$$("rpn"),act=$$("ract");'
boot_new=boot_anchor+'\n if(rd){rd.classList.remove("b134-reader-active","b137-focus-reading");rd.style.display="none";}document.body.classList.remove("quran-open");document.body.style.overflow="";'
if boot_anchor not in index:
    raise SystemExit('Quran reader boot variable anchor missing')
index=index.replace(boot_anchor,boot_new,1)

old_open='function openRd(p){rd.classList.add("b134-reader-active");rd.style.display="flex";document.body.classList.add("quran-open");document.body.style.overflow="hidden";if(!isOpen){isOpen=true;history.pushState({rd:1},"")}panel(0);render(p||st.get("rd_last",1))}'
new_open='function openRd(p){rd.classList.add("b134-reader-active");if(typeof window.__rafiqApplyReaderFocus==="function")window.__rafiqApplyReaderFocus();rd.style.display="flex";document.body.classList.add("quran-open");document.body.style.overflow="hidden";if(!isOpen){isOpen=true;history.pushState({rd:1},"")}panel(0);render(p||st.get("rd_last",1))}'
if old_open not in index:
    raise SystemExit('openRd function anchor missing')
index=index.replace(old_open,new_open,1)

old_hide='function hideRd(){rd.classList.remove("b134-reader-active");rd.style.display="none";document.body.classList.remove("quran-open");document.body.style.overflow="";isOpen=false;upd()}'
new_hide='function hideRd(){rd.classList.remove("b134-reader-active","b137-focus-reading");rd.style.display="none";document.body.classList.remove("quran-open");document.body.style.overflow="";isOpen=false;upd()}'
if old_hide not in index:
    raise SystemExit('hideRd function anchor missing')
index=index.replace(old_hide,new_hide,1)
index_path.write_text(index,encoding='utf-8')

old_focus='function syncFocus(){rd.classList.toggle("b137-focus-reading",focus);st.set("rd_focus",focus);if(exitFocus)exitFocus.setAttribute("aria-hidden",focus?"false":"true")}'
new_focus='function syncFocus(){var active=rd.classList.contains("b134-reader-active");rd.classList.toggle("b137-focus-reading",active&&focus);st.set("rd_focus",focus);if(exitFocus)exitFocus.setAttribute("aria-hidden",focus?"false":"true")}\n  window.__rafiqApplyReaderFocus=function(){var active=rd.classList.contains("b134-reader-active");rd.classList.toggle("b137-focus-reading",active&&focus);return active&&focus;};'
if old_focus not in v5:
    raise SystemExit('syncFocus function anchor missing in v5.js')
v5=v5.replace(old_focus,new_focus,1)
v5_path.write_text(v5,encoding='utf-8')

pkg_path=root/'package.json'
pkg=json.loads(pkg_path.read_text(encoding='utf-8'))
if pkg.get('release',{}).get('androidVersionCode')!=138:
    raise SystemExit('Expected Build138 source version')
pkg['release']['androidVersionCode']=139
verify=pkg.get('scripts',{}).get('verify','')
if 'test-build139-reader-startup.js' not in verify:
    verify += ' && node scripts/test-build139-reader-startup.js'
pkg['scripts']['verify']=verify
pkg_path.write_text(json.dumps(pkg,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

for p in scripts.glob('*.js'):
    source=p.read_text(encoding='utf-8')
    updated=source
    for old,new in [
        ('androidVersionCode !== 138','androidVersionCode !== 139'),
        ('androidVersionCode!==138','androidVersionCode!==139'),
        ('androidVersionCode === 138','androidVersionCode === 139'),
        ('androidVersionCode===138','androidVersionCode===139'),
        ('Android versionCode 138','Android versionCode 139')
    ]:
        updated=updated.replace(old,new)
    if updated!=source:
        p.write_text(updated,encoding='utf-8')

# Update older release contracts to recognise the new safe reader lifecycle.
legacy_test=scripts/'test-build134-fullscreen-qibla.js'
legacy=legacy_test.read_text(encoding='utf-8')
legacy_open='rd.classList.add("b134-reader-active");rd.style.display="flex"'
legacy_open_new='rd.classList.add("b134-reader-active");if(typeof window.__rafiqApplyReaderFocus==="function")window.__rafiqApplyReaderFocus();rd.style.display="flex"'
legacy_close='rd.classList.remove("b134-reader-active");rd.style.display="none"'
legacy_close_new='rd.classList.remove("b134-reader-active","b137-focus-reading");rd.style.display="none"'
if legacy_open in legacy:
    legacy=legacy.replace(legacy_open,legacy_open_new,1)
elif legacy_open_new not in legacy:
    raise SystemExit('Build134 open-contract assertion anchor missing')
if legacy_close in legacy:
    legacy=legacy.replace(legacy_close,legacy_close_new,1)
elif legacy_close_new not in legacy:
    raise SystemExit('Build134 close-contract assertion anchor missing')
legacy_test.write_text(legacy,encoding='utf-8')

focus_test=scripts/'test-build137-reader-focus-zoom.js'
focus_source=focus_test.read_text(encoding='utf-8')
focus_old='rd.classList.toggle("b137-focus-reading",focus)'
focus_new='rd.classList.toggle("b137-focus-reading",active&&focus)'
if focus_old in focus_source:
    focus_source=focus_source.replace(focus_old,focus_new,1)
elif focus_new not in focus_source:
    raise SystemExit('Build137 focus-contract assertion anchor missing')
focus_test.write_text(focus_source,encoding='utf-8')

print('Build139 startup reader guard applied; preferred reader layout remains saved but inactive until explicit open.')
