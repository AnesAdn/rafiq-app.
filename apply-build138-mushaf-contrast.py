#!/usr/bin/env python3
"""Build 138: restore full contrast in Quran verses and remove the stray page overlay."""
from pathlib import Path
import json
import sys

root=Path(sys.argv[1]).resolve()
www=root/"www"
scripts=root/"scripts"
index_path=www/"index.html"
index=index_path.read_text(encoding="utf-8")
if 'href="build137.css"' not in index:
    raise SystemExit("Build 137 stylesheet anchor missing")
if 'href="build138.css"' not in index:
    index=index.replace(
        '<link rel="stylesheet" href="build137.css">',
        '<link rel="stylesheet" href="build137.css">\n<link rel="stylesheet" href="build138.css">',1)
index_path.write_text(index,encoding="utf-8")

pkg_path=root/"package.json"
pkg=json.loads(pkg_path.read_text(encoding="utf-8"))
if pkg.get("release",{}).get("androidVersionCode")!=137:
    raise SystemExit("Expected Build 137 base release")
pkg["release"]["androidVersionCode"]=138
verify=pkg.get("scripts",{}).get("verify","")
if "test-build138-mushaf-contrast.js" not in verify:
    verify += " && node scripts/test-build138-mushaf-contrast.js"
pkg["scripts"]["verify"]=verify
pkg_path.write_text(json.dumps(pkg,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

for test_file in scripts.glob("*.js"):
    source=test_file.read_text(encoding="utf-8")
    updated=source
    for old,new in [
        ("androidVersionCode !== 137","androidVersionCode !== 138"),
        ("androidVersionCode!==137","androidVersionCode!==138"),
        ("androidVersionCode === 137","androidVersionCode === 138"),
        ("androidVersionCode===137","androidVersionCode===138"),
        ("Android versionCode 137","Android versionCode 138")
    ]:
        updated=updated.replace(old,new)
    if updated!=source:
        test_file.write_text(updated,encoding="utf-8")

print("Build 138 contrast and page-overlay fixes applied.")
