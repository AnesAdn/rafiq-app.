#!/usr/bin/env python3
import json
import shutil
import sys
from pathlib import Path

if len(sys.argv) != 3:
    raise SystemExit("usage: apply-build190.py PROJECT WORKSPACE")
project = Path(sys.argv[1]).resolve()
workspace = Path(sys.argv[2]).resolve()

for source, target in [
    (workspace / "www/build190.js", project / "www/build190.js"),
    (workspace / "www/build190.css", project / "www/build190.css"),
    (workspace / "scripts/test-build190-reading-continuity.js",
     project / "scripts/test-build190-reading-continuity.js"),
    (workspace / "RELEASE_NOTES_V1_BUILD190.md", project / "RELEASE_NOTES_V1_BUILD190.md"),
]:
    if not source.is_file():
        raise SystemExit(f"Missing Build190 file: {source}")
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, target)

html_path = project / "www/index.html"
html = html_path.read_text(encoding="utf-8")
css_anchor = '<link rel="stylesheet" href="build189.css">'
css_link = '<link rel="stylesheet" href="build190.css">'
if css_link not in html:
    if html.count(css_anchor) != 1:
        raise SystemExit("Could not locate Build189 stylesheet anchor")
    html = html.replace(css_anchor, css_anchor + "\n" + css_link, 1)

js_anchor = '<script src="build187.js"></script>'
js_link = '<script src="build190.js"></script>'
if js_link not in html:
    if html.count(js_anchor) != 1:
        raise SystemExit("Could not locate Build187 script anchor")
    html = html.replace(js_anchor, js_anchor + "\n" + js_link, 1)
html_path.write_text(html, encoding="utf-8")

for name, old, new, old_text, new_text in [
    ("test-build188-mushaf-clarity.js", "pkg.release?.androidVersionCode !== 188",
     "pkg.release?.androidVersionCode < 188", "release identity must be v1 / 188", "release identity must be v1 / 188 or later"),
    ("test-build189-quran-card-colors.js", "pkg.release?.androidVersionCode !== 189",
     "pkg.release?.androidVersionCode < 189", "release identity must be v1 / 189", "release identity must be v1 / 189 or later")
]:
    path = project / "scripts" / name
    source = path.read_text(encoding="utf-8")
    if old in source:
        source = source.replace(old, new, 1).replace(old_text, new_text, 1)
    elif new not in source:
        raise SystemExit(f"Release guard not found in {name}")
    path.write_text(source, encoding="utf-8")

package_path = project / "package.json"
package = json.loads(package_path.read_text(encoding="utf-8"))
if package.get("release", {}).get("androidVersionName") != "v1":
    raise SystemExit("Unexpected release channel")
if int(package["release"]["androidVersionCode"]) < 189:
    raise SystemExit("Base source is older than Build189")
package["release"]["androidVersionCode"] = 190
package["release"]["androidVersionName"] = "v1"
verify = package["scripts"]["verify"]
command = "node scripts/test-build190-reading-continuity.js"
if command not in verify:
    package["scripts"]["verify"] = verify + " && " + command
package_path.write_text(json.dumps(package, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("Build190 applied: richer page context, local-save status and accessible resume metadata.")
