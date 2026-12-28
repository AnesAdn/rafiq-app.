#!/usr/bin/env python3
"""Apply Build141's lazy Tajweed asset loading and safe reader-open hook."""
from pathlib import Path
import json
import sys

root=Path(sys.argv[1]).resolve()
index_path=root/"www/index.html"
css_path=root/"www/build141.css"
pkg_path=root/"package.json"

index=index_path.read_text(encoding="utf-8")
old='function openRd(p){rd.classList.add("b134-reader-active");if(typeof window.__rafiqApplyReaderFocus==="function")window.__rafiqApplyReaderFocus();rd.style.display="flex";document.body.classList.add("quran-open");document.body.style.overflow="hidden";if(!isOpen){isOpen=true;history.pushState({rd:1},"")}panel(0);render(p||st.get("rd_last",1))}'
new='function openRd(p){rd.classList.add("b134-reader-active");if(typeof window.__rafiqApplyReaderFocus==="function")window.__rafiqApplyReaderFocus();rd.style.display="flex";document.body.classList.add("quran-open");document.body.style.overflow="hidden";if(window.RafiqTajweed&&typeof window.RafiqTajweed.onReaderOpen==="function")window.RafiqTajweed.onReaderOpen();if(!isOpen){isOpen=true;history.pushState({rd:1},"")}panel(0);render(p||st.get("rd_last",1))}'
if old in index:
    index=index.replace(old,new,1)
elif new not in index:
    raise SystemExit("Build139 openRd hook anchor missing")
index_path.write_text(index,encoding="utf-8")

css=css_path.read_text(encoding="utf-8")
if ".b141-tj-waqf" not in css:
    css += "\n#rd.b134-reader-active #rp .b141-tj-waqf{color:#6b7250!important;-webkit-text-fill-color:#6b7250!important;text-decoration-color:#6b7250!important}\n#rd.b134-reader-active .b141-tj-dot-waqf{background:#6b7250}\n"
css_path.write_text(css,encoding="utf-8")

pkg=json.loads(pkg_path.read_text(encoding="utf-8"))
verify=pkg.get("scripts",{}).get("verify","")
command="node scripts/test-build141-lazy-loader.js"
if command not in verify:
    pkg.setdefault("scripts",{})["verify"]=(verify+" && " if verify else "")+command
pkg_path.write_text(json.dumps(pkg,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("Build141 lazy loader hooked to explicit Mushaf open; added lazy-loader regression test.")
