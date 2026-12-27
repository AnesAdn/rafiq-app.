#!/usr/bin/env python3
"""Apply Build 134 full-screen Mushaf and improved Qibla compass enhancements."""
from pathlib import Path
import json
import sys

root = Path(sys.argv[1]).resolve()
www = root / "www"
scripts = root / "scripts"
index_path = www / "index.html"
index = index_path.read_text(encoding="utf-8")

if 'href="build133.css"' not in index or 'src="build133.js"' not in index:
    raise SystemExit("Build 133 asset anchors are missing")
if 'href="build134.css"' not in index:
    index = index.replace('<link rel="stylesheet" href="build133.css">', '<link rel="stylesheet" href="build133.css">\n<link rel="stylesheet" href="build134.css">', 1)
if 'src="build134.js"' not in index:
    index = index.replace('<script src="build133.js"></script>', '<script src="build133.js"></script>\n<script src="build134.js"></script>', 1)

old_button = '<button class="btn" id="rdx">✕ إغلاق</button>'
new_button = '<button class="btn b134-reader-back" id="rdx" type="button" aria-label="الرجوع وإغلاق المصحف">↩ رجوع</button>'
if old_button in index:
    index = index.replace(old_button, new_button, 1)
elif new_button not in index:
    raise SystemExit("Reader back button anchor is missing")

old_open = 'function openRd(p){rd.style.display="block";document.body.classList.add("quran-open");document.body.style.overflow="hidden";if(!isOpen){isOpen=true;history.pushState({rd:1},"")}panel(0);render(p||st.get("rd_last",1))}'
new_open = 'function openRd(p){rd.classList.add("b134-reader-active");rd.style.display="flex";document.body.classList.add("quran-open");document.body.style.overflow="hidden";if(!isOpen){isOpen=true;history.pushState({rd:1},"")}panel(0);render(p||st.get("rd_last",1))}'
if old_open in index:
    index = index.replace(old_open, new_open, 1)
elif new_open not in index:
    raise SystemExit("Reader open function anchor is missing")

old_hide = 'function hideRd(){rd.style.display="none";document.body.classList.remove("quran-open");document.body.style.overflow="";isOpen=false;upd()}'
new_hide = 'function hideRd(){rd.classList.remove("b134-reader-active");rd.style.display="none";document.body.classList.remove("quran-open");document.body.style.overflow="";isOpen=false;upd()}'
if old_hide in index:
    index = index.replace(old_hide, new_hide, 1)
elif new_hide not in index:
    raise SystemExit("Reader hide function anchor is missing")

old_close = 'function closeRd(){if(isOpen&&history.state&&history.state.rd)history.back();else hideRd()}'
new_close = 'function closeRd(){if(!isOpen){hideRd();return}var shouldPop=!!(history.state&&history.state.rd);hideRd();if(shouldPop)history.back()}'
if old_close in index:
    index = index.replace(old_close, new_close, 1)
elif new_close not in index:
    raise SystemExit("Reader close function anchor is missing")

index_path.write_text(index, encoding="utf-8")

pkg_path = root / "package.json"
pkg = json.loads(pkg_path.read_text(encoding="utf-8"))
if int(pkg.get("release", {}).get("androidVersionCode", 0)) != 133:
    raise SystemExit("Expected Build 133 as the source release")
pkg["release"]["androidVersionCode"] = 134
verify = pkg.get("scripts", {}).get("verify", "")
if "test-build134-fullscreen-qibla.js" not in verify:
    verify += " && node scripts/test-build134-fullscreen-qibla.js"
pkg["scripts"]["verify"] = verify
pkg_path.write_text(json.dumps(pkg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

for p in scripts.glob("*.js"):
    source = p.read_text(encoding="utf-8")
    updated = source.replace("androidVersionCode !== 133", "androidVersionCode !== 134")
    updated = updated.replace("androidVersionCode === 133", "androidVersionCode === 134")
    updated = updated.replace("androidVersionCode!==133", "androidVersionCode!==134")
    updated = updated.replace("androidVersionCode===133", "androidVersionCode===134")
    if p.name == "verify-project.js":
        updated = updated.replace("Android versionCode 133", "Android versionCode 134")
    if updated != source:
        p.write_text(updated, encoding="utf-8")

print("Build 134 reader, compass, and release metadata updates applied.")
